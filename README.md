# BlackLizt

Agente de IA local com interface web, memória e ferramentas de programação. Não usa API paga: as respostas são geradas por um modelo aberto executado pelo Ollama na sua própria máquina.

## Iniciar no computador

Requisitos: Python 3.10+ e [Ollama](https://ollama.com/download).

1. Instale e abra o Ollama.
2. Baixe um modelo (o padrão recomendado é Qwen 3 8B):
   ```bash
   ollama pull qwen3:8b
   ```
3. Na pasta do projeto, inicie a interface:
   ```bash
   python3 blacklizt_web.py
   ```
4. Abra **http://127.0.0.1:8000** no navegador.

O servidor local encaminha as mensagens ao Ollama em `127.0.0.1:11434`. Não é necessário habilitar CORS. Para trocar o modelo na interface, selecione um dos modelos instalados. Para instalar outro: `ollama pull nome-do-modelo`.

Windows:
```powershell
ollama pull qwen3:8b
py blacklizt_web.py
```

Configuração opcional:
- `BLACKLIZT_PORT`: porta da interface (padrão 8000).
- `OLLAMA_BASE_URL`: endereço base do Ollama (padrão `http://127.0.0.1:11434`).
- `BLACKLIZT_MODEL`: modelo padrão do agente de terminal (padrão `qwen3:8b`).
- `OLLAMA_URL`: endpoint de chat do Ollama para o agente de terminal.

## Agente de terminal

O modo terminal possui ferramentas para listar, ler e gravar arquivos, guardar memória, executar Python em Docker isolado e pesquisar na Wikipédia.

```bash
python3 blacklizt_local.py
```

Comandos: `/reset` limpa o histórico e `/exit` encerra. No modo interativo, gravações pedem confirmação. Para executar uma tarefa sem interação, defina `BLACKLIZT_TASK`.

A ferramenta `run_python` requer Docker. O contêiner não tem rede e monta o repositório somente para leitura.

## Automação no GitHub

Abra uma Issue com título começando por `agente:`. O workflow verifica se a solicitação veio do proprietário, membro ou colaborador, executa Qwen 3 4B no runner e propõe alterações em uma Pull Request. Revise a PR antes de integrar.

O GitHub Actions tem cotas e limites. A execução não é ilimitada e pode demorar para baixar o modelo. A automação depende de Actions habilitado no repositório.

## Testes

```bash
python -m compileall -q blacklizt_local.py blacklizt_web.py tests
python -m unittest discover -s tests -v
```

O workflow **BlackLizt checks** executa esses testes a cada push para `main` e em Pull Requests.

## Privacidade e limites

- A interface web escuta apenas em `127.0.0.1`; não fica exposta à rede por padrão.
- O histórico da interface fica no armazenamento local do navegador.
- As conversas são enviadas ao Ollama local para gerar respostas.
- O agente pode errar. Revise alterações de código e Pull Requests.
- O projeto não inclui uma API comercial nem promete uso ilimitado gratuito.
