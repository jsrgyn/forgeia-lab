# 31 · Auditoria do ForgeIA

Base b1258c0c8aa66e0afa384be5f558c3d0a24ded96 em main e origin/main. Árvore inicial limpa, sem marcadores anteriores. Branch forgeia/ciclo-3-31-55 criada após fetch. Um único destino de envio igual ao de leitura. Sem hooks ativos encontrados ou pipeline versionado. CLI gh sem sessão. A API pública do projeto retornou zero regras para esta branch e zero workflows. Nenhum envio presumido. Os hashes dos 25 TXT estão no [índice](progresso.md).

## Fundamentos e percurso

[Histórico 01–30](../../progresso.md), [base 11](../refatoracao/base.md), [ensaio 30](../refatoracao/etapa-30.md). A 10 ficou pendente da revisão humana dos rótulos da 09. Preservar o simulador e suspender qualquer expansão para IA real. A evidência de 46 suítes da 30 pertence à execução anterior.

Em apps/api/fixtures.py linhas 22–31 e na base 11, Aurora D02 nasce v1, especifica exclusão de C002 v2, recebe autorização de Produto v3, plano v4 e aprovação v5. Seguem código v6, revisão v7 e integração v8. QA devolve v9 por C002 no CSV. Falta nova versão corrigida, revisão e aceite independente antes da autorização de release. D03 depende de D02. A [janela 28](../refatoracao/etapa-28.md) autorizou só D01 em fixture distinta. Importar seu relatório não move a fila. Suporte apenas encaminha.

## Superfícies e dados

- React em apps/web/main.jsx e proxy server.js. Em Queue, Board e Jobs ficam painel, demandas, fila, Kanban, decisões e agentes. Catalog, Memories e Skills cobrem conhecimento. Admin reúne estrutura, acessos e os módulos Units, Library, Roster, Connections, LocalAI, Models, Routing, Designer, Durable, Coordination, CodeAgent e Software. Live e Office apresentam operação e mapa. Janela da fixture 08 separada em 4188.
- FastAPI main.py sem OpenAPI público. GET /api/health consulta heartbeat. GET /api/internal/metrics mede operação. POST /api/session/{person} usa convite ou simulação local, origem, X-Lab, cookie HttpOnly, sessão de uma hora em memória e CSRF. POST /api/{recurso}/{project} para catalog, backlog, defects, jobs, admin e live. Este último transmite SSE. Conferir os decoradores em apps/api antes de ampliar o proxy.
- Migrações em apps/api/migrations/versions. projects, modules, members e ledger sustentam catálogo. queue_members, demand_events, defects e jobs separam decisões de execução. lab_orgs, org_events, selection_flags, nodes, affiliations, assignments, principals, grants_lab e admin_log armazenam vínculos e permissões. RLS por contexto de projeto não demonstra isolamento de ambiente. live_clock ordena event_outbox e live_events por projeto. durable e effects registram execução e efeitos.
- compose.yaml e compose.ciclo.yaml, lab e lab-ciclo usam PostgreSQL, API, worker e web. O ciclo usa tags locais, FORGEIA_ENSAIO e porta 4175. library.secret deriva HMAC por organização e referência com chave por projeto montada. Falta rotação por ambiente. Primeira intervenção na 32 antes de fixtures ou migração.
- Real local histórico em PostgreSQL, Chromium, Git de fixture e SQLite. Intercâmbio por arquivo em relatórios da janela e modelos de unidade. Contratos simulados para agentes, vetores e provedores. MySQL por metamodelo. Sem prova de OLMo real, pgvector ativo, serviços comerciais ou entrega externa. Conectores futuros sem suporte comprovado ficam desligados.

## Mapa de dependências

A coluna teste indica a verificação a executar na entrega indicada. Pronto se refere apenas ao componente citado. A volta deve preservar eventos e dados novos.

|Etapa e requisito|Base e situação|Teste proposto|Risco|Ação e retorno|
|---|---|---|---|---|
|32 perfis|Compose parcial|IDs iguais em dois bancos, produção isolada|escrita cruzada|validar destino antes de escrever, parar pilhas novas|
|33 operação|32, access parcial|expiração, banco fora, worker reiniciado|sessão indevida|endurecer acesso, voltar imagem compatível em cópia|
|34 acessibilidade|Queue e style parciais|sete tamanhos, zoom e teclado|ação cortada|aplicar tokens por componente, restaurar CSS anterior|
|35 painel|34, Office parcial|100 agentes, giro e SSE|duplicação|preservar seleção, voltar à lista|
|36 ZIP|33, Units parcial|fluxo e fábrica, marcador secreto|vazamento|fechar dependências e assinar, revogar download|
|37 promoção|36, importação parcial|ida e volta, falha no meio|privilégio herdado|prévia e transação, compensar arquivos|
|38 recuperação|32, snapshot parcial|terceira instância e chave ausente|reenvio|restaurar offline, manter origem congelada|
|39 catálogo|33, Library parcial|API fictícia e revogação|destino indevido|validar manifesto, desativar versão|
|40 API|39, FastAPI parcial, GraphQL ausente|paridade e escopos|elevação|serviços comuns, revogar clientes|
|41 saída|39, outbox parcial|rollback e duplicata|eco|assinar e limitar tentativas, pausar assinaturas|
|42 entrada|41, inbox sem evidência|duas recepções e uma tarefa|repetição|deduplicar e suspender origem|
|43 MCP|40, servidor ausente|dois perfis e proposta|ação sem escopo|delegar leitura, revogar audiência|
|44 correio|39 e 42, ausente|dois remetentes e TLS inválido|envio real|servidor fictício, suspender contas|
|45 canais|41 e 44, parcial em alertas|silêncio e cancelamento|cobrança repetida|registrar consentimento, pausar entregas|
|46 serviços|39, Git de fixture pronto|bare local e chamado único|push indevido|limitar branches, revogar bot|
|47 editorial|36, 43 e Catalog parcial|v1 fixada, v2 e ZIP|HTML ativo|sanitizar, restaurar versão aprovada|
|48 bancos|32 e 39, metamodelo parcial|SQLite e PostgreSQL, negar escrita|alias ambíguo|separar pools, revogar alias|
|49 design|39 e Designer parcial|protótipo com erro e vazio|ativo inseguro|validar importação, voltar versão|
|50 QA|28 e 39, testes locais prontos|falhar e retestar sem perder histórico|release sem prova|fixar SHA, bloquear runner|
|51 suporte|42, 46 e Live parcial|trace sintético e máscara|exposição|filtrar antes de indexar, suspender fonte|
|52 BI|48, metrics parcial|SQL versus cálculo independente|denominador zero|versionar métricas, voltar relatório|
|53 runtimes|50 e isolado.py parcial|válido, inválido e timeout|acesso ao host|fixar imagens, bloquear execução|
|54 ensaio|32–53, sem prova integrada|promoção, recuperação e agência|falsa prontidão|decidir por perfil, congelar filas|
|55 manuais|54, README e MANUAL parciais|cópia limpa e links|instruções obsoletas|cruzar menus e comandos, restaurar documentos anteriores|

## Verificações e reprodução

1. Na raiz, conferir git status -sb, git log --all --grep=ForgeIA-Step: e os hashes com shasum -a 256 temp/forgeia-ciclo-3-git/[0-9]*txt. Numeração contínua confirmada e textos lidos com trechos comuns deduplicados.
2. Em subshell executar `(. ./env.sh && docker compose -p forgeia-ciclo-src --env-file /dev/null -f compose.yaml -f compose.ciclo.yaml config -q)`. Configuração válida. Em `(. ./engine.sh && docker ps)` o contexto e o socket exclusivo corresponderam, mas o daemon não respondeu. `(. ./env.sh && colima status -p forgeia-lab)` confirmou VM parada. Não iniciar serviços na auditoria.
3. `python3 -B -c 'import ast,pathlib; [ast.parse(p.read_text()) for p in pathlib.Path("apps").rglob("*.py")]'` passou nos 45 arquivos. `node tests/metrics.mjs` passou em fuso, janela, médias, QA, amostra vazia, responsável e defeitos. Em Node, 20 chamadas de dashboard com 100 fichas distintas de um evento Criar em QA, sem jobs ou defeitos, retornaram 100 no primeiro cartão em média de 0,208 ms por cálculo. Medição sintética em memória.
4. [Etapa 29](../refatoracao/etapa-29.md) registrou 828 ms para entrada e 31 ms na demonstração com 100 agentes e 12 mesas. Etapa 06 registrou fila de Bia de 1 para 0. Sem medição HTTP atual ou inspeção visual nova. Para repetir em pilha ativa, abrir 127.0.0.1:4175 com Ana, Operação → Fábrica ao vivo, comparar lista e mapa com a fila. Não tomar ações de aprovação.

Alterados somente este relatório, índice e histórico geral. Para desfazer, reverter o commit documental em revisão separada. Nenhuma migração ou alteração de serviço. Próxima ação após confirmação remota e verificação de CI é validar os destinos da 32.
