# 23 · Editor de processos, eventos e aprovações

Prompt SHA-256 c5585c998058eac8562d8d89b0d6d41796d1994a9192bbb9deaa2942afeb9dd2

## 2026-12-17T00:08:10-03:00 · EM EXECUÇÃO

Conferir requisitos e código existente.

## 2026-12-17T21:06:44-03:00 · EM EXECUÇÃO

Retomada após desligamento. Hash do mestre e da etapa conferidos. designer.py salvo, integração e testes pendentes. VM exclusiva desligada.

## 2026-12-17T21:07:07-03:00 · EM CORREÇÃO

Colima recusou conexão ha.sock. Hostagent exclusivo com descritores revogados. Parada normal informou inativo. Tentativa de encerramento gracioso do agente local.

## 2026-12-17T21:08:41-03:00 · EM EXECUÇÃO

Após encerramento do agente antigo, sh start-vm retomou a instância existente. Volume forgeia-ciclo-src conferido. Quatro serviços saudáveis. check12 e checkcore produziram 31 linhas em .local/ciclo/reinicio23.check, revisão 0009.

## 2026-12-17T21:09:30-03:00 · EM CORREÇÃO

Inventários idênticos após build. Backlog e DNA crítico passaram. Saúde interna OK, host expirou em 4175. Investigar túnel antigo do laboratório.

### Recuperação e Designer

- Após INT e TERM no processo exclusivo com descritores revogados, a VM existente retomou pelo script start-vm. Um túnel antigo da mesma VM ainda ouvia em 4175 sem resposta. Encerrado somente o túnel obsoleto identificado e conferido, restabelecido o controle local com colima ssh -p forgeia-lab -- true e parada e partida do serviço web do ciclo. Saúde externa confirmou API, banco e worker ok. Sem recriação de volumes. cmp .local/ciclo/reinicio23.check .local/ciclo/reinicio23.after passou.
- apps/api/{admin,designer}.py, apps/web/{Admin,Board,Queue,Designer}.jsx, tests/{ciclo23.py,tela23.mjs}. Sem migração. sh lab-ciclo build, python3 -B tests/ciclo23.py, node tests/tela23.mjs, sh lab-ciclo test backlog e sh lab-ciclo test critical22 passaram. A saída Chromium identifica a página inicial Estrutura do auxiliar. A captura .local/ciclo/tela-23.png mostra Processos.
- API recusou porta de implantação por orquestrador com 403, ciclo, caminho incompleto, condição impossível e desvio de aprovação com 409. Triagem de baixo risco liberada por líder simulado sob comando do responsável. Duas etapas paralelas antes da junção. Nova simulação preservou versão da instância. Alterar conteúdo invalidou votos e hash anterior. Devolução limitada e motivo exigido. Simulação sem execução externa. Calendário útil considera fins de semana, sem feriados. Escalonamento por comando após prazo.
- Em 127.0.0.1:4175 escolha Ana → Processos, adicione triagem de baixo risco com liberação Líder, confira Ver lista e simule. Publique e ative antes de iniciar. Para reverter cancele a instância como autor com motivo. O backlog anterior é independente.

## 2026-12-17T21:10:28-03:00 · VALIDADA

Designer e regressão validados após recuperação local. Próxima etapa 24.
