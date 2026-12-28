# 137 · Minhas atividades

- Estado: validada localmente em 2026-12-27 (America/Sao_Paulo).
- Base: commit da etapa 136, branch `forgeia/ciclo-7-119-142`.

## O que mudou

| Item | Onde |
|---|---|
| Uma lista só para demanda, execução, plano, tarefa de plano e delegação, calculada na hora a partir da origem | [atividades.py](../../../apps/api/atividades.py) |
| Nove situações comuns, com tabela de equivalência | [manual](../manuais-anteriores/atividades.md#situações), atividades.py |
| Três visões, lista e quadro, filtros e contagem por situação | [Atividades.jsx](../../../apps/web/Atividades.jsx) |
| Decisões com efeito explicado, motivo e o que já aconteceu | atividades.py, Atividades.jsx |
| Reprovar plano, corrigir plano devolvido e cancelar delegação, que não existiam | [orch58.py](../../../apps/api/orch58.py), [delegation.py](../../../apps/api/delegation.py) |
| Motivo na trilha ao pausar ou cancelar execução | [jobs.py](../../../apps/api/jobs.py) |
| Avisos internos com número no menu | atividades.py, [Casca.jsx](../../../apps/web/Casca.jsx), tabela `activity_notices` |
| Prazo combinado na demanda, que vale para as execuções | atividades.py |
| Substituto recebe as pendências do afastamento | [ausencias.py](../../../apps/api/ausencias.py), [backlog.py](../../../apps/api/backlog.py), orch58.py |

A origem continua mandando. A tela nova não tem motor próprio: cada decisão é gravada pelo módulo de origem, com as regras dele.

## Decisões

- O substituto precisa da função que a etapa exige. Quando falta, a tela avisa.
- Quem corrige no lugar de outra pessoa também não aprova aquela versão.
- Responder a dúvida grava a resposta nas regras, em versão nova, e devolve a demanda à Análise. É a única forma de o agente ler a resposta sem perder o histórico.
- Baixo risco: demanda em revisão que não é de prioridade alta, e pausar ou retomar execução comum. Só isso entra no lote.
- Plano que passa por setores fora do alcance aparece sem título nem pedido, e a pessoa não decide.
- O aviso só nasce para o que mudou no último dia, sem o conteúdo do pedido.
- Quem responde por um agente acompanha a execução dele mesmo quando a demanda é de outro setor, sem ler o pedido. É a regra de alcance que já valia.

## Como repetir

```sh
. ./engine.sh
sh instancia criar staging ensaio
node tests/tela137.mjs ensaio
python3 -B tests/atividades137.py ensaio
sh instancia remover ensaio
python3 -B tests/cancela137.py
```

`atividades137` fica por último: ele grava 4.000 demandas direto no banco, e a instância não atualiza mais.

## Resultado

| Critério | Resultado |
|---|---|
| Demanda, execução e plano na mesma lista, com contagem igual às fontes | Aprovado (`atividades137`), por tipo, por situação e no quadro |
| As sete decisões pela tela, por pessoas de alcances diferentes | Aprovado (`tela137`): cinco pessoas decidem ou consultam, em dois setores |
| Cancelar execução aprovada, com o executor reiniciado no meio | Aprovado (`cancela137`), com o executor parado e depois da volta. Nenhuma entrega, efeito ou passo seguinte |
| Duas pessoas ao mesmo tempo | Aprovado: uma vence, a outra lê quem decidiu e mantém o texto escrito |
| Outro setor não vê nem decide, também por chamada direta | Aprovado (`atividades137`, `tela137`, `matriz125`) |
| 5.000 atividades em até um segundo | 5.225 atividades em 0,12 s; quadro em 0,15 s |
| Larguras, contraste, nomes e alvos | Aprovados nas cinco larguras |
| Suítes de serviço na simulação | orch58, jobs, kits57, notify45, inbox42, support89, limites131 |
| Telas na simulação | tela35, tela42, tela58, tela129, telas129 |
| Cópia, conferência e restauração | Aprovadas: cópia com a tabela nova, arquivo truncado e chave ausente recusados, 43 comparações iguais depois de restaurar |
| Instância vazia | matriz125, tela125, tela128, tela130, usuarios126, listas128, menu127, status127, estrutura132, agentes133, essencial122, trabalho122, vazio121 |

`tela35` e `tela42` usavam a tela antiga e foram ajustadas. `limites131` ganhou a medida da rota nova.

`tela129` falhou quatro vezes na porta 4232 e passou por outra ponte. O portal aberto naquela porta é de antes da etapa 127 e perde conexões quando a tela troca depressa. Feche e abra o portal da simulação para usar a ponte atual. Nos testes, `PONTE=porta` usa uma ponte à parte.

## Limites

- Revisões dentro dos outros módulos, como documentos e publicações, não aparecem aqui. Continuam na tela de cada um.
- Nada é enviado para fora: os avisos ficam no portal.
- Sem prazo automático: alguém precisa combinar a data.

## Reversão

`git revert` do commit desta etapa. A tabela de avisos permanece e é ignorada. As decisões já gravadas continuam nos módulos de origem.
