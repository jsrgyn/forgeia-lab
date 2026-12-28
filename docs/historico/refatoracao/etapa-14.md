# 14 · Usuários, acesso e responsabilidade

Prompt SHA-256 837a63a41f10b533bee68408ce6f528500231eb3a0ed1b61cfa86dc0f90b7dfd

## 2026-12-16T23:40:07-03:00 · EM EXECUÇÃO

Conferir contratos, permissões, interface e regressão na pilha isolada.

## 2026-12-16T23:44:26-03:00 · EM CORREÇÃO

HTTP 403 esperado no segundo uso do convite. Cliente tentou ler cookie ausente. Chromium, worker com permissão retirada e jobs passaram.

### Implementação e conferência

- Arquivos em apps/api incluem access.py, migrations/versions/access.py (0009 expansiva com RLS), backfill.py, catalog.py, admin.py, backlog.py, jobs.py e scheduler.py. Portal em apps/web/Admin.jsx e Catalog.jsx. Compose em compose.yaml e compose.ciclo.yaml. Testes em tests/ciclo.py, ciclo14.py, access14.py, tela14.mjs e checkcore.py.
- Mantidas as sessões locais opacas com CSRF, origem fixa, cookie HttpOnly e expiração de uma hora. Somente FORGEIA_SIMULATION=local habilita seleção fictícia na pilha de laboratório. A carga idempotente vincula Ana e Bia como administradoras nos respectivos projetos. Com simulação desligada no ciclo, o comando interativo python access.py Aurora no contêiner API gera o primeiro convite uma vez. Convites de dez minutos usam 32 bytes aleatórios e persistem apenas como hash. Não registrar a saída. Inicialização exercitada em transação revertida. Sem Keycloak, sem usuários externos, sem identidade empresarial verificada. As contas disponíveis são as vagas humanas sintéticas predefinidas, com unidade padrão, setor do cargo e projeto fixado. Classificação restrita para acesso, exportação e autorização de entrega.
- Abra http://127.0.0.1:4175, escolha Ana, Administração → Pessoas e acesso. Expanda Ana para conferir a ausência de aprovação de entrega. Confira herança e matriz. A opção Revogar sessões invalida a sessão anterior do destinatário na próxima requisição. O perfil de simulação permite um novo login enquanto a conta estiver ativa. A auditoria guarda mudanças sem convites em claro.
- Na raiz execute sh lab-ciclo build, python3 -B tests/ciclo14.py, sh lab-ciclo test access14 e node tests/tela14.mjs. Acesso indevido, projeto alheio por ID e exportação recusados com 403, sessão revogada com 401, replay de convite com 403. Reserva real com saída sintética descartada por negação herdada antes da gravação. Testes de backlog e rls passaram. Rollback operacional por sh lab-ciclo stop, preservando os volumes e pilhas anteriores. Não remover tabelas.

## 2026-12-16T23:45:33-03:00 · VALIDADA

Último administrador protegido com 409. Chromium, ciclo13, jobs e sh lab-ciclo restore passaram com 31 linhas idênticas em restore1797475504. Captura .local/ciclo/tela-14.png. Seguir para 15.
