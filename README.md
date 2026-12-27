# BlackLizt

**BlackLizt é uma interface de IA que executa o modelo no próprio navegador.** Não usa Ollama, servidor de inferência, chave de API ou cobrança por mensagem.

## Abrir o site

Depois que o workflow **Deploy BlackLizt to GitHub Pages** concluir a primeira publicação:

https://ct7-bx.github.io/BX-IA/

Se o site ainda não abrir, confira a aba Actions e aguarde o workflow de publicação terminar.

## Como funciona

- Interface estática publicada pelo GitHub Pages.
- Inferência no dispositivo usando Transformers.js e ONNX Runtime Web.
- Modelos abertos selecionáveis: Qwen2.5 0.5B Instruct (mais leve) e Qwen2.5 1.5B Instruct (mais capaz), quantização Q4.
- Prioriza WebGPU e tenta WASM como alternativa.
- Histórico das conversas e memória personalizada salvos no armazenamento local do navegador.
- Exportação e importação de backup JSON.
- Controles de nova conversa e memória acessíveis também em telas pequenas.
- Service worker para manter a estrutura básica do site disponível após uma primeira visita online.
- Pesquisa web gratuita no navegador: Wikipédia, Stack Overflow, GitHub e DuckDuckGo Instant Answer; pode ser acionada pelo botão ou automaticamente em perguntas sobre informações atuais/técnicas.\n- Fontes e links são apresentados para conferência; resultados externos são enviados como contexto ao modelo local.\n- Sem APIs pagas ou chamadas a serviços de inferência durante a conversa.

## Pesquisa na internet\n\nUse **Pesquisar na internet** para buscar uma consulta explicitamente. Perguntas sobre versões, notícias, documentação, erros, GitHub, preços e informações atuais também tentam pesquisar automaticamente. A busca usa endpoints públicos gratuitos e depende de conexão, disponibilidade dos serviços e permissões CORS do navegador; não é um mecanismo de busca universal e alguns provedores podem falhar temporariamente. A IA continua executando localmente.\n\n## Escolha do modelo\n\nNo seletor superior, escolha Qwen2.5 0.5B para menor consumo ou 1.5B para respostas potencialmente melhores, com maior uso de memória e tempo de carga. A troca deve ser feita antes de carregar o modelo; para trocar depois, recarregue a página e escolha o outro modelo. Um modelo maior não garante qualidade equivalente a serviços de IA grandes.\n\n## Primeiro uso

1. Abra o site em um navegador compatível.
2. Toque em **Baixar e carregar modelo**.
3. Aguarde o download e a inicialização do modelo.
4. Envie uma mensagem. A geração acontece no dispositivo.

**Atenção ao tamanho:** os pesos Q4 publicados para este modelo ocupam aproximadamente 786 MB, além dos arquivos do runtime. É necessário ter conexão e espaço/memória disponíveis durante a primeira carga. Em celulares, especialmente aparelhos com pouca memória, o navegador pode não conseguir inicializar o modelo. WebGPU costuma ser mais rápido; WASM pode ser bem mais lento.

O navegador pode limpar o cache para liberar espaço. Portanto, não é possível prometer funcionamento offline permanente em todos os dispositivos. Depois que os arquivos estiverem armazenados em cache, o uso offline pode funcionar, desde que o navegador preserve esses dados e a página/runtime também estejam disponíveis.

## Privacidade

As mensagens, arquivos de texto e imagens são processados localmente no aparelho. Imagens passam por um modelo adicional de legenda visual; isso fornece uma descrição textual, não uma compreensão visual completa. PDFs, documentos Office e arquivos binários ainda não têm extração de conteúdo. As mensagens são processadas pelo modelo no aparelho e o histórico/memória ficam no armazenamento local do navegador. O botão **Exportar** baixa um backup JSON das conversas e da memória. Na primeira carga, o navegador baixa a biblioteca do Transformers.js e os arquivos do modelo a partir dos respectivos distribuidores. Não há backend próprio recebendo o conteúdo das conversas.

## Visibilidade do repositório

O repositório está atualmente **público**. Isso permite publicar o site gratuitamente no GitHub Pages em uma conta pessoal gratuita. O código-fonte e os arquivos do projeto ficam visíveis para qualquer pessoa; conversas e memória não são enviadas ao GitHub, pois ficam no navegador. Para manter o repositório privado e continuar usando GitHub Pages, pode ser necessário um plano GitHub que ofereça Pages para repositórios privados.

## Limitações conhecidas

- Um modelo de 0.5B é compacto, mas tem qualidade e capacidade inferiores às IAs grandes hospedadas em servidores.
- O desempenho depende do navegador, memória e suporte a WebGPU/WASM. O modelo 1.5B exige mais recursos que o 0.5B.
- O GitHub Pages hospeda apenas os arquivos estáticos; ele não executa a IA.
- A primeira carga não é offline: biblioteca e modelo precisam ser baixados.
- O projeto ainda precisa ser validado em diferentes aparelhos e navegadores.

## Agente de código no GitHub

O agente de código é acionado por uma Issue cujo título começa exatamente com `agente:`. Crie a Issue com a tarefa no corpo e acompanhe a execução em **Actions**. Comentários de OWNER, MEMBER e COLLABORATOR também entram no contexto. Ao concluir, o agente abre um Pull Request para revisão; `memory.md`, quando alterado, é atualizado diretamente na branch padrão.

O workflow instala o Ollama e baixa `qwen3:4b` temporariamente no runner do GitHub Actions. Não exige chave de API de IA nem serviço pago de inferência. A interface do site continua independente do Ollama e roda no navegador. O agente de repositório usa o runtime local temporário do runner para executar o modelo.

## Desenvolvimento

O repositório mantém também os protótipos anteriores em Python (blacklizt_local.py e blacklizt_web.py). A interface pública nova não depende deles.

Para validar os arquivos Python e a sintaxe JavaScript:

    python -m compileall -q blacklizt_local.py blacklizt_web.py tests
    python -m unittest discover -s tests -v


## Limpar cache e reinstalar o modelo

Use **Limpar cache / reinstalar** no cabeçalho para remover caches locais do Transformers.js (quando identificados pelo navegador) e invalidar o marcador local de modelo instalado. Conversas e memória são preservadas. Depois toque em **Baixar e carregar modelo** para baixar os pesos novamente. O botão não apaga o cache do site nem os dados das conversas. A disponibilidade do armazenamento depende do navegador e do espaço livre.

## Desempenho

A geração usa um limite padrão de 384 tokens e um histórico recente menor para reduzir latência e consumo de memória. Respostas mais curtas tendem a ser mais rápidas; para tarefas extensas, peça continuação ou detalhe adicional. Modelos maiores exigem mais memória e podem ser mais lentos.
