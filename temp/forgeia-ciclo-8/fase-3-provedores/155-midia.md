# 155 · Imagem, vídeo, áudio e fala

Fase 3 · Depende de: 154 · Pedidos 5 e 6

## Objetivo

Um agente cadastrado para mídia produz a peça de verdade, dentro das regras do provedor, e a entrega passa pela mesma avaliação dos outros arquivos.

## Ponto de partida

- `image63.py`, `video64.py`, `audio65.py`, `movie64.py` e `sound65.py` geram peças sintéticas e têm revisão, marca e montagem. `arquivos.py` guarda e decide sobre qualquer arquivo.
- **Sora foi desligado em 24/09/2026.** "ChatGPT vídeo" não existe mais como serviço. Veo 3.1 Preview também saiu. Várias vozes da OpenAI saem em 06/01/2027. Confira o [FONTES.md](../FONTES.md) e a página de desligamentos no dia.

## Construir

1. **Capacidade na ficha do provedor**: gerar imagem, editar imagem, gerar vídeo, falar, transcrever e entender imagem, com formatos, tamanhos, duração, referência aceita, custo e se a resposta demora.
2. **Imagem**: Gemini (família Nano Banana) e OpenAI. Texto para imagem, edição com imagem de referência, proporção e quantidade.
3. **Vídeo**: Gemini, com o modelo vigente. A tela diz que a OpenAI não oferece mais vídeo por API. O contrato aceita outro provedor quando houver.
4. **Áudio**: fala e transcrição com OpenAI, Gemini e ElevenLabs, só com modelo que continue ativo. Voz clonada fica fora.
5. **Trabalho demorado**: pedido enviado, identificador guardado, consulta com intervalo crescente, cancelamento, prazo e retomada depois de reiniciar. O arquivo é baixado logo, pelo serviço de saída, porque o endereço vence.
6. **Orçamento por peça** antes de gerar: preço estimado, quantidade máxima e confirmação acima de um valor definido pela fábrica. Vídeo pede confirmação por padrão.
7. **Regras de conteúdo**: direitos sobre a referência enviada, pessoa real só com declaração de autorização, menor de idade recusado, selo de conteúdo gerado por IA e metadado de origem mantidos. Recusa do provedor aparece com o motivo, sem tentar contornar.
8. **Agentes de mídia** no catálogo de profissões: ilustrador, diretor de vídeo, locutor, editor e revisor de marca. Cada um só ativa com uma conexão que tenha a capacidade.
9. **Cadeia entre agentes**: roteiro (texto) → imagens → narração → vídeo → montagem local com FFmpeg → revisão de marca → decisão humana. Cada passo recebe o arquivo do anterior, com versão e hash.
10. **Simulação** mantém os geradores sintéticos, com as mesmas telas e o selo.

## Pronto quando

- O servidor de contrato cobre resposta imediata, trabalho demorado, recusa de conteúdo, arquivo corrompido, tipo trocado, endereço vencido e queda no meio.
- A cadeia do item 9 termina na simulação e contra o contrato, com a peça final em **Arquivos produzidos** e a trilha de cada parte.
- Reiniciar o worker durante um vídeo não gera nem cobra outro.
- Agente de vídeo ligado a um provedor sem vídeo não ativa e diz por quê.
- Modelo com desligamento marcado mostra a data. Modelo já desligado não aparece para escolha.
- Os limites de arquivo foram revistos para vídeo sem estourar a memória da API, com números.

## Commit

`feat(midia): [155] produzir imagem, vídeo e áudio com o provedor configurado`
