#!/usr/bin/env python3
"""BlackLizt: agente local com Ollama; biblioteca padrão apenas."""
import json, os, pathlib, subprocess, sys, urllib.error, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434/api/chat")
MODEL = os.environ.get("BLACKLIZT_MODEL", "qwen3:8b")
MAX_READ, MAX_MEMORY, MAX_ROUNDS, TIMEOUT = 200 * 1024, 6000, 25, 120
NUM_CTX = int(os.environ.get("BLACKLIZT_NUM_CTX", "16384"))
MODEL_TIMEOUT = int(os.environ.get("BLACKLIZT_MODEL_TIMEOUT", "300"))

def request(url, data=None, headers=None, timeout=30):
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    return opener.open(urllib.request.Request(url, data=data, headers=headers or {}), timeout=timeout)

def safe_path(raw, writing=False):
    if not isinstance(raw, str) or not raw.strip(): raise ValueError("Caminho inválido.")
    p = (ROOT / raw).resolve()
    try: rel = p.relative_to(ROOT)
    except ValueError: raise ValueError("Acesso fora do repositório bloqueado.")
    if any(x == ".git" or x.startswith(".env") for x in rel.parts): raise ValueError("Caminho protegido.")
    if writing and rel.parts and rel.parts[0] == ".github": raise ValueError("Não é permitido alterar .github.")
    if writing and rel.as_posix() == "memory.md": raise ValueError("Use remember para alterar memory.md.")
    return p

def list_files():
    result=[]
    for base, dirs, files in os.walk(ROOT):
        dirs[:]=[d for d in dirs if d != ".git" and not d.startswith(".env")]
        for name in files:
            rel=(pathlib.Path(base)/name).relative_to(ROOT)
            if not any(x == ".git" or x.startswith(".env") for x in rel.parts):
                result.append(rel.as_posix())
                if len(result)>=500: return sorted(result)
    return sorted(result)

def read_file(path):
    p=safe_path(path)
    if not p.is_file(): raise ValueError("Arquivo não encontrado.")
    if p.stat().st_size>MAX_READ: raise ValueError("Arquivo excede 200 kB.")
    return p.read_text(encoding="utf-8")

def confirm(label, automated):
    return automated or input("Confirmar gravação em "+label+"? [s/N] ").strip().lower() in ("s","sim","y","yes")

def write_file(path, content, automated):
    p=safe_path(path,True)
    if not isinstance(content,str): raise ValueError("Conteúdo precisa ser texto.")
    if not confirm(str(p.relative_to(ROOT)),automated): return "Gravação cancelada."
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(content,encoding="utf-8")
    return "Arquivo gravado: "+p.relative_to(ROOT).as_posix()

def remember(note, automated):
    if not isinstance(note,str) or not note.strip(): raise ValueError("Memória vazia.")
    p=ROOT/"memory.md"
    old=p.read_text(encoding="utf-8") if p.exists() else "# Memória BlackLizt\n"
    lines={x.strip().removeprefix("- ").strip() for x in old.splitlines()}
    note=note.strip()
    new=old if note in lines else old.rstrip()+"\n- "+note+"\n"
    if len(new)>MAX_MEMORY: raise ValueError("Memória excede 6000 caracteres.")
    if not confirm("memory.md",automated): return "Gravação cancelada."
    p.write_text(new,encoding="utf-8")
    return "Memória atualizada."

def run_python(code):
    if not isinstance(code,str) or len(code)>50000: raise ValueError("Código inválido ou muito longo.")
    cmd=["docker","run","--rm","-i","--network","none","--read-only","--tmpfs","/tmp:rw,noexec,nosuid,size=64m",
         "-v",str(ROOT)+":/workspace:ro","-w","/workspace","python:3.12-slim","python","-c",code]
    try: r=subprocess.run(cmd,text=True,capture_output=True,timeout=TIMEOUT)
    except subprocess.TimeoutExpired: return "Limite de 120 segundos atingido."
    except FileNotFoundError: return "Docker não encontrado."
    out=(r.stdout+r.stderr).strip()
    return out[-12000:] if out else "Código de saída: "+str(r.returncode)

def search_wikipedia(query):
    params=urllib.parse.urlencode({"action":"query","list":"search","srsearch":query[:300],"format":"json","utf8":1})
    with request("https://en.wikipedia.org/w/api.php?"+params,headers={"User-Agent":"BlackLizt/1.0"},timeout=20) as r:
        data=json.loads(r.read(1000000).decode("utf-8"))
    return [{"title":x.get("title"),"snippet":x.get("snippet","")} for x in data.get("query",{}).get("search",[])[:5]]

TOOLS=[
 {"type":"function","function":{"name":"list_files","description":"Lista arquivos do repositório.","parameters":{"type":"object","properties":{},"required":[]}}},
 {"type":"function","function":{"name":"read_file","description":"Lê arquivo de até 200 kB.","parameters":{"type":"object","properties":{"path":{"type":"string"}},"required":["path"]}}},
 {"type":"function","function":{"name":"write_file","description":"Grava arquivo permitido.","parameters":{"type":"object","properties":{"path":{"type":"string"},"content":{"type":"string"}},"required":["path","content"]}}},
 {"type":"function","function":{"name":"remember","description":"Salva informação em memory.md.","parameters":{"type":"object","properties":{"note":{"type":"string"}},"required":["note"]}}},
 {"type":"function","function":{"name":"run_python","description":"Executa Python em Docker sem rede, repo somente leitura, 120 segundos.","parameters":{"type":"object","properties":{"code":{"type":"string"}},"required":["code"]}}},
 {"type":"function","function":{"name":"search_wikipedia","description":"Pesquisa na Wikipédia em inglês.","parameters":{"type":"object","properties":{"query":{"type":"string"}},"required":["query"]}}}
]

def system_prompt():
    p=ROOT/"memory.md"
    memory=p.read_text(encoding="utf-8") if p.exists() else "(vazia)"
    return ("Você é BlackLizt, agente local de programação. Seja direto e útil; responda no idioma do usuário. "
      "Nunca afirme que testou algo sem testar. Inspecione antes de editar. Não acesse segredos, .git, .env ou caminhos externos. "
      "Não altere .github nem memory.md com write_file; use remember. Ao concluir, informe mudanças e testes reais.\n\nMEMÓRIA:\n"+memory[:MAX_MEMORY])

def call_model(messages):
    payload=json.dumps({"model":MODEL,"messages":messages,"tools":TOOLS,"stream":False,"options":{"num_ctx":NUM_CTX}}).encode()
    try:
        with request(OLLAMA_URL,payload,{"Content-Type":"application/json"},timeout=MODEL_TIMEOUT) as r:
            data=json.loads(r.read(8000000).decode())
    except TimeoutError as e:
        raise TimeoutError(f"Ollama nao respondeu em {MODEL_TIMEOUT}s (modelo={MODEL}).") from e
    except urllib.error.URLError as e:
        raise RuntimeError(f"Ollama indisponivel em {OLLAMA_URL}: {e}") from e
    if "message" not in data:
        raise RuntimeError("Resposta invalida do Ollama: "+json.dumps(data)[:500])
    return data["message"]

def dispatch(name,args,automated):
    funcs={"list_files":lambda:list_files(),"read_file":lambda:read_file(**args),
      "write_file":lambda:write_file(**args,automated=automated),
      "remember":lambda:remember(**args,automated=automated),
      "run_python":lambda:run_python(**args),"search_wikipedia":lambda:search_wikipedia(**args)}
    if name not in funcs: raise ValueError("Ferramenta desconhecida.")
    return funcs[name]()

def agent(task,automated):
    messages=[{"role":"system","content":system_prompt()},{"role":"user","content":task}]
    for _ in range(MAX_ROUNDS):
        msg=call_model(messages); messages.append(msg)
        calls=msg.get("tool_calls") or []
        if not calls: return msg.get("content","")
        for call in calls:
            fn=call.get("function",{}); name=fn.get("name","")
            try:
                args=fn.get("arguments",{})
                if isinstance(args,str): args=json.loads(args)
                result=dispatch(name,args,automated)
            except Exception as e: result="Erro: "+type(e).__name__+": "+str(e)
            messages.append({"role":"tool","name":name,"content":json.dumps(result,ensure_ascii=False,default=str)})
    return "Limite de 25 ciclos atingido."

def main():
    task=os.environ.get("BLACKLIZT_TASK")
    if task:
        try:
            print(agent(task,True))
        except Exception as e:
            print("Erro fatal do agente:", type(e).__name__+":", str(e), file=sys.stderr)
            raise
        return
    print("BlackLizt | modelo:",MODEL,"|",OLLAMA_URL)
    print("/reset limpa o histórico; /exit encerra.")
    messages=[{"role":"system","content":system_prompt()}]
    while True:
        try: user=input("\nVocê> ").strip()
        except (EOFError,KeyboardInterrupt): print("\nEncerrado."); break
        if user=="/exit": break
        if user=="/reset": messages=[{"role":"system","content":system_prompt()}]; print("Histórico limpo."); continue
        if not user: continue
        messages.append({"role":"user","content":user})
        try:
            for _ in range(MAX_ROUNDS):
                msg=call_model(messages); messages.append(msg)
                calls=msg.get("tool_calls") or []
                if not calls: print("\nBlackLizt> "+msg.get("content","")); break
                for call in calls:
                    fn=call.get("function",{}); name=fn.get("name","")
                    try:
                        args=fn.get("arguments",{})
                        if isinstance(args,str): args=json.loads(args)
                        result=dispatch(name,args,False)
                    except Exception as e: result="Erro: "+type(e).__name__+": "+str(e)
                    messages.append({"role":"tool","name":name,"content":json.dumps(result,ensure_ascii=False,default=str)})
            else: print("Limite de 25 ciclos atingido.")
        except Exception as e: print("Erro:",type(e).__name__,str(e))

if __name__=="__main__": main()
