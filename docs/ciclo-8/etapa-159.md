# 159 · Tarefas e critério de pronto

- Estado: VALIDADA em 29/12/2026 (UTC−3).
- Base: commit `fe58397`, da [etapa 158](etapa-158.md), branch `forgeia/ciclo-8-143-171`.
- Migração: `0032`, só acréscimo. Partidas, tarefas e trilha, com acesso por linha e sem apagar. O trabalho de cada tarefa continua na fila que já existia.
- **Não testado com o serviço real.** A prova usou o servidor de contrato e o Simulador.

## O que mudou

| Área | Mudança | Onde |
|---|---|---|
| Tarefa | Saída esperada em itens, cinco tipos de entrega e sete regras conferidas sem modelo | [tarefa.py](../../apps/api/tarefa.py) |
| Partida | Fixa versões da equipe, dos agentes e das ferramentas; decide o que vem depois; pausa, retoma e cancela | [partidas.py](../../apps/api/partidas.py) |
| Motor | Conferência na entrega, volta com o motivo, agente conferente e pausa para pessoa no meio | [motor.py](../../apps/api/motor.py) |
| Pessoa | Tarefa de equipe em Minhas atividades, com prazo, opções e versão | [atividades.py](../../apps/api/atividades.py) |
| Tela | Escrever tarefa, começar, acompanhar, ver entregas e histórico | [equipes.py](../../apps/api/equipes.py) |
| Banco | Três tabelas novas | [equipes159.py](../../apps/api/migrations/versions/equipes159.py) |

## Pronto quando

| Critério | Resultado |
|---|---|
| Cada campo do item 1 com efeito provado | OK em `tarefas159` e `tarefas159_sim`. “O gerente escolhe” depende do modo hierárquico, da etapa 160 |
| Entrega que não atende volta, é corrigida e passa; outra para no limite com o que faltou | OK nas duas provas |
| Três tarefas ao mesmo tempo e a quarta só depois | OK, pelos fatos gravados: três juntas por cerca de 5 segundos |
| Pausa sobrevive a reinício de todos os serviços e a mais de 24 horas | OK. Nove contêineres reiniciados e relógio da partida adiantado em 31 horas |
| Quem pediu ou produziu não aprova; versão antiga dá conflito | OK, 403 e 409 |
| Planos e delegações antigos continuam legíveis e podem terminar | OK em `orch58`, `gov116`, `atividades137` e `tela137` |

## Decisões

- **Contexto declarado.** A tarefa recebe só o que declarou em “recebe a entrega de”. Sem isso, recebe das tarefas que ela espera.
- **Sem “pode correr junto”**, a tarefa espera todas as anteriores da lista.
- **Tempo de pessoa** não gasta o limite de minutos.
- **Sem agente conferente disponível**, o item vai para uma pessoa. Nunca conta como cumprido.
- **Prazo vencido** avisa ou abre para quem substitui. Nunca aprova.
- **Memória ao concluir** é proposta em nome de quem pediu. Outra pessoa decide.
- **Base obrigatória** continua valendo: sem fonte para a tarefa, ela para e diz o que fazer.

## Defeitos achados e corrigidos

- Equipe na versão 1 não mostrava Nova tarefa nem Começar. Achado por `tela159`.
- Uma pergunta do agente fazia pular a aprovação combinada para o meio da tarefa. Achado por `tarefas159`.
- O relógio das partidas refazia tudo a cada 2 segundos e deixava a lista de atividades lenta com volume. Passou a agir só com novidade.
- O motivo de saída fora do formato aparecia em inglês.
- `equipes157_sim` e `ferramentas158_sim` dependiam de base limpa. Ficaram independentes.

## Comandos

```sh
. ./engine.sh
sh tests/suite.sh tarefas159_sim equipes157_sim ferramentas158_sim orch58 gov116 fin112 rls jobs
sh tests/suite.sh tela157.mjs tela158.mjs tela159.mjs tela129.mjs
python3 -B tests/tarefas159.py INSTANCIA
python3 -B tests/motor154.py INSTANCIA
python3 -B tests/protecao156.py INSTANCIA
python3 -B tests/agentes157.py INSTANCIA
python3 -B tests/ferramentas158.py INSTANCIA
python3 -B tests/escopos144.py INSTANCIA
node tests/tela137.mjs INSTANCIA
python3 -B tests/atividades137.py INSTANCIA
python3 -B tests/docs118.py
```

`atividades137` grava milhares de demandas direto no banco. Rode por último: a instância não sobe de novo depois dela.
