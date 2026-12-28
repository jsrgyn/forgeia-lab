# 13 · Organizações, setores e equipes

Prompt SHA-256 65fe1b0faec6a649bd948ec347b0b15b407a78a8ee061561a85ddb8efae08cdb

## 2026-12-16T23:35:54-03:00 · EM EXECUÇÃO

Validar a árvore, isolamento e transferência. Reutilizar lab_orgs e fila, expandir em banco descartável e preservar a base.

## 2026-12-16T23:39:30-03:00 · EM CORREÇÃO

Estrutura, API, banco e Chromium passaram. Comparação de inventários da restauração retornou 1. Verificar o coletor e repetir em novo destino.

### Conferência

Pilha dedicada forgeia-ciclo-src, porta 4175, migração 0008. Incluídos compose.ciclo.yaml, lab-ciclo, apps/api/{admin,structure,migrations/versions/structure}.py, apps/web/Admin.jsx, tests/{checkcore,structure13,ciclo,ciclo13}.py e tests/tela-ciclo.mjs. Alterados catalog.py, main.py, backfill.py, server.js, Queue.jsx e Board.jsx.

- Esperado separar chefia e trabalho. A árvore aceita unidade, setor, área, equipe e projeto. O teste cadastrou múltiplos líderes e orquestradores com vigência e delegação entre duas equipes. Movimento circular bloqueado. Modelo inicial com cinco setores, projeto e unidade padrão, quatro demandas associadas em Aurora. Repetir carga duas vezes preservou a contagem.
- Esperado isolar organizações. Ana e Bia criaram setores homônimos. Operações sobre o ID externo retornaram 404 e a sessão alheia recebeu 403. RLS ocultou o nó e o PostgreSQL recusou a FK cruzada. Lia sem permissão de edição. Arquivo de projeto pendente sem transferência recusado com 409. Transferência testada com rollback. Arquivamento de folha livre aceito.
- Acesse http://127.0.0.1:4175, perfil Ana, Administração → Estrutura. Abra Novo item, crie um setor, busque o nome, veja impacto e auditoria. [Captura](../../../.local/ciclo/tela-13.png). Regra inicial de edição atribuída ao papel Produto sintético. Não concede autorização de implantação.
- Comandos na raiz após ativar o ambiente local em subshell com . ./env.sh. Usar sh lab-ciclo build, python3 -B tests/ciclo13.py, sh lab-ciclo test structure13, node tests/tela-ciclo.mjs 13 e sh lab-ciclo restore. Regressão com sh lab-ciclo test para rls, backlog e jobs e node tests/metrics.mjs. Rolagem reversa por sh lab-ciclo stop preservando volumes, portas 4173 e 4174 independentes. Nenhuma credencial nova ou dependência externa.
- O primeiro relatório comparou 19 linhas da origem com 27 do destino. O diff mostrou oito linhas novas coletadas só no destino por erro de montagem do script. Igualada a coleta de checkcore.py nos dois lados sem reduzir critérios. Cópia anterior preservada.

## 2026-12-16T23:40:07-03:00 · VALIDADA

Restauração restore1797475179 com 27 linhas de inventário idênticas. Regressão da estrutura passou novamente. Próxima ação 14.
