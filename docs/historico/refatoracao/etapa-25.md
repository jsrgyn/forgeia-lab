# 25 · Execução durável e recuperação

Prompt SHA-256 615f34f8907d2c45cc38b12e7a8d215f7b3371fcef5df4e2eac9941bb2cbe2d3

## 2026-12-17T21:12:55-03:00 · EM EXECUÇÃO

Conferir contratos, permissões, interface e regressão na pilha isolada.

### Decisão de arquitetura

A fila PostgreSQL já é dona das reservas, sinais do negócio, auditoria, relógio de expiração e projeção transacional. Manter um único agendador evita coordenar dois motores. A estratégia durável acrescenta um ponto de confirmação persistido por job antes de entregar. A estratégia anterior continua como padrão. Chave primária do efeito por job e unicidade de demanda, versão e especialidade impedem duplicação. Reconsulta antes de recalcular. Somente efeitos locais conhecidos estão habilitados. Não existe transporte externo de efeitos. Conciliação de efeitos externos incertos não foi executada e é pré-requisito para habilitá-los.

[Temporal](https://docs.temporal.io/develop/python) proporcionaria replay, timers e sinalização de workflows com versionamento próprio. Neste laboratório docker image ls não encontrou Temporal e importlib.util.find_spec('temporalio') retornou None no contêiner da API. Build offline, sem servidor ou SDK na pilha. [CLI 1.10.2](https://github.com/temporalio/cli/releases/tag/v1.10.2) MIT em compose.temporal.yaml isolado sem portas, somente avaliação por config --quiet. Imagem não baixada, execução e compatibilidade não verificadas. Não há workflows Temporal em operação.

### Evidência

- apps/api/{admin,designer,durable,jobs,scheduler}.py, migrations/versions/durable.py revisão 0011, apps/worker/main.py, apps/web/{Admin,Durable}.jsx, compose.temporal.yaml, tests/{crash25,recover25,restart25,wait25,checkcore}.py, tests/worker25.sh e tests/tela25.mjs.
- sh lab-ciclo build, sh tests/worker25.sh e node tests/tela25.mjs. Efeito confirmado no banco, processo descartável encerrado com 73 antes do ack. Worker retomou job 62 em segunda tentativa, uma única linha de efeito com igualdade do resultado final. D700000 durável, D700001 fila anterior. Novas tarefas não mudam o dono das anteriores. .local/ciclo/crash25.log. Regressões jobs e live24 passaram. sh lab-ciclo test wait25 verificou quórum, repetição e expiração com relógio controlado.
- Em 127.0.0.1:4175 abra Davi → Administração → Execução durável. Confira grupos por estado e escolha fila com motivo para reverter somente novas tarefas. Limite de duas reservas por setor além das vagas globais, emergência e especialidade. Captura .local/ciclo/tela-25.png.

## 2026-12-17T21:15:06-03:00 · VALIDADA

Com . ./engine.sh e python3 -B tests/restart25.py a espera persistiu durante indisponibilidade e após reinício. Repetição 409. Regressão ciclo23 e restore1797552880 passaram. Seguir para 26.
