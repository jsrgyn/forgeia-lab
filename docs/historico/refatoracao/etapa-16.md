# 16 · Editor e ciclo de vida de skills

Prompt SHA-256 790587269454dafdeb8b5e6137796d942cc9122777e903bc866f02464f6f9a56

## 2026-12-16T23:48:49-03:00 · EM EXECUÇÃO

Conferir contratos, permissões, interface e regressão na pilha isolada.

### Ciclo local

- apps/api/{skills,admin}.py usam snapshots imutáveis por organização em admin_log. apps/web/{Skills,Library,Admin}.jsx e tests/{ciclo16.py,tela16.mjs}. Sem dependência ou migração nova.
- Comandos sh lab-ciclo build, python3 -B tests/ciclo16.py e node tests/tela16.mjs. A importação rejeitou campo de script e pedido para ignorar aprovação com 422. Ciclo por edição retornou 409. Autor não aprovou. Engenharia revisou e a administração ativou. Setor e agente produziram duas instruções ordenadas. Restauração exigiu nova aprovação e ativação depois da inativação anterior. A atividade retomada preservou a resposta inicial inteira e recusou retomada após bloqueio.
- Em 127.0.0.1:4175 escolha Ana → Administração → Biblioteca → Skills. Abra Nova skill, veja exemplos, experimente com D01 e compare antes de publicar. Composição final explica a ordem. Iniciar atividade fixa uma composição sintética independente da fila de demandas. A experiência substitui variáveis permitidas e exibe o teste declarado, sem executar scripts, chamar modelo ou autorizar ferramentas. A filtragem lexical não compreende todas as paráfrases. A proteção é estrutural, sem execução do texto. Captura .local/ciclo/tela-16.png. Para reverter inative ou bloqueie, restaure como rascunho e submeta a nova revisão.

## 2026-12-16T23:50:54-03:00 · VALIDADA

Dependências transitivas rechecadas. Agente substituiu instrução de setor para mesma finalidade com origem explícita. Chromium e regressão ciclo15, tela15, vault15 passaram. Seguir para 17.
