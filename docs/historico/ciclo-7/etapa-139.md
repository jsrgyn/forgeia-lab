# 139 · Monitor de agentes

- Estado: validada localmente em 2026-12-27 (America/Sao_Paulo).
- Base: commit da etapa 138, branch `forgeia/ciclo-7-119-142`.

## O que mudou

| Item | Onde |
|---|---|
| Registro único de fatos por agente, com ordem própria, fase, tentativa, versão do cadastro e texto sem segredo | migração [monitor139.py](../../../apps/api/migrations/versions/monitor139.py), [fatos.py](../../../apps/api/fatos.py) |
| A fila grava os fatos no banco, na mesma transação. Executor, orquestrador, delegações, ajustes de arquivo e conversas dizem os seus | [worker](../../../apps/worker/main.py), [orch58.py](../../../apps/api/orch58.py), [delegation.py](../../../apps/api/delegation.py), [arquivos.py](../../../apps/api/arquivos.py), [chat110.py](../../../apps/api/chat110.py) |
| Lista, resumo, atividades, passo a passo, erros, qualidade, registros, comparação, exportação e alertas | [monitor.py](../../../apps/api/monitor.py), [Monitor.jsx](../../../apps/web/Monitor.jsx) |
| Limites dos alertas | [Limites.jsx](../../../apps/web/Limites.jsx), em Cadastros da fábrica → Agentes |
| Aviso a quem responde pelo agente | [Atividades.jsx](../../../apps/web/Atividades.jsx) |

A escolha do registro está na decisão 19 dos [ADRs](../../tecnica/adrs.md).

## Decisões

- Repetição só conta dentro da mesma demanda. O mesmo resultado para demandas diferentes é trabalho normal.
- O resultado é comparado sem as medidas de tempo. Com elas, duas entregas iguais nunca pareceriam iguais. O teste apontou isso.
- O monitor continua só de leitura. A mudança dos limites ficou no cadastro de agentes.
- Uma nova tentativa não conta como outra atividade.
- O histórico anterior foi convertido, mas não tem as fases de dentro da execução, que não eram guardadas.
- A tela antiga, com a lista de execuções, saiu. A consulta dela no servidor permanece.

## Como repetir

```sh
. ./engine.sh
sh instancia criar staging ensaio
python3 -B tests/monitor139.py ensaio
node tests/tela139.mjs ensaio
sh instancia remover ensaio
```

## Resultado

| Critério | Resultado |
|---|---|
| Sucesso, devolução, erro, laço e dúvida: cada fato na tela | Aprovado (`monitor139`, `tela139`) |
| Números iguais à contagem direta na origem | Aprovado. A contagem do teste é escrita à parte |
| Laço plantado dispara; três demandas iguais não | Aprovado |
| Executor perde a posse no meio do trabalho | Nova tentativa, com o volume igual. A perda foi provocada com uma posse que venceu sem renovação |
| Dois agentes de mesmo nome | Históricos separados |
| Segredo em mensagem de erro | Ausente do banco, da tela, da busca e do CSV |
| Cada responsável vê os seus | Aprovado. Agente de outro setor responde 404 |
| 10.000 execuções, 70.000 fatos | Lista em 0,4 s, resumo em 0,6 s, na pior das três leituras |
| Planos e delegações | Entrega, devolução, falha, interrupção, laço, cancelamento e delegação circular viram fatos |
| Histórico da simulação | 121 execuções convertidas, 115 concluídas, iguais às da fila |
| Cópia e restauração | 47 tabelas, 48 comparações iguais; arquivo truncado e chave ausente recusados |
| Larguras, contraste, nomes e alvos | Aprovados nas cinco larguras |
| Regressão na simulação | orch58, rag82, chat110, backlog, service40, painel131, kits57, gov116, bi113, design49, databases48, cancela137, limites131, gravar131, tela49, tela57, tela58, tela110, tela111, tela128, telas129 |
| Regressão em instância vazia | arquivos138, tela138, tela137, atividades137, matriz125, tela125, vazio121, usuarios126, status127, agentes133, listas128, menu127, tela133 |

`backlog` parou por espera quando rodou junto com uma instância em criação. Sozinha, passou. `roster17` segue falhando pelo motivo registrado na [etapa 119](etapa-119.md).

## Limites

- As execuções da fila usam o motor local, que não registra preço. O custo aparece como “Sem dado”.
- “Pesquisando” só ocorre quando há base ligada ao agente.
- O motivo de uma devolução em plano fica na atividade de origem.
- As tentativas por atividade são 3, fixas no executor.

## Reversão

`git revert` do commit desta etapa. A tabela e os gatilhos permanecem no banco e não dependem do código revertido.
