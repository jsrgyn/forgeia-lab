# 65 · Áudio local

Base ae95e6fb65ab108418e25924a270d9ae7ac01261 conferida por fetch na branch forgeia/ciclo-4-56-80. Arquivos alterados além dos índices e deste relatório: apps/api/{admin,audio65,sound65,video64,movie64,bridge60}.py, apps/web/{Admin,AudioLab}.jsx, tests/{audio65.py,tela65.mjs} e matriz de habilidades.

## Operação, evidências e roteiro para a etapa 80

Lia abre Administração → Áudio local. Informar texto fictício até 150 bytes, idioma e intervalo opcional de caracteres, a partir de zero e sem incluir o fim. Gerar, cancelar ou retomar e atualizar a narração. Conferir os picos PCM e a taxa de erro por palavra (distância de edição de palavras dividida pelo total de referência). Davi aprova. Baixar o WAV ou usar trecho de até 65 caracteres em Vídeo local e aguardar nova aprovação do vídeo. Não há publicação externa nem atribuição de skills a personas.

Sem pesos autorizados, o simulador representa cada byte UTF-8 por duas frequências e decodifica o PCM por correlação. Não produz voz humana inteligível e não reconhece fala natural. A clonagem fica indisponível. No contêiner sem rede da 60, FFmpeg da 64 corta amostras, mistura trilha de 100 Hz e efeito de 200 Hz e normaliza o pico por ganho linear. WAV PCM mono 8 kHz. A montagem do vídeo reconstitui o WAV e confere SHA-256 antes da multiplexação.

Contratos locais de [síntese](https://cloud.google.com/text-to-speech/docs/reference/rest/v1/text/synthesize) e [reconhecimento](https://cloud.google.com/speech-to-text/docs/reference/rest/v1/speech/recognize) do Google Cloud recebem texto e áudio aprovados. Serviços proprietários desativados, sem credencial, custo ou validação externa.

## Reprodução na raiz

Com a VM exclusiva ativa, executar sh lab32 build e FORGEIA_ENV=simulation sh lab32 up. Manter FORGEIA_ENV=simulation sh lab32 portal em outro terminal para http://127.0.0.1:4232. Usar dados fictícios.

```sh
. ./engine.sh
docker exec -i forgeia33-simulation-api-1 python - < tests/audio65.py
node tests/tela65.mjs
docker exec -i forgeia33-simulation-api-1 python - < tests/video64.py
```

## Reversão

Reverter o commit desta etapa em revisão própria, reconstruir as imagens e repetir a subida do perfil. Não remover volumes nem registros do diário. As verificações são locais, sem produção e sem CI obrigatória detectada.

Ensaio 2cbd6c passou com cancelamento, retomada, 16320 amostras em 2,04 s, pico 2919 → 20000 e WER 0 no trecho sintético. Recusadas voz pessoal, clonagem, acesso de Boreal e download sem aprovação. Vídeo 1aea48cdeb73 recebeu a narração aprovada. Regressão caef06 manteve os hashes da 64 nas três proporções. Playwright confirmou transcrição e pico normalizado em .local/tmp/tela65-{390,1280}.png.
