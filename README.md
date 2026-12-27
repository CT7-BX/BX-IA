# BlackLizt

IA de código aberto executada no navegador, sem chave de API paga. O modelo é baixado para o dispositivo e a geração ocorre localmente.

## Aplicativo

- Chat: https://ct7-bx.github.io/BX-IA/
- Painel local Owner/Staff: https://ct7-bx.github.io/BX-IA/admin.html
- Repositório: https://github.com/CT7-BX/BX-IA

## Capacidades atuais

- Modelos Qwen2.5 0.5B e 1.5B via Transformers.js; o 0.5B prioriza velocidade e o 1.5B oferece mais capacidade, com maior custo de memória.
- WebGPU quando disponível e fallback WASM.
- Pesquisa pública em Wikipédia, Stack Overflow, GitHub e DuckDuckGo Instant Answer.
- Histórico e memória no armazenamento local do navegador.
- Anexos de texto, imagens (descrição por modelo separado), PDF, DOCX e XLSX.
- Exportação/importação de backup.
- Limpeza de cache do modelo e reinstalação.
- Painel local para ajustar modelo, tamanho de geração, temperatura, contexto e instruções do sistema.\n- Base de conhecimento local: até 20 documentos de texto, 150 KB por arquivo e aproximadamente 1 MB combinado; o chat seleciona até cinco documentos relevantes por pergunta, com limite de contexto para reduzir a lentidão.
- Verificação de commits e atualização do service worker.

## Painel Owner/Staff

Abra `admin.html` pelo link acima. O painel ajusta as configurações guardadas no armazenamento local do mesmo navegador. As alterações são lidas pelo chat na próxima carga; recarregue a página principal para aplicar a troca de modelo.

**Limite de segurança importante:** GitHub Pages é hospedagem estática. O painel atual não autentica usuários, não cria permissões remotas e não deve guardar senhas, tokens ou segredos. Qualquer pessoa que conheça a URL pode abrir a página, e as configurações ficam apenas naquele navegador. Um painel real de Owner/Staff, com contas e funções separadas, exige backend com autenticação e autorização no servidor.

## Tamanho das respostas

O limite fixo anterior de 384 tokens foi removido. O padrão agora é 1024 tokens, ajustável no painel até 8192. Isso não significa geração ilimitada: cada modelo tem uma janela de contexto e o navegador tem memória finita. Aumentar o tamanho pode deixar o aparelho lento, consumir muita memória ou interromper a geração. O modelo local também pode ter menor qualidade de raciocínio que modelos grandes hospedados. A seleção de documentos relevantes e o contexto mais curto reduzem o trabalho por resposta; a geração não é transmitida em streaming e o tempo real ainda depende do hardware.

O painel permite ajustar:
- modelo local;
- tamanho máximo da geração;
- temperatura;
- quantidade de mensagens anteriores no contexto;
- instruções permanentes do sistema.

## Atualizações e autonomia

O aplicativo verifica atualizações do service worker e o painel consulta o último commit da branch principal. O agente pode receber tarefas por Issues com título iniciado por `agente:` e preparar mudanças no repositório.

**As atualizações de código não são aplicadas sem revisão.** O fluxo recomendado é: agente propõe mudança → testes automáticos → revisão do proprietário → publicação pelo GitHub Actions. Isso reduz o risco de uma alteração defeituosa ou instrução maliciosa quebrar a IA. O painel pode atualizar os arquivos publicados, mas não dá ao modelo permissão irrestrita para reescrever e publicar a si próprio.

## Primeira utilização

1. Abra o chat em um navegador compatível.
2. Escolha o modelo e toque em **Baixar e carregar modelo**.
3. Aguarde o download inicial dos pesos e do runtime.
4. Envie uma mensagem.

A primeira carga exige internet e espaço livre. O cache pode ser removido pelo navegador; nesse caso, use **Limpar cache / reinstalar**. A velocidade depende do dispositivo, do navegador e de WebGPU/WASM.

## Privacidade

As conversas e a memória ficam no armazenamento local do navegador. As pesquisas enviam a consulta a serviços públicos de pesquisa. Na primeira execução, o runtime e os pesos do modelo são baixados de distribuidores externos. Não há servidor próprio de inferência nem cobrança por mensagem.

## Testes

O workflow **BlackLizt checks** valida sintaxe Python/JavaScript e executa os testes unitários. O workflow **Deploy BlackLizt to GitHub Pages** publica os arquivos estáticos. A aprovação dos testes não substitui a validação manual em cada aparelho.

## Desenvolvimento

```bash
python -m compileall -q blacklizt_local.py blacklizt_web.py tests
python -m unittest discover -s tests -v
```
