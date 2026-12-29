# 160 · Equipes e processos

Fase 4 · Depende de: 159 · Pedidos 4, 8, 10 e 15

## Objetivo

Reunir agentes e tarefas em uma equipe que recebe um caso, trabalha em sequência ou com um gerente e entrega.

## Ponto de partida

- `orch58.py` monta plano com orquestrador geral e de área, com limites, pausa, retomada e aprovação. É a base a estender. `kits57` diz quem pode o quê.

## Construir

1. **Equipe** com nome, objetivo, setor, responsável humano, agentes, tarefas, processo, entradas exigidas, limites, memória e versão. Rascunho, em avaliação, ativa e pausada, como o agente.
2. **Modelo de equipe e execução são coisas diferentes.** Cada partida fixa versão da equipe, dos agentes, das ferramentas e das regras.
3. **Partida** com as entradas do caso, tipadas e conferidas, pela tela, por uma demanda, por um fluxo, pela API ou em lote. Mostra custo estimado, prazo e quem vai decidir, antes de começar.
4. **Sequencial**: tarefa após tarefa, na ordem ou pela dependência. É o padrão e o recomendado na tela.
5. **Hierárquico**: um agente gerente distribui, cobra, pede correção e junta. Ele só usa agentes da equipe, não cria agente, não muda permissão e não aprova no lugar da pessoa. Exige modelo definido e teto próprio. A tela avisa que custa mais e varia mais.
6. **Delegação** dentro da equipe, com limite de profundidade e de volta ao mesmo agente. O pedido leva tarefa, critério e contexto mínimo.
7. **Ajuda para decidir se precisa de equipe.** O assistente pergunta por especialização, paralelismo e tamanho do contexto. Se nenhum se aplica, sugere um agente só e diz por quê.
8. **Montagem rápida**: criar uma equipe a partir de um modelo pronto ou de uma descrição em texto. Uma equipe sugerida por modelo é sempre rascunho e não concede permissão.
9. **Acompanhamento**: quadro de tarefas com quem faz, espera, custo e saída de cada uma, mais a linha do tempo. Aproveite o monitor e a fábrica ao vivo com os fatos que já existem.
10. **Execução de teste** com entradas de exemplo, em conexão simulada na simulação ou com teto baixo nos outros ambientes, sem efeito externo.

## Pronto quando

- Uma equipe de três agentes e quatro tarefas vai do YAML à entrega, em sequência, com a saída de uma alimentando a próxima.
- A mesma equipe no modo hierárquico conclui, com cada decisão do gerente gravada. Gerente que insiste em agente de fora, laço de delegação e gasto acima do teto são contidos.
- Mudar a equipe durante uma execução não altera a que está em curso.
- Pausar, retomar, cancelar e repetir a partir de uma tarefa funcionam, sem refazer as anteriores.
- Pessoa sem conhecimento técnico monta e parte uma equipe pela tela em menos de 15 minutos. Se ninguém testar, registre como não testado com pessoas.
- As telas e os testes de orquestração continuam passando.

## Commit

`feat(equipes): [160] executar equipes em processo sequencial ou hierárquico`
