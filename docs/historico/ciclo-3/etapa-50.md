# 50 — Ferramentas de QA e evidências

Base 5eb79536c0ad0b063fe9b29195b9ea9a1581c22b. Hash do roteiro no índice. qa50.py integra admin.py, roster.py e backlog.py. QA.jsx entra em Administração. qa50runner.py roda em contêiner descartável pelo script `qa50`. Histórico no diário administrativo com RLS. Sem migração, download ou serviço externo.

## Requisitos e situação

| Requisito | Situação |
|---|---|
| Planos, casos, requisitos, execuções, ambientes, defeitos, evidências, JUnit e desempenho | Implementado. Caso ligado a demanda e plano. Execução guarda SHA, artefato (ID da imagem), ambiente, versão dos testes (hash do runner), pipeline, ferramenta, fixture e hash do conteúdo |
| Estados passou, falhou, instável, pulado, indisponível e sem teste | Implementado. Instável vem de flakyFailure ou rerunFailure no JUnit e de rótulos JMeter com sucesso parcial. Indisponível para coleções sem executor instalado. Sem teste quando caso obrigatório não tem execução no SHA |
| Falta de evidência obrigatória bloqueia release | Portão por SHA bloqueia por caso sem evidência, falha, instabilidade ou defeito aberto. Sem caso obrigatório também bloqueia |
| QA humano obrigatório | Com evidência completa o estado é Aguardando QA humano. Só a Qualidade aprova e nunca quem marcou a correção |
| Proteção de testes independentes do programador | Casos, importações e retestes somente pela Qualidade. Autoria e Engenharia apenas marcam correção com SHA. Execuções são somente acréscimo |
| Runners isolados e pipelines autorizados | `qa50` executa `docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges:true --pids-limit 64 --memory 256m --cpus 0.5`, usuário 10001, timeout 20 s. Pipelines aceitos: qa50-api, qa50-perf e tela50 |
| Carga somente em alvo local dedicado | Fixture HTTP no loopback do próprio contêiner. Até 5 s, 4 conexões e 2000 requisições |
| Ferramentas por agente e projeto | Produto (Gestor) autoriza ferramentas por agente ativo do projeto. `tool_allowed` recusa outro projeto |

## Integrações

| Ferramenta | Edição e API | Nível |
|---|---|---|
| Jira | Cloud REST v3 (descrição em ADF) e Data Center REST v2 (texto) | Contrato local, não verificada |
| Xray | Cloud REST v2 `/api/v2/import/execution/junit` e Server/DC `/rest/raven/1.0/import/execution/junit` | Contrato local, não verificada |
| Zephyr | Scale Cloud `/v2/automations/executions/junit` | Contrato local, não verificada |
| Zephyr Squad | API própria não verificada | Não suportado |
| TestRail | API v2 `add_results_for_cases` com status_id | Contrato local, não verificada |
| Qase | API v1 `/v1/result/{code}/{id}/bulk` | Contrato local, não verificada |
| Cypress | JUnit (mocha-junit-reporter) | Intercâmbio por arquivo, não instalado |
| Postman e Insomnia | Coleção v2.1 e exportação v4 importadas como casos indisponíveis. JUnit do Newman pelo importador JUnit | Intercâmbio por arquivo, não instalado |
| JMeter | JTL CSV | Intercâmbio por arquivo, não instalado |
| k6 | `--summary-export` JSON | Intercâmbio por arquivo, não instalado |
| Jenkins | testReport JSON. buildWithParameters somente descrito | Contrato local, não verificada |
| Playwright | JUnit gerado por tests/tela50.mjs | Execução real local |
| Runner isolado | JUnit e resumo de desempenho | Execução real local |

Fontes oficiais na tela em Ferramentas, edições e limites. Nenhuma requisição é enviada.

## Uso

1. Preparar conforme 43. `sh lab32 build`, `FORGEIA_ENV=simulation sh lab32 up` e `FORGEIA_ENV=simulation sh lab32 portal`.
2. No terminal, com `. ./engine.sh`, executar `sh qa50 api v1`, `sh qa50 api v2` e `sh qa50 perf v2 3 4`. Cada comando imprime o caminho do JSON em .local/share/33/qa. A fixture v1 contém defeito semeado (aceita nome vazio). A v2 está corrigida.
3. Em 127.0.0.1 porta 4232 selecionar Carla → Administração → QA e evidências. Salvar caso com nome, requisito (ex. D01), plano, tipo e Evidência obrigatória. Importar resultado com formato Runner isolado (JSON). Uma falha abre defeito local.
4. Como Lia informar SHA da correção e Marcar corrigido. Como Carla importar a execução corrigida e Registrar reteste. O histórico mantém a reprovação anterior.
5. Em Liberação por SHA conferir pendências. Com evidência completa, Carla usa Aprovar como QA humano. Importações de ferramentas externas devem marcar Resultado sintético até haver execução real.
6. Como Ana, em Ferramentas por agente, autorizar ferramentas a um agente do projeto.
7. Para desfazer, desativar o caso salvando-o novamente pela Qualidade ou ignorar o SHA. Execuções não são removidas. Para voltar o software restaurar código e imagens da 49.

## Testes

- `sh tests/qa50.sh` (simulação) e `FORGEIA_ENV=staging sh tests/qa50.sh`: runner real executou API v1 (1 de 3 falhou: esperado 422, obtido 201), API v2 (3 passaram) e desempenho com 2000 requisições, 4 conexões, p95 entre 4 e 5 ms, sem erros. O teste reprovou, abriu defeito, marcou correção pela autoria, retestou com a v2 e preservou a falha. Portão bloqueou por sem teste, aguardou QA humano e liberou após Carla. Recusou programador editando caso, importando, retestando ou aprovando, pipeline não autorizado e Zephyr Squad. Importou Cypress, k6, JMeter, Jenkins, Postman e Insomnia sintéticos sem abrir defeitos. Transação revertida.
- `node tests/tela50.mjs`: teste funcional real em 390 px com Lia e Carla. Gera .local/share/33/qa/tela50.xml, importado como execução Playwright (1 passou).
- A primeira contagem do ensaio de carga ultrapassou o limite (2003). Corrigida reservando a vaga antes da requisição.
- Regressão: design49.py, rls.py, connectors39.py, databases48.py, tela49.mjs, tela34.mjs, tela32.mjs, metrics.mjs e profiles32.py.

## Restrições

k6, JMeter, Cypress, Newman, Insomnia CLI e Jenkins não estão instalados e não foram baixados. Seus resultados são sintéticos. A correção é modelada por versão da fixture dentro da mesma revisão, então o SHA da correção coincide com o da falha neste ensaio. O ensaio de desempenho mede a fixture no loopback do runner e não representa a capacidade do ForgeIA.
