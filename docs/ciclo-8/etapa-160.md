# 160 · Equipes e processos

- Estado: VALIDADA em 30/12/2026 (UTC−3).
- Base: commit `979d3a9`, da [etapa 159](etapa-159.md), branch `forgeia/ciclo-8-143-171`.
- Migração: nenhuma. O novo cabe nas tabelas da etapa 159.
- **Não testado com o serviço real.** A prova usou o servidor de contrato e o Simulador.
- **Não testado com pessoas.** O caminho do leigo foi feito por um robô, que não mede compreensão.

## O que mudou

| Área | Mudança | Onde |
|---|---|---|
| Equipe | Rascunho, em avaliação, ativa, pausada e encerrada; setor e pessoa responsável; ajuste pela tela | [equipes.py](../../apps/api/equipes.py) |
| Partida | Porta única para tela, demanda, lote e API; estimativa, teste e repetição a partir de uma tarefa | [partidas.py](../../apps/api/partidas.py) |
| Gerente e colega | Cada decisão é conferida pela plataforma e gravada; delegação sem laço e com profundidade | [gerente.py](../../apps/api/gerente.py) |
| Montagem | Quatro modelos prontos, sugestão a partir de texto e ajuda para decidir | [modelos_equipe.py](../../apps/api/modelos_equipe.py) |
| API | Escopo `teams-run`, para começar e consultar | [service40.py](../../apps/api/service40.py) |
| Tela | Custo, prazo e quem decide antes de começar | [Evo.jsx](../../apps/web/Evo.jsx) |

## Pronto quando

| Critério | Resultado |
|---|---|
| Três agentes e quatro tarefas do YAML à entrega, em sequência | OK em `equipes160_sim`. Cada tarefa recebeu a entrega da anterior |
| A mesma equipe com gerente, cada decisão gravada | OK na simulação (cinco decisões) e com modelo de contrato (seis decisões, uma correção) |
| Gerente que insiste em agente de fora, laço e gasto acima do teto | OK em `equipes160`. Parou na terceira recusa, o pedido em laço foi negado e o teto próprio parou a equipe |
| Mudar a equipe não altera a execução em curso | OK. A partida seguiu na versão 1 depois da versão 2 |
| Pausar, retomar, cancelar e repetir sem refazer | OK. A repetição aproveitou duas entregas, sem trabalho novo |
| Pessoa sem conhecimento técnico em menos de 15 minutos | **Não testado com pessoas.** O robô levou menos de um minuto em `tela160` |
| Telas e testes de orquestração | OK em `orch58`, `kits57`, `gov116` e nas telas 129 e 157 a 160 |

## Decisões

- **Teste obrigatório.** Uma versão só entra em uso depois de um teste concluído. O teste usa teto baixo e não envia nada para fora. Rascunho de arquivo na área da tarefa continua valendo.
- **Versão em uso separada do rascunho.** Editar uma equipe ativa não muda o que ela faz até a nova versão ser ativada.
- **Gerente é um trabalho comum da fila.** Não há segundo motor. Ele é chamado quando nada anda ou quando algo terminou e há tarefa livre.
- **Três recusas seguidas** param a equipe.
- **Conteúdo da API é externo**, com as mesmas proteções de um chamado.
- **Fluxo como origem** usa a mesma porta e entra na etapa 163.
- **Modelo pronto** reaproveita agente em uso da mesma profissão. O que falta nasce em rascunho.

## Defeitos achados e corrigidos

- O gerente era chamado de novo com o quadro antigo e gastava uma decisão à toa. Achado por `equipes160_sim`.
- A proteção de saída segurava a decisão do gerente por ter campo vazio, que ali é normal. Achado por `equipes160`.
- Agente de modelo pronto nascia sem setor nem chefia e não podia entrar em uso.
- `agentes157` falhou uma vez, com cinco provas e uma tela ao mesmo tempo, por conflito de versão do cadastro na própria prova. Passou nas duas repetições sozinha.

## Comandos

```sh
. ./engine.sh
sh tests/suite.sh equipes160_sim tarefas159_sim equipes157_sim ferramentas158_sim host:service40 orch58 kits57 gov116 fin112 rls jobs
sh tests/suite.sh tela160.mjs tela159.mjs tela157.mjs tela158.mjs tela129.mjs
python3 -B tests/equipes160.py INSTANCIA
python3 -B tests/tarefas159.py INSTANCIA
python3 -B tests/docs118.py
```
