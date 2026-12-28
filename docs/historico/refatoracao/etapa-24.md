# 24 · Observabilidade e eventos da operação

Prompt SHA-256 e8809d7cb1caa1b4dab40e4a9c50ee7fdfd63048f794efd153a5f1c1f721ece2

## 2026-12-17T21:10:28-03:00 · EM EXECUÇÃO

Conferir contratos, permissões, interface e regressão na pilha isolada.

### Operação local

- apps/api/migrations/versions/live.py (0010), live.py, telemetry.py, main.py, backlog.py, designer.py, routing.py, memories.py, library.py, apps/worker/main.py, apps/web/{Board,Queue,Live}.jsx e server.js. tests/checkcore.py, ciclo24.py, live24.py e tela24.mjs. compose.metrics.yaml opcional. Diário técnico separado da auditoria, sem conteúdo de formulários. Campos sem aplicação ficam nulos. Sequência transacional por projeto, cursor SSE em POST autenticado com CSRF, ciclos curtos e verificação por lote. Histórico consultável por 30 dias sem apagar registros. Traces locais com contexto OpenTelemetry API e buffer de 200 registros, sem SDK exportador. Métricas limitadas por operação, tokens e custo indisponíveis. Percentis de espera usam deltas entre eventos de execução. Falhas agrupadas por setor e demanda.
- sh lab-ciclo build, python3 -B tests/ciclo24.py, node tests/tela24.mjs e sh lab-ciclo test live24. Chromium desconectou e reconectou recuperando exatamente um novo evento. Sem duplicata ou marcador na exportação. Filtro Administração e leitura cruzada 403 confirmados. Dupla publicação idempotente. Comparação SQL bidirecional sem divergência em 13 eventos de Aurora e zero de Boreal após regressão. Marcador sintético ausente em 113 linhas de logs Compose de api, worker e web e traces do teste. Regressão jobs, backlog e ciclo23 passou.
- Em 127.0.0.1:4175 escolha Ana → Operação → Ao vivo e use Desconectar, altere uma estrutura em outra sessão e reconecte. Captura .local/ciclo/tela-24.png. Rollback funcional por sh lab-ciclo stop sem remover volume. Perfis internos opcionais verificados só com docker compose config --quiet usando compose.yaml, compose.ciclo.yaml e compose.metrics.yaml com --profile metricas. [Prometheus 3.17.0](https://github.com/prometheus/prometheus/releases/tag/v3.17.0) Apache 2.0 e [Grafana 13.4.0](https://github.com/grafana/grafana/releases/tag/v13.4.0) AGPL v3. Sem download ou exposição de portas.

## 2026-12-17T21:12:55-03:00 · VALIDADA

Restauração restore1797552744 com 37 linhas de inventário idênticas. Seguir para 25.
