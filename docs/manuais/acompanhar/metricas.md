# Métricas

Calcula tempo, vazão e qualidade do trabalho, e compara equipes hipotéticas. Serve para achar o gargalo antes de contratar ou mudar o processo.

Menu: **Acompanhar → Métricas**. Situação: a seção **Observado** usa registros reais. A seção **Simular cenários** é simulada e nunca muda a operação.

## Quem pode

| Perfil | Ver e simular |
|---|---|
| Quem lê Painéis | Sim |
| Usuário | Não |

## Antes de começar

Os números dependem do que está gravado nestas telas:

- itens em [Projetos e planejamento](../processos/projetos.md);
- publicações em [Integração e entrega](../engenharia/entrega.md);
- atendimentos em [Chamados](../atendimento/chamados.md).

As fichas da tela Demandas não entram aqui. O resumo delas está no [Painel](../inicio/painel.md).

## Observado

### Mudar o período

1. Escolha **Mudar janela**.
2. Informe os dias, de 1 a 365. O padrão é 30.
3. Confirme.

| Métrica | O que mede |
|---|---|
| **Lead time** | Da criação do item à conclusão. |
| **Cycle time** | Do começo do trabalho à conclusão. |
| **Throughput** | Itens concluídos no período. |
| **WIP** | Itens em andamento ou em revisão agora. |
| **Tempo de atendimento** | Da abertura à solução de um chamado. |
| **Tempo de recuperação** | O mesmo, só nas prioridades Crítica e Alta. |
| **Frequência de implantação** | Publicações ativadas por semana. |
| **Taxa de falha de mudanças** | Publicações interrompidas ou revertidas. |
| **Gargalo** | Coluna em que os itens ficam mais tempo parados. |

Os tempos usam a mediana, o valor do meio. Assim, um caso extremo não puxa o resultado.

## Definições

A seção **Definições** mostra a fórmula e a origem de cada número. Leia antes de comparar equipes.

## Simular cenários

### Comparar equipes

1. Escolha **Comparar equipes**.
2. Informe demandas por dia, pessoas e horas de cada fase.
3. Informe horas de turno e dias.
4. Confirme.

A tela compara três casos: a equipe informada, uma pessoa a mais no desenvolvimento e uma pessoa a mais na revisão.

### Montar um cenário próprio

Use **Cenários detalhados** e informe um texto JSON com 1 a 4 cenários. Cada cenário tem de 1 a 6 fases. O formato está na [referência de operações](../referencia-operacoes.md).

O resultado é a média de 10 repetições com chegada ao acaso. Trate-o como estimativa.

## Qualidade da IA

A seção mostra as notas das [avaliações](../qualidade/avaliacao-ia.md).

1. Escolha **Ver por outra visão**.
2. Agrupe por modelo, prompt, tarefa ou ambiente.
3. Use **Abrir rastro** para chegar à chamada de origem.

Toda taxa mostra a contagem. Respostas recusadas e inconclusivas ficam fora da nota.

## Erros comuns

| Mensagem ou sintoma | Causa | O que fazer |
|---|---|---|
| “sem dado” | Não há amostra no período. | Aumente os dias ou confira os registros de origem. |
| “Reduza chegadas ou dias” | A simulação ficou grande demais. | Use até 6.000 chegadas no total. |
| Gargalo inesperado | Itens sem mudança de situação. | Atualize o quadro em [Projetos e planejamento](../processos/projetos.md). |

## Limites

- A métrica mostra onde olhar. Ela não explica a causa.
- Não use os números para comparar pessoas.
- A simulação não conhece férias, retrabalho nem urgências que você não informar.

## Veja também

- [Relatórios](relatorios.md)
- [Observabilidade e continuidade](../../tecnica/observabilidade-continuidade.md)
