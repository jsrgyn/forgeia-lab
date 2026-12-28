# 92 · Produto, requisitos, fluxogramas, Kanban, Scrum e MS Project

- Estado: validada localmente em 2026-12-24T22:41:39-03:00. Envio pendente.
- Menu: Administração → Produto e planejamento; personas no pacote de mesmo nome.

## Entregue

- Onze personas de produto, processo, documentação, implantação e treinamento.
- `apps/api/plan92.py`: planos, épicos, histórias, requisitos, tarefas, marcos, sprints com capacidade, revisão e retrospectiva.
- Quadro, sprint, backlog e cronograma leem o mesmo registro. O limite de WIP vale para mouse, teclado e API.
- Cronograma com calendário, feriados, folga, caminho crítico, linha de base e diferença planejado/real.
- Fluxograma editável e versionado, com decisão, paralelismo, junção, devolução e responsável. Publicar exige diagrama válido.
- Exportação e importação do XML do Microsoft Project, com CSV alternativo. A importação sempre cria um plano novo.
- `apps/web/Widgets.jsx`: Kanban, Gantt e Fluxo.

## Verificação

```sh
sh tests/suite.sh plan92 tela92.mjs telas-evo.mjs
```

Observado: um requisito virou quatro tarefas, entrou na sprint e chegou a Concluído. Ciclos direto, por resumo e por hierarquia foram recusados. Aumentar uma tarefa moveu o término em dois dias. O XML exportado e reimportado manteve calendário, marco, dependências, folgas e linha de base.

## Mapeamento com o Microsoft Project

| ForgeIA | XML do Project |
| --- | --- |
| Número, título e hierarquia | UID, Name e OutlineLevel |
| Dias úteis e feriados | Calendar e WeekDay |
| Duração e prioridade | Duration (8 h por dia) e Priority |
| Dependência e folga | PredecessorLink tipo 1 e LinkLag |
| Não iniciar antes | ConstraintType 4 |
| Linha de base e datas reais | Baseline 0, ActualStart e ActualFinish |

Não são transportados: critérios de aceite, pontos, raia, sprint, coluna e tipo do item. Na leitura, a tela informa dependências de outro tipo, frações de dia, folgas negativas, restrições e recursos adicionais que foram simplificados.

## Limites

- O arquivo segue o esquema público, mas não foi aberto no Microsoft Project, que não existe neste ambiente.
- Não há leitura nem gravação de MPP. Edições sem importação de XML devem usar o CSV.
- Só há dependência término-início com folga em dias. O limite é de 300 itens por plano.

## Reversão

Reverter o commit. Planos e fluxos permanecem no histórico.
