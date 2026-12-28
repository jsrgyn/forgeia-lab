# Orquestradores

Divide um pedido grande entre agentes e controla quem faz o quê. A aba **Planos** monta e aprova a divisão. A aba **Delegações** cuida da fila entre agentes.

Menu: **Cadastros da fábrica → Orquestradores**. Situação: planos, limites e aprovações são reais. A tela de planos mostra quem executa. Na simulação, as saídas são geradas por um executor simulado e trazem esse rótulo.

O agente de nível Orquestrador é cadastrado em [Agentes](agentes.md). Esta tela usa os que já existem.

## Quem pode

| Função ou perfil | O que faz |
|---|---|
| Quem lê Demandas e execuções | Vê planos e fila |
| Quem tem a ação Editar | Cria pedidos de plano |
| Quem tem a ação Executar | Enfileira trabalhos |
| Função Engenharia | Aprova o plano |
| Função Operações | Executa, pausa, delega e reprocessa |
| Quem tem a ação Aprovar entrega e não fez o pedido | Aprova a entrega final |
| Responsável pelo agente | Decide as delegações dele |

## Antes de começar

- [Agentes](agentes.md) ativos.
- Para **Planos**: áreas com persona ativa, kit e agente, em [Personas e especialidades](personas.md#pacotes). É preciso outra persona ativa para revisar.
- Para **Delegações**: uma [demanda](../trabalho/demandas.md).

## Planos

### Criar e executar um plano

1. Escolha **Novo pedido**.
2. Escreva título e pedido. Escolha de 1 a 6 áreas.
3. Confira **Limites do plano**.
4. Escolha **Gerar plano**.
5. Uma pessoa da função Engenharia lê a árvore e usa **Aprovar plano** ou **Devolver plano**.
6. Uma pessoa da função Operações usa **Executar próximo passo** até o fim.
7. Quem tem a ação Aprovar entrega, e não fez o pedido, usa **Aprovar entrega final**.

| Limite | Começa em | Faixa |
|---|---|---|
| Passos | 40 | 1 a 200 |
| Níveis de delegação | 3 | 1 a 5 |
| Créditos | 60 | 1 a 500 |
| Tempo em segundos | 3.600 | 10 a 86.400 |
| Tarefas ao mesmo tempo | 2 | 1 a 5 |

Créditos são uma unidade interna. Eles não são dinheiro.

### Quando algo falha

- Cada tarefa tem até 3 tentativas.
- Depois disso, o plano pede uma pessoa.
- A função Operações pode usar **Reprocessar**. Outra saída é **Delegar** a tarefa.
- **Pausar** segura o plano. **Cancelar plano** encerra. Quem fez o pedido também pode cancelar.

## Delegações

### Enfileirar um trabalho

1. Escolha **Enfileirar trabalho**.
2. Informe **Demanda**, **Competência**, **Prioridade** e **Prazo em minutos**. O número maior sai primeiro, e cada minuto de espera soma um ponto.
3. Se houver, escolha a **Política** de [escolha automática](../inteligencia/escolha.md).
4. Escolha **Enfileirar**.

A vaga de emergência exige a ação Aprovar entrega.

### Conduzir uma tarefa

1. Abra **Ver mensagens e agir**.
2. Use **Atribuir** para dar a tarefa a um líder ou orquestrador.
3. Ele usa **Delegar** para passar a quem executa.
4. Use **Solicitar regra** se faltar informação e **Escalar** se faltar decisão.
5. Use **Entregar** com a evidência.

Quem clica é a pessoa responsável pelo agente, quem a substitui ou um administrador.

## Resultado

O plano termina como Entregue. A tarefa termina com evidência. As pendências aparecem em [Minhas atividades](../trabalho/atividades.md).

## Erros comuns

| Mensagem | Causa | O que fazer |
|---|---|---|
| “Sem persona ativa com kit nas áreas…” | A área não tem equipe pronta. | Complete a aba [Pacotes](personas.md#pacotes). |
| “Revisão exige outra persona ativa diferente da autora” | Só há uma persona. | Ative outra. |
| “Há outra tarefa prioritária” | A fila tem ordem. | Atenda a primeira da lista. |
| “Quem responde pelo agente decide” | Você não responde por ele. | Avise a pessoa responsável. |
| “Outro responsável alterou a fila” | Houve mudança ao mesmo tempo. | Atualize e confira. |
| “Ciclo interrompido” | A tarefa voltaria a quem já a teve. | Escolha outro agente ou escale. |

## Limites

- Uma delegação passa por até 3 agentes, 8 passos e 6 créditos.
- A tarefa que espera há mais tempo sobe na fila, a cada minuto.
- O plano não muda a etapa da demanda. A entrega precisa de aprovação humana.

## Veja também

- [Monitor de agentes](../acompanhar/agentes.md)
- [Situações e transições](../../tecnica/estados.md)
