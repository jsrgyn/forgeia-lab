# 163 · Fluxos

- Estado: VALIDADA em 30/12/2026 (UTC−3).
- Base: commit `6f564af`, da [etapa 162](etapa-162.md), branch `forgeia/ciclo-8-143-171`.
- Migração: 0034, aditiva, com quatro tabelas (`flow_runs`, `flow_steps`, `flow_points`, `flow_events`).
- **Não testado com o serviço real.** A prova usou o servidor de contrato e o Simulador.
- **Não testado com pessoas.** O desenho pela tela foi feito por um robô.

## O que mudou

| Área | Mudança | Onde |
|---|---|---|
| Regras do fluxo | Formato, condições em linguagem fechada, conferência e teste com respostas fixas | [fluxo.py](../../apps/api/fluxo.py) |
| Corridas | Um ponto por etapa, retomada, repetição, aprovação, espera, compensação e história | [corridas.py](../../apps/api/corridas.py) |
| Cadastro | Rascunho, publicação com casos, começo por pessoa, demanda, agenda, evento e API | [fluxos.py](../../apps/api/fluxos.py) |
| Ponto gravado | O mesmo registro imutável de `durable`, usado pelo fluxo | [durable.py](../../apps/api/durable.py) |
| Tela | Desenho, lista, dados, casos e arquivo do mesmo registro; ajuda para escolher; história | [Fluxos.jsx](../../apps/web/Fluxos.jsx) |
| API | Escopo `flows-run`: começar, consultar e avisar evento | [service40.py](../../apps/api/service40.py) |

## Pronto quando

| Critério | Resultado |
|---|---|
| Roteador, divisão, junção, equipe, ferramenta e aprovação nos três ambientes | OK em `fluxos163_sim` e em `fluxos163`, em homologação e produção descartáveis |
| Parar todos os serviços em cada ponto e religar | OK. Cinco paradas em cada ambiente, uma por transação que grava ponto e uma com a decisão pendente. Uma partida, cada ferramenta usada uma vez, um arquivo |
| Espera de cinco dias, mesmo após atualizar | OK. O relógio foi controlado e os contêineres de API, executor e portal foram trocados no meio |
| Versão nova não muda corrida em curso | OK. A corrida seguiu na versão 1 depois da versão 2 |
| Mesmo caminho em 20 repetições | OK, e a corrida de verdade fez o caminho do teste |
| Auditor responde pelo registro | OK. A história traz o que entrou, o que decidiu o caminho, quem aprovou, versões, modelo e custo |
| Processos existentes abrem no motor | OK. Um processo do Designer virou fluxo e terminou, com as mesmas pessoas e prazos |

## Decisões

- **Um motor só.** Tarefa de agente e equipe dentro do fluxo são partidas da etapa 160. A ferramenta passa pelas camadas da etapa 158.
- **Trabalhos já abertos no Designer** terminam onde estão. O processo aberto como fluxo é uma cópia. Isso difere do texto da etapa, que pedia uma só tela para os dois.
- **O diagrama se arruma sozinho.** Posição não faz parte do fluxo, e por isso o arquivo e o desenho nunca divergem.
- **Queda no meio de uma chamada** nunca repete sozinha. Uma pessoa confere e responde.
- **Prazo vencido** nunca vira aprovação.
- **Só quem pediu pode decidir:** o começo é recusado, com o motivo, em vez de a corrida ficar parada.
- `docs/tecnica/transicoes.md` não mudou.

## Defeitos achados e corrigidos

- Repetir a partir de um ponto pulava um efeito que já tinha sido desfeito pela compensação.
- A cópia perdia o que o aprovador viu e pedia a aprovação de novo sem motivo.
- A compensação vinha marcada como feita na corrida repetida.
- O teste do fluxo não simulava a compensação depois de uma parada.
- A tela de decisão não mostrava, de início, os dados que a pessoa aprova.
- A história não dizia qual modelo respondeu.

- `ferramentas158_sim` escolhia agentes por um código sorteado e às vezes pegava um já ativo. Passou a usar os que acabou de criar. Só o teste mudou.

## Regressão

- Passaram: `jobs`, `design69`, `rls`, `equipes160_sim`, `equipes157_sim`, `ferramentas158_sim`, `service40`, `orch58`, `gov116`, `tela160`, `docs118`.
- `design49` falhou uma vez por impasse de travas no banco, ao lado de outras suítes que gravam direto nas tabelas. `tarefas159_sim` falhou uma vez porque outra suíte ocupava as vagas. As duas passaram sozinhas.
- Cópia e restauração da simulação conferidas com 62 tabelas.

## Comandos

```sh
. ./engine.sh
sh tests/suite.sh fluxos163_sim fluxos163b_sim fluxos163c_sim tela163.mjs
sh instancia criar staging fluxohom && python3 -B tests/fluxos163.py fluxohom
sh instancia criar production fluxoprod && python3 -B tests/fluxos163.py fluxoprod
FORGEIA_ENV=simulation sh recovery38 backup
FORGEIA_ENV=simulation sh recovery38 restore REF
python3 -B tests/docs118.py
```
