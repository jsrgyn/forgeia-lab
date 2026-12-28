# 51 — Suporte, logs e investigação de incidentes

Base a809e2eb9626d19226a02415155b0d2c05495558. Hash do roteiro no índice. support51.py integra admin.py, inbox42.py (webhooks da 42), backlog.py, adapters46.py (GLPI e commits), telemetry.py (spans OpenTelemetry) e assistant43.py (recurso MCP). Support.jsx entra em Administração. Sem migração ou serviço externo.

## Requisitos e situação

| Requisito | Situação |
|---|---|
| Busca por período, ambiente, setor, erro, demanda, trace ID, versão e agente | Implementado, mais nível e texto. Janela máxima 24 h, até 200 registros. Outro ambiente responde 403 |
| Correlação de logs, métricas e rastros | Registros, contagens por nível e erro, spans OpenTelemetry com o mesmo trace ID, recepção do webhook, demanda e tarefas da fila |
| Agrupamento, alertas e linha do tempo | Grupo por código, componente e nível. Alerta com 3 ou mais erros do mesmo grupo. Linha do tempo de logs e eventos da demanda |
| Vínculo com GLPI, Wiki e commits | Registros da 46 com o mesmo código aparecem em Chamados e fila técnica. Wiki somente pelo contrato da 46 |
| Skills Triagem, Diagnóstico, Hipótese, Impacto e Proposta de correção | Locais e determinísticas. Citam IDs de registros, declaram incertezas, listam instruções ignoradas e nunca executam |
| Somente leitura, escopo mínimo | Operações vê todos os setores. Demais perfis veem o próprio setor e Suporte |
| Mascaramento antes de indexar e antes da IA | Senhas, tokens, Bearer, chaves sk/ghp/xox, e-mails, documentos e credenciais em URL são substituídos antes de entrar no índice. Skills e MCP usam só o índice mascarado |
| Expurgo e retenção | Índice limitado a 2000 registros com retenção de 24 h. Operações pode expurgar por idade |
| Auditoria de consultas | Cada consulta registra hash dos filtros, janela, contagem e canal no diário, sem conteúdo |
| Log não é instrução | Texto com verbos de comando é marcado e citado como dado. Nenhuma skill seleciona ação a partir do log |
| Correção exige autorização específica | Só Operações (Aprovar entrega) registra autorização da proposta. A execução continua manual e fora do agente. Não há operação de execução |

## Integrações

| Ferramenta | Nível | Fonte |
|---|---|---|
| OpenTelemetry | Implementado com contrato local. Importa OTLP/JSON de logs. Spans pelo opentelemetry-api já instalado. SDK e coletor não instalados | https://opentelemetry.io/docs/specs/otlp/ |
| Grafana Loki | Contrato local. Push e query_range com LogQL montados, nada enviado | https://grafana.com/docs/loki/latest/reference/loki-http-api/ |
| Grafana | Não suportado nesta etapa. Depende de instalação | https://grafana.com/docs/grafana/latest/datasources/loki/ |
| OpenSearch e Elasticsearch | Contrato local. Consulta bool/filter equivalente exibida | https://docs.opensearch.org/latest/api-reference/ |

O índice local é um buffer em memória do processo da API. Reiniciar a API limpa o buffer. Persistência e retenção de longo prazo dependem de Loki ou OpenSearch instalados e aprovados.

## Uso

1. Preparar conforme 43. `sh lab32 build`, `FORGEIA_ENV=simulation sh lab32 up` e `FORGEIA_ENV=simulation sh lab32 portal`.
2. Em 127.0.0.1 porta 4232 selecionar Lia → Administração → Suporte e logs. Injetar falha sintética gera trace ID, cinco registros (um com segredo fictício e outro com instrução hostil) e span local. A busca abre com o trace.
3. Para correlacionar com chamado, enviar webhook da 42 com o cabeçalho webhook-id igual ao trace ID (ver tests/support51.py). O chamado e o estado na fila técnica aparecem em Chamados e fila técnica.
4. Escolher uma skill. Conferir Evidências, Incertezas e Execução pelo agente · não. Como Davi buscar o mesmo trace, abrir Proposta de correção e Autorizar execução humana com motivo.
5. No MCP, token com escopo logs lê forgeia://suporte/{trace} no escopo do titular, com dados mascarados e auditados.
6. Para desfazer, Operações expurga o buffer. Autorizações permanecem no diário. Para voltar o software restaurar código e imagens da 50.

## Testes

- `docker exec -i forgeia33-simulation-api-1 python - < tests/support51.py`: HTTP real pelo proxy, webhook assinado e cliente MCP oficial. Falha sintética → webhook → chamado D900009 → Técnico · Análise com 4 registros no escopo de Lia, alerta de 3 erros, span e grupo. Davi viu 5. Carla recebeu 403 no setor Técnico. Janela acima de 24 h e outro ambiente recusados. Cinco skills citaram evidências, declararam incertezas, ignoraram a instrução hostil e não executaram. Lia recebeu 403 ao autorizar e 404 ao tentar executar. Notificação do incidente, diário e MCP (6 registros) sem nenhum dos segredos fictícios. OTLP mascarou credencial em URL. Expurgo apenas por Operações.
- Tentativas: a primeira consulta em sequência ao webhook recebeu 409 porque o processamento assíncrono avançou a versão do diário. Consultas somente leitura deixaram de exigir a versão. O recurso MCP chamava a checagem de membro do catálogo e falhou para Davi. Removida, o escopo continua pelo contexto RLS do titular.
- `node tests/tela51.mjs` em 390 px: injeção, máscara, instrução ignorada, proposta sem execução, autorização por Davi e zero registros para Carla. HTML sem segredos.
- Regressão: inbox42.py, notify45.py, mcp43.py, design49.py, qa50.sh, rls.py, connectors39.py, tela50.mjs, tela42.mjs, tela34.mjs, tela32.mjs, metrics.mjs e profiles32.py.

## Restrições

Skills são heurísticas locais sem modelo de linguagem. Loki, Grafana, OpenSearch, Elasticsearch e coletor OpenTelemetry não instalados nem verificados. O teste deixa no diário a origem revogada, a preferência sem consentimento e a demanda de suporte criada.
