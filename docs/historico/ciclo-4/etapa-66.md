# 66 · Motor de documentos

Base 24a46dc6234da483eccda6c4312349139f99b024 conferida por fetch na branch forgeia/ciclo-4-56-80. Arquivos alterados além dos índices e deste relatório: prepare66, profiles32.py, apps/api/{Dockerfile66,office66.lock,office66.py,documents66.py,admin.py}, apps/web/{server.js,Admin.jsx,Documents.jsx}, tests/{documents66.py,tela66.mjs} e matriz de habilidades.

## Operação, evidências e roteiro para a etapa 80

Executar sh prepare66 antes do primeiro build e ao alterar o serviço. O índice trixie 13.8 do Debian, validado por sqv com chave da imagem oficial, identificou 216 pacotes de main para Linux arm64. Os caminhos e SHA-256 estão em office66.lock. O script baixa apenas esses pacotes públicos e repete a conferência antes da instalação offline. A tentativa inicial com apt-get --no-download recusou caminhos relativos. dpkg sem ordenação falhou nas pré-dependências. Corrigido com caminhos absolutos no APT e build sem rede.

LibreOffice 25.2.3 (MPL-2.0), python3-uno, python-docx 1.1.2 (MIT), openpyxl 3.1.5 (MIT), ReportLab 4.3.1 (BSD) e pypdf 5.4.0 (BSD) em serviço sem rede, usuário 10001, sistema de arquivos somente leitura, perfil temporário por execução. Licenças por pacote em /usr/share/doc no contêiner. O banco guarda cópias imutáveis no diário e versões do título do modelo por organização. Sem macros ou execução de arquivos enviados. O inspetor aceita pacotes Office de até 300 kB, recusa conteúdo ativo e vínculos externos e guarda apenas o hash. Não há limpeza silenciosa do original. Os artefatos são construídos de novo a partir de campos fictícios, sem metadados pessoais reais.

Ana configura o título em Administração → Documentos locais. Lia escolhe formato, versões de texto e quantidades. Davi aprova antes do download. DOCX inclui título, sumário, comentário e alteração rastreada com autoria simulada. XLSX usa preço 2 e fórmulas de linha e soma, gráfico e validação. PPTX gera slide com título e texto. O PDF de ensaio mescla duas páginas, aplica marca de simulação, gira e separa a segunda, lê a tabela delimitada e confere o formulário. Sem OCR, assinatura real ou extração genérica de tabelas complexas. HTML, Markdown e CSV são intercâmbio por arquivo. Nenhum vínculo de persona novo. Motor para uso posterior nos kits.

Sonda isolada confirmou duas alterações aceitas pelo Writer em cópia, total 60 → 62 → 60 no Calc, PPTX gerado e campo Aurora lido no PDF. Para reversão, preservar também o volume de comunicação e parar somente o novo serviço antes de reverter.

## Reprodução na raiz

Com a VM exclusiva ativa, executar sh lab32 build e FORGEIA_ENV=simulation sh lab32 up. Manter FORGEIA_ENV=simulation sh lab32 portal em outro terminal para http://127.0.0.1:4232. Usar dados fictícios.

```sh
. ./engine.sh
docker exec -i forgeia33-simulation-api-1 python - < tests/documents66.py
node tests/tela66.mjs
```

## Reversão

Reverter o commit desta etapa em revisão própria, reconstruir as imagens e repetir a subida do perfil. Não remover volumes nem registros do diário. As verificações são locais, sem produção e sem CI obrigatória detectada.

Ensaio 2b8297 passou com os sete formatos, macro e pacote truncado recusados, original idêntico, validação de alterações no Writer, fórmulas e gráfico no Calc, formulário e rotação no PDF e recusa de Boreal. Playwright conferiu 2 × (8 + 13) = 42 na planilha em .local/tmp/tela66-{390,1280}.png. Inspeção do serviço confirmou rede none, usuário 10001:10001 e raiz somente leitura.
