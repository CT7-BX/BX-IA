# BlackLizt

**BlackLizt é uma interface de IA que executa o modelo no próprio navegador.** Não usa Ollama, servidor de inferência, chave de API ou cobrança por mensagem.

## Abrir o site

Depois que o workflow **Deploy BlackLizt to GitHub Pages** concluir a primeira publicação:

https://ct7-bx.github.io/BX-IA/

Se o site ainda não abrir, confira a aba Actions e aguarde o workflow de publicação terminar.

## Como funciona

- Interface estática publicada pelo GitHub Pages.
- Inferência no dispositivo usando Transformers.js e ONNX Runtime Web.
- Modelo aberto: Qwen2.5 0.5B Instruct, quantização Q4.
- Prioriza WebGPU e tenta WASM como alternativa.
- Histórico das conversas salvo no armazenamento local do navegador.
- Sem chamadas a APIs de modelos durante a conversa.

## Primeiro uso

1. Abra o site em um navegador compatível.
2. Toque em **Baixar e carregar modelo**.
3. Aguarde o download e a inicialização do modelo.
4. Envie uma mensagem. A geração acontece no dispositivo.

**Atenção ao tamanho:** os pesos Q4 publicados para este modelo ocupam aproximadamente 786 MB, além dos arquivos do runtime. É necessário ter conexão e espaço/memória disponíveis durante a primeira carga. Em celulares, especialmente aparelhos com pouca memória, o navegador pode não conseguir inicializar o modelo. WebGPU costuma ser mais rápido; WASM pode ser bem mais lento.

O navegador pode limpar o cache para liberar espaço. Portanto, não é possível prometer funcionamento offline permanente em todos os dispositivos. Depois que os arquivos estiverem armazenados em cache, o uso offline pode funcionar, desde que o navegador preserve esses dados e a página/runtime também estejam disponíveis.

## Privacidade

As mensagens são processadas pelo modelo no aparelho e o histórico fica no armazenamento local do navegador. Na primeira carga, o navegador baixa a biblioteca do Transformers.js e os arquivos do modelo a partir dos respectivos distribuidores. Não há backend próprio recebendo o conteúdo das conversas.

## Limitações conhecidas

- Um modelo de 0.5B é compacto, mas tem qualidade e capacidade inferiores às IAs grandes hospedadas em servidores.
- O desempenho depende do navegador, memória e suporte a WebGPU/WASM.
- O GitHub Pages hospeda apenas os arquivos estáticos; ele não executa a IA.
- A primeira carga não é offline: biblioteca e modelo precisam ser baixados.
- O projeto ainda precisa ser validado em diferentes aparelhos e navegadores.

## Desenvolvimento

O repositório mantém também os protótipos anteriores em Python (blacklizt_local.py e blacklizt_web.py). A interface pública nova não depende deles.

Para validar os arquivos Python e a sintaxe JavaScript:

    python -m compileall -q blacklizt_local.py blacklizt_web.py tests
    python -m unittest discover -s tests -v
