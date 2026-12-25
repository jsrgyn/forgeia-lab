# 84 · Edição e leitura profissional de Markdown

Estado: validada localmente em 2026-12-24T21:04:31-03:00. Iniciada por outra sessão e auditada, testada e concluída nesta. Sem push (docs/decisoes.md).

## Entregue

- `apps/web/Markdown84.jsx`: CodeMirror 6 (npm, MIT) com linhas, dobramento, busca e substituição, múltiplos cursores, sugestões de referências e atalhos. Prévia em elementos React, sem innerHTML. Mermaid restrito a fluxogramas desenhados em SVG próprio.
- `apps/web/Editorial.jsx`: pastas, abas, favoritos, recentes, busca global, filtros, etiquetas, caminho, tela cheia, largura ajustável, três temas, cinco modos com rolagem sincronizada, rascunho automático e recuperação, comparação, comentários e recuperação por nova versão.
- `apps/api/md84.py`: HTML com CSP e texto para PDF, front matter como dado.
- `apps/api/editor47.py`: 20 tipos com modelos, concorrência por versão-base, controles de RAG, publicação por outra pessoa, índice oficial só com a versão publicada, arquivamento com expurgo do índice, lote MD e exportação MD, HTML, PDF, ZIP e pasta.
- O editor também é usado nas instruções de Personalidades e especializações.
- `tests/suite.sh`: serviços em paralelo, telas e HTTP em série.

## Verificação

```sh
sh lab32 build && FORGEIA_ENV=simulation sh lab32 up
FORGEIA_ENV=simulation sh lab32 portal   # outro terminal
docker exec -i forgeia33-simulation-api-1 python -Bu - < tests/markdown84.py
sh tests/suite.sh host:service40 tela47.mjs tela84.mjs
sh tests/regression79.sh
```

Observado: edição concorrente recusada com autor e versão; imagem externa e base sem gestão recusadas; rascunho fora do índice; citação `md:<slug> v2` após aprovação; HTML sem script e com CSP; arquivamento remove do índice; v1 recuperada como v4. Tela em 390×850, 850×390, 800 e 1280 sem rolagem horizontal. DBA Multiplataforma editado pela tela com nova versão. Rag81, rag82, profiles83, library83, google83 e telas 81 a 83c repetidas sem falha. As 12 suítes da regressão passaram; service40 só após ativar o encaminhador da porta 4232.

Ocorrência: `tela47` expirou uma vez no login logo após `tela82` e passou em três repetições simultâneas. Causa não determinada.

## Limites

Mermaid: apenas graph/flowchart TD, TB e LR com arestas simples. PDF é texto corrido, até 80 linhas. Links externos são exibidos e não seguidos. Favoritos, recentes e rascunhos ficam no navegador.

## Reversão

Reverter o commit da 84. As versões editoriais continuam no histórico; campos novos são ignorados pela 47.
