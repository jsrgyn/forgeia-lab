# 64 · Vídeo local

Base 28be65c7af944253996863e3d6ff8eac97889cb9 conferida por fetch na branch forgeia/ciclo-4-56-80. Arquivos alterados além dos índices e deste relatório: prepare64, .dockerignore, apps/api/{Dockerfile,video64.lock,admin.py,movie64.py,video64.py,bridge60.py}, apps/web/{Admin,Video}.jsx, tests/{video64.py,tela64.mjs} e matriz de habilidades.

## Operação, evidências e roteiro para a etapa 80

Antes do primeiro build executar sh prepare64. A imagem usa [imageio-ffmpeg 0.8.2](https://pypi.org/project/imageio-ffmpeg/0.8.2/) BSD-2-Clause com wheel fixado por SHA-256. Executável FFmpeg n9.0.2-17-g2a571b6068-20260930, licença GPL 3 ou posterior conferida com -L em contêiner isolado, sem instalação no host.

Lia acessa Administração → Vídeo local. Informar uma cena curta por linha, proporção, segundos por cena e orçamento fictício. Montar e acompanhar em Atualizar montagem. A fila permite cancelamento e retomada por tentativa. A composição usa imagens da 63, legendas impressas, trilha e narração simulada com tons, sem fala inteligível. As cenas viram cartões estáticos com tempos de início e fim. A prévia inclui miniatura e legendas nos formatos SRT e WebVTT. Davi aprova antes do download do MP4. Não há publicação ou integração externa ativa. Nenhum novo vínculo de agente. O kit de Bia fica na 71.

O [guia oficial de vídeo do Google](https://ai.google.dev/gemini-api/docs/video) indica desativação dos modelos Veo 3.1 Preview. Contrato de [Gemini Omni](https://ai.google.dev/gemini-api/docs/omni) simula client.interactions.create e output_video.data, com o arquivo gerado pelo FFmpeg local. A fila, os limites e a consulta de estado são internos. Sem conta ou custo real. Não há validação externa. O transcodificador roda no serviço mcp60 sem rede. O teste decodifica áudio e vídeo e confere dimensões e duração antes de aceitar o arquivo. Acessibilidade verificada por legenda, contraste e presença de faixa, sem teste com pessoas.

## Reprodução na raiz

Com a VM exclusiva ativa, executar sh lab32 build e FORGEIA_ENV=simulation sh lab32 up. Manter FORGEIA_ENV=simulation sh lab32 portal em outro terminal para http://127.0.0.1:4232. Usar dados fictícios.

```sh
. ./engine.sh
docker exec -i forgeia33-simulation-api-1 python - < tests/video64.py
node tests/tela64.mjs
```

## Reversão

Reverter o commit desta etapa em revisão própria, reconstruir as imagens e repetir a subida do perfil. Não remover volumes nem registros do diário. As verificações são locais, sem produção e sem CI obrigatória detectada.

Ensaio e18061 passou nos três perfis de seis segundos. SHA-256 conferido, respectivamente 9:16 39f4f9eefccbb2150a55b680c4934fea0140cf3c199437ef528bcbe74354feec, 16:9 7a75fba34b0ce0948d23144af0e2140660f295d467ca080e12f834cbcc355346 e 1:1 a23d41b0b9160db1591f4858a3582257ebc636df8b5303f17509d91f51611f49. Recusados 32 segundos, orçamento insuficiente, adaptador real, download sem aprovação e outra organização. Cancelamento e retomada confirmados. As legendas mudaram em 3 s e encerraram em 6 s. Playwright confirmou a montagem, a miniatura e a ausência de estouro em .local/tmp/tela64-{390,1280}.png.
