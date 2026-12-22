# 52 — Analistas de dados e plataformas de BI

Base 352e96382ba64326c767e8b82fb53dc7493153fb. Hash do roteiro no índice. bi52.py usa os aliases e a conexão restrita de databases48.py. bi52job.py faz o cálculo independente e o relatório. data52.py acrescenta a tabela sintética work_items ao PostgreSQL descartável da 48, chamada por profiles32.py. BI.jsx entra em Administração. agents.py ganhou as funções Analista de dados e Revisor de dados. Sem migração do núcleo.

## Requisitos e situação

| Requisito | Situação |
|---|---|
| Perfis de analista e revisor de dados | Funções no cadastro de agentes. Analista gera relatório. Revisor (Qualidade) aprova ou devolve, nunca o próprio |
| Aliases da 48 | O cálculo resolve o alias PostgreSQL do setor do perfil e usa o leitor restrito, TLS verify-full, tempo de instrução 1 s |
| Catálogo de métricas | Taxa de retrabalho e Tempo de aprovação com numerador, denominador, filtro, período, regra de denominador zero, proveniência e atualização |
| Restrições de linha e coluna | Linha por papel (Produto: Técnico e QA, QA: QA, Autoria e Engenharia: Técnico, Operações: todos). Coluna responsible sem GRANT no banco e nunca selecionada |
| Exploração, qualidade, visualização, comparação e relatório | Contagem de linhas, duplicadas por demanda, nulos, gráfico SVG, SQL × Python e Markdown com hash do conjunto e do código |
| Python e R isolados | Python em contêiner descartável sem rede (`tests/bi52.sh`). R indisponível, nenhuma imagem instalada ou baixada |
| Permissões ler, atualizar e publicar | Ler exige Usar conexão. Atualizar exige Executar e consentimento. Publicar exige Autorizar ferramenta, consentimento e revisão aprovada |
| Consentimento para custo ou alteração | Registrado por Produto para plataforma, operação e relatório |
| Sem linhas privadas para modelos externos | A operação de modelo aceita somente agregados numéricos. Modelo externo desativado, nada enviado |

## Plataformas

| Plataforma | Edição e licença | Ler | Atualizar | Publicar | Alternativa |
|---|---|---|---|---|---|
| Power BI | Pro, PPU ou capacidade Fabric/Premium. Entra ID | executeQueries | refreshes | imports | CSV ou Markdown no Desktop |
| Tableau | Cloud ou Server. PAT ou Connected App | views/{id}/data | datasources/{id}/refresh | datasources | CSV no Desktop. Public expõe dados |
| Looker | Google Cloud core ou original. client_id e secret | queries/run | PDT pela API 4.0, endpoint a confirmar | LookML em Git | CSV e LookML revisado |
| Qlik | Cloud ou client-managed | Engine API | /api/v1/reloads ou /qrs/app/{id}/reload | Endpoint a confirmar na edição | CSV ou QVD |

Todas são contratos locais, integração externa não verificada. Fontes oficiais exibidas na tela.

## Dados sintéticos e referência

Nove linhas em work_items, novembro de 2026. Técnico: D1 sem devolução (8 h), D2 com 2 (24 h, duplicada), D3 com 1 (12 h), D4 com devoluções nulas (4 h), D5 em andamento, D6 fora do período. QA: Q1 com 1 (24 h), Q2 sem (6 h). Referência manual: Técnico 2/3 = 0,6667 e 12 h, QA 1/2 = 0,5 e 15 h. Dezembro sem dados resulta em indefinido.

## Uso

1. Preparar conforme 43. `sh lab32 build`, `FORGEIA_ENV=simulation sh lab32 up` e `FORGEIA_ENV=simulation sh lab32 portal`. O up recria o PostgreSQL descartável da 48 com work_items.
2. Como Ana em Administração → Bancos de dados registrar alias PostgreSQL.
3. Em Administração → Analistas e BI informar o alias, início, fim exclusivo e setores. Calcular. A tabela compara SQL e Python e mostra qualidade e gráfico.
4. Gerar relatório reprodutível e baixar o Markdown. Como Carla aprovar ou devolver. Como Ana consentir a publicação e Montar publicação Power BI. Nada é enviado.
5. No terminal, `sh tests/bi52.sh` exporta o conjunto permitido e reproduz o relatório em Python isolado em .local/tmp/bi52-isolado.md.
6. Para desfazer, revogar o alias na 48. Relatórios, revisões e consentimentos permanecem no diário. Para voltar o software restaurar código e imagens da 51. O PostgreSQL descartável volta ao seed da 48 ao remover a montagem de data52.

## Testes

- `sh tests/bi52.sh` em simulação e `FORGEIA_ENV=staging sh tests/bi52.sh`: SQL conferiu com a referência e com o cálculo independente, 1 duplicada, 1 nulo, 1 sem aprovação. Dezembro indefinido. Recusados setor fora da restrição de linha (403), alias de outro setor para Carla e Lia (409), Boreal (409), período acima de 92 dias, SELECT de responsible (InsufficientPrivilege no banco), envio de linhas ou listas ao modelo, revisão pelo autor, publicação sem consentimento ou sem revisão, atualização sem consentimento e consentimento fora de Produto. Python isolado sem rede reproduziu os valores.
- Primeira execução: o diário de consulta usava um tipo não indexado e a listagem falhou. Filtrados os tipos conhecidos.
- `node tests/tela52.mjs` em 390 px: alias, cálculo, qualidade, gráfico, agregados, download do relatório, consentimento, revisão por Carla, contrato Power BI e revogação. Corrigidos no teste a busca de nomes fora do bloco de resultado e a espera pelo perfil ativo. A matriz ganhou largura mínima com rolagem horizontal acessível.
- Regressão: databases48.py, support51.py, design49.py, qa50.sh, rls.py, connectors39.py, tela48.mjs, tela51.mjs, tela34.mjs, tela32.mjs, metrics.mjs e profiles32.py.

## Restrições

Nenhuma conta de BI usada. Endpoints marcados “a confirmar” não foram conferidos na edição. O conjunto de dados é sintético e pequeno. A UI deixa relatórios aprovados e consentimentos no diário da simulação.
