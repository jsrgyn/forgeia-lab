# 63 · Estúdio de imagem

Base 23c370cc476f29d65e2699c3bb13b186441faa79 conferida por fetch na branch forgeia/ciclo-4-56-80. Arquivos alterados além dos índices e deste relatório: prepare63, .dockerignore, apps/api/{Dockerfile,image63.lock,admin.py,art63.py,image63.py,bridge60.py}, apps/web/{Admin,Studio}.jsx, tests/{image63.py,tela63.mjs} e matriz de habilidades.

## Operação, evidências e roteiro para a etapa 80

Antes do primeiro build executar sh prepare63. [Pillow 13.0.0](https://pypi.org/project/pillow/13.0.0/) MIT-CMU, wheel Linux arm64 conferido por SHA-256 com o registro público e image63.lock. Instalação offline na imagem, sem modelo ou peso. O motor geométrico processa as camadas no contêiner sem rede. O briefing determina a distribuição das formas. As instruções são opções fechadas. A remoção de fundo desliga a camada de fundo própria. Não há segmentação de fotografias nem upload de pessoas ou marcas.

Lia abre Administração → Estúdio de imagem, registra o briefing e as declarações, gera, varia, muda a paleta e aplica a marca da organização. Conferir a prévia. Davi aprova a versão. Exportar PNG, JPEG, WebP, SVG sanitizado ou PDF. Inserir no post ou documento gera HTML local com a imagem incorporada e rótulo. A autoria pode inserir no design da 49 a partir da etapa Wireframe. Uma nova edição invalida a aprovação. Nenhuma publicação. Nenhuma skill ou persona alterada. A atribuição ao kit de Design fica na 69.

**Contratos sem execução externa.** [Google Gemini](https://ai.google.dev/gemini-api/docs/image-generation) fornece o contrato de client.interactions.create com gemini-nano-banana-3. Para Canva, conferir [designs](https://www.canva.dev/docs/connect/api-reference/designs/create-design/), [ativos](https://www.canva.dev/docs/apps/rest-apis/reference/assets/create-asset-upload-job/), [exportação](https://www.canva.dev/docs/connect/api-reference/exports/create-design-export-job/), [autofill](https://www.canva.dev/docs/connect/api-reference/autofills/create-design-autofill-job/) e [upload do Apps SDK](https://www.canva.dev/docs/apps/api/latest/asset-upload/). Os contratos locais montam parâmetros a partir do briefing e do PNG aprovado. IDs de design e modelo são fictícios. Não há credenciais, chamada real, verificação do plano ou SDK comercial instalado. Sujeitos aos termos dos fornecedores. Adaptadores desativados.

Ensaio 274b39 confirmou cinco formatos, canal alfa, composição, edição e marca, aprovação, bloqueio de pessoa identificável, direitos insuficientes e conteúdo proibido, uso em dois HTMLs e hash no protótipo, isolamento e invalidação após edição.

## Reprodução na raiz

Com a VM exclusiva ativa, executar sh lab32 build e FORGEIA_ENV=simulation sh lab32 up. Manter FORGEIA_ENV=simulation sh lab32 portal em outro terminal para http://127.0.0.1:4232. Usar dados fictícios.

```sh
. ./engine.sh
docker exec -i forgeia33-simulation-api-1 python - < tests/image63.py
node tests/tela63.mjs
docker exec -i forgeia33-simulation-api-1 python - < tests/design49.py
```

## Reversão

Reverter o commit desta etapa em revisão própria, reconstruir as imagens e repetir a subida do perfil. Não remover volumes nem registros do diário. As verificações são locais, sem produção e sem CI obrigatória detectada.

Rodada final defa85 verificou também identidade dos bytes da peça nos contratos locais. Regressão design49 passou até a entrega v10. Playwright confirmou criação, aplicação da marca e imagem 1080 px sem estouro de largura em .local/tmp/tela63-{390,1280}.png.
