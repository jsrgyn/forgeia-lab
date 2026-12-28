# 62 · Revisão linguística

Base ebb482d63058eff3d3a05d2d1ca32372e0a1e9a0 conferida por fetch na branch forgeia/ciclo-4-56-80. Arquivos alterados além dos índices e deste relatório: apps/api/{admin,bridge60,check62,text62}.py, apps/web/{Admin,TextReview}.jsx, tests/{text62.py,tela62.mjs}, docs/decisoes.md e matriz de habilidades.

## Operação, evidências e roteiro para a etapa 80

Em Aurora, Ana configura idioma e glossário em Administração → Revisão de texto. O guia por organização recebe nova versão a cada gravação. Lia pode gerar texto no Gateway de IA e selecionar um pedido concluído ou digitar material fictício. O teste de integração pressupõe pelo menos um texto concluído da 61. Aceitar ou rejeitar individualmente e justificar. Escolher tom e canal para gerar uma proposta. Consultar histórico. A ferramenta é de revisão humana, sem conceder novas permissões de agente. A atribuição a Bia e ao kit de Social & Conteúdo fica na 71.

O corretor próprio por regras roda na ponte mcp60 com rede none. Sem downloads, modelos ou serviços de terceiros. Português brasileiro é o padrão. Inglês e espanhol têm somente regras demonstrativas. Não há equivalência com LanguageTool nem conexão com fornecedor. Os sete tons e três canais usam abertura e identificação do canal com corpo preservado literalmente. Apenas a autoria pode decidir cada trecho. Versões de tom preservam o texto vigente e não publicam conteúdo.

Servidor d4a1de encontrou 12 de 12 casos positivos, um por categoria, sem falsos positivos ou omissões no conjunto de 12 erros e cinco controles. O corpus curto não mede desempenho geral. Confirmados aceite parcial, recusa de decisão duplicada, histórico, três tons, recusa de troca de nome, número e data, bloqueio de urgência enganosa, isolamento e leitura de ativo gerado no gateway. Playwright confirmou aceitação e rejeição separadas, justificativas e geração de variante. Capturas .local/tmp/tela62-{390,1280}.png sem transbordamento. Sem migração. Para desfazer uma mudança no guia, salvar os valores anteriores como nova versão.

## Reprodução na raiz

Com a VM exclusiva ativa, executar sh lab32 build e FORGEIA_ENV=simulation sh lab32 up. Manter FORGEIA_ENV=simulation sh lab32 portal em outro terminal para http://127.0.0.1:4232. Usar dados fictícios.

```sh
. ./engine.sh
docker exec -i forgeia33-simulation-api-1 python - < tests/text62.py
node tests/tela62.mjs
docker exec -i forgeia33-simulation-api-1 python - < tests/central60.py
```

## Reversão

Reverter o commit desta etapa em revisão própria, reconstruir as imagens e repetir a subida do perfil. Não remover volumes nem registros do diário. As verificações são locais, sem produção e sem CI obrigatória detectada.

Regressão da ponte MCP 7e2322 passou em stdio, HTTP, Builder, aprovação, isolamento e revogação.
