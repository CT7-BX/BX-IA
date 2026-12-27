# BlackLizt

Agente de IA local sem API paga, usando Ollama e modelos abertos.

## Requisitos
- Python 3.10+
- Ollama instalado e em execução
- Docker instalado (para run_python)
- Modelo local: `ollama pull qwen3:8b`

## Executar
```bash
ollama serve
ollama pull qwen3:8b
python3 blacklizt_local.py
```

Windows PowerShell:
```powershell
ollama pull qwen3:8b
$env:BLACKLIZT_MODEL="qwen3:8b"
python blacklizt_local.py
```

Endpoint padrão: `http://127.0.0.1:11434/api/chat`. Configure `OLLAMA_URL` e `BLACKLIZT_MODEL`.

## Comandos
- `/reset`: limpa o histórico.
- `/exit`: encerra.
- `BLACKLIZT_TASK`: executa uma tarefa automaticamente e encerra, sem perguntas.

## Ferramentas
`list_files`, `read_file` (200 kB), `write_file`, `remember` (memory.md, 6000 caracteres), `run_python` (Docker sem rede, repositório somente leitura, 120 s) e `search_wikipedia` (Wikipédia em inglês).

No modo interativo, gravações exigem confirmação. O agente não pode gravar fora do repositório, em `.git`, `.env*`, `.github` ou diretamente em `memory.md`. Use `remember` para memória.

## GitHub Issues
Abra uma Issue com título começando por `agente:`. O workflow aceita apenas OWNER, MEMBER ou COLLABORATOR, ignora bots e pull requests, usa comentários de colaboradores confiáveis e abre uma pull request com as alterações. `memory.md` é atualizado diretamente na branch padrão. O token GitHub não é entregue ao processo do agente.

## Custos e limites
O uso local não depende de API paga. O workflow usa GitHub Actions e baixa `qwen3:4b` durante a execução; aplicam-se as cotas e limites da conta GitHub. Não há execução ilimitada garantida.

Revise toda pull request antes de integrar. O agente pode cometer erros.
