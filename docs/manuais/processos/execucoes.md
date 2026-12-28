# Execuções

Mostra qual motor executa as tarefas dos agentes e como elas são retomadas depois de uma parada. Aqui você também troca o motor.

Menu: **Processos e projetos → Execuções**. Situação: real nos três ambientes.

## Quem pode

A tela só abre para quem tem as duas condições:

| Condição | Quem tem |
|---|---|
| Permissão de aprovar entrega em demandas | Administrador, Operador, Responsável por escritório, Responsável por setor |
| Função Operações | definida em [Usuários](../cadastros/usuarios.md) |

## Os dois motores

Os dois já vêm com a plataforma. Não há serviço a instalar.

| Motor | Depois de uma parada |
|---|---|
| **Fila simples** | a tarefa volta para a fila e recomeça |
| Durável | a tarefa aproveita o resultado que já estava gravado |

Nos dois casos, a tarefa vai para falha depois de três tentativas.

## Passos

### Conferir

1. Abra **Processos e projetos → Execuções**.
2. Veja o motor em uso.
3. Veja **Tarefas por situação**.

### Trocar o motor

1. Escolha **Trocar o motor**.
2. Escolha o motor e escreva o motivo.
3. Clique em **Alterar para novas tarefas**.

A troca vale para tarefas criadas depois dela. As que já existem terminam no motor em que começaram.

## Resultado

A tela mostra o motor escolhido. A troca fica registrada com a pessoa e o motivo.

## Erros comuns

| Mensagem ou sintoma | Causa | O que fazer |
|---|---|---|
| A tela não aparece no menu | falta a função Operações ou a permissão | peça ao administrador |
| Uma tarefa continua no motor anterior | ela foi criada antes da troca | espere terminar. A troca vale para as próximas |

## Limites

- Esta tela não pausa, retoma nem cancela uma tarefa. Faça isso na demanda, em [Demandas](../trabalho/demandas.md) ou [Minhas atividades](../trabalho/atividades.md).
- Para ver o que cada agente faz, use o [Monitor de agentes](../acompanhar/agentes.md).

## Veja também

- [Falhas e retomada](../../tecnica/falhas.md)
- [Referência de operações](../referencia-operacoes.md)
