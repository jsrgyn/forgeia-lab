# 154 · Motor dos agentes

- Estado: VALIDADA em 29/12/2026 (UTC−3).
- Base: commit `c0934ee`, da [etapa 153](etapa-153.md), branch `forgeia/ciclo-8-143-171`.
- Migração: 0031, `motor154`. Cria `agent_turns` e guarda o momento em que cada trabalho foi pego.
- **Não testado com o serviço real.** A prova usou o servidor de contrato, que imita os três provedores.

## O que mudou

| Área | Mudança | Onde |
|---|---|---|
| Laço | Um só para toda a plataforma. Cada volta é gravada antes da próxima | [motor.py](../../apps/api/motor.py), [ferramentas.py](../../apps/api/ferramentas.py) |
| Limites | Por trabalho: 20 voltas, 40 ferramentas, 200.000 tokens, 30 minutos, 5 na moeda da conexão. Mudam por lugar e por agente | [escopos.py](../../apps/api/escopos.py) |
| Contexto | Ordem fixa, limite e origem por parte. O que foi cortado aparece | [motor.py](../../apps/api/motor.py) |
| Escolha do modelo | Um lugar só. Julgamento pede o modelo mais forte; volume, o mais barato | [escolha.py](../../apps/api/escolha.py), [routing.py](../../apps/api/routing.py) |
| Reserva de modelo | Só a que a pessoa escolheu, com a mesma permissão de dado. A troca aparece no resultado | [motor.py](../../apps/api/motor.py) |
| Gasto | Reserva antes de cada chamada e acerto depois. Sem saldo, o trabalho espera e avisa quem responde pelo teto | [fin112.py](../../apps/api/fin112.py), [chamada.py](../../apps/api/chamada.py) |
| Cache e modo verboso | Desligados. O cache vale 24 horas; o verboso guarda por 7 dias | [motor.py](../../apps/api/motor.py) |
| Vagas | 6 comuns, 4 por fábrica, 3 por setor, 4 por provedor e 3 para emergência | [scheduler.py](../../apps/api/scheduler.py), [conta.py](../../apps/api/conta.py) |
| Telas | Passos do trabalho, vagas e o campo **Só modelo deste Mac** na política | [Jobs.jsx](../../apps/web/Jobs.jsx), [Conta.jsx](../../apps/web/Conta.jsx), [Routing.jsx](../../apps/web/Routing.jsx) |

## Pronto quando

| Critério | Resultado |
|---|---|
| Cada especialidade vai do pedido à entrega | OK. 16 especialidades, com duas ferramentas, formato fixo e 32 chamadas no razão |
| Worker morto entre duas voltas continua sem repetir | OK. Uma chamada antes da queda, duas no total, uma nota gravada |
| Tetos de voltas, tempo e dinheiro param com o motivo | OK. Também os de ferramentas, tokens e repetição |
| Equipe com três provedores conclui e o relatório mostra quem usou o quê | OK |
| Falha do provedor nunca vira entrega | OK. Fora do ar, resposta cortada e sem saldo deixam o trabalho à espera |
| Quatro fábricas recebem vaga de forma equilibrada | OK. Em 40 vagas seguidas, 10 para cada; no máximo 2 ao mesmo tempo por fábrica |
| Simulação e testes antigos mantidos | OK. `jobs`, `crash25` e `recover25`, `monitor139` e `atividades137` |

## Memória do worker

O limite do contêiner é 384 MiB.

| Trabalhos ao mesmo tempo | Memória |
|---|---|
| Nenhum | 99,5 MiB |
| 6 | 101,7 MiB |
| 9 | 106,1 MiB |
| 11 | 105,2 MiB |

O contrato responde textos curtos. Respostas longas de verdade podem usar mais.

## Defeitos achados e corrigidos

- Um valor maior que o padrão era ignorado sem aviso nos limites por lugar. Vinha da etapa 144.
- As regras aprovadas da fábrica não chegavam ao modelo.
- Toda política criada pela tela recusava modelo externo sem dizer. O campo agora aparece.
- `crash25` escrevia num objeto que passou a ser só de leitura. O ensaio foi ajustado.

## Comandos

```sh
. ./engine.sh
sh lab32 build
sh instancia criar staging f154
python3 -B tests/motor154.py f154
python3 -B tests/vagas154.py f154
node tests/tela154.mjs f154 FABRICA   # a fábrica que motor154 mostra no fim
FORGEIA_ENV=simulation sh lab32 up
sh tests/suite.sh jobs backlog gateway61 fin112 comp106 rls
```

Também passaram `essencial122`, `espera152`, `ponte153`, `escopos144`, `metr113`, `access14`, `profiles83`, `sec97`, `personas88`, `cat115`, `qual96`, `orch58`, `obs103`, `gov116`, `cancela137` e `texto151_sim`. `tela154` cobre 390, 800 e 1280 px. Cópia e restauração: 54 comparações iguais.

## Limites

- "Mais forte" é medido pelo preço do modelo, por falta de outro dado confiável no cadastro.
- `monitor139` falhou uma vez por tempo esgotado, com a máquina ocupada por outros testes. Sozinho, passou.
- Base de conhecimento nova nasce Restrita. Agente que a usa só vai a modelo deste Mac, até alguém marcá-la como Interna.

## Volta

`git revert` do commit desta etapa e `sh lab32 build`. A tabela nova pode ficar; nada antigo depende dela.
