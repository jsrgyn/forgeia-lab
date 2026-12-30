# Autonomia e emergência

Define o que um agente pode fazer sozinho e para o trabalho quando algo sai do controle.

Menu: **Governança → Autonomia e emergência**. Situação: real nos três ambientes.

## Quem pode

| Ação | Quem |
|---|---|
| Ver | Perfis Administrador e Auditor |
| Parar e retomar | Administrador com a função Operações ou Produto |
| Propor política | Administrador com a função Produto, Operações ou Engenharia |
| Decidir política ou exceção | Administrador com a função Produto ou Operações, por quem não propôs |
| Aprovar ação pedida | Administrador com a função Produto, Operações ou QA, por quem não pediu |

Um perfil próprio que altere parâmetros também serve. Veja [Perfis e permissões](../cadastros/perfis.md).

## Antes de começar

Tenha duas pessoas com acesso a esta tela. Quem parou não autoriza a retomada.

## Passos

### Parar o trabalho

1. Use **Ver alcance** para saber o que será afetado.
2. Para toda a fábrica, use **Parar tudo neste projeto**. Para um setor, agente, fornecedor ou ferramenta, use **Parar um escopo**.
3. Escolha **Modo**:
   - `drenar` deixa terminar o que está rodando, e nenhum pedido novo sai para um provedor;
   - `interromper` solta tudo agora, corta o envio em curso a um provedor e pede conferência.
4. Escreva **Motivo** e confirme.

**Alvos disponíveis** lista os nomes aceitos. A parada vale para portal, API, MCP, A2A, conversas e fila de trabalho. Consultar continua permitido. Também continua permitido cancelar uma execução ou tarefa externa e decidir fornecedores.

### Retomar

1. Em cada item pendente, use **Conferir efeito**. Escolha `repetir`, `já concluído` ou `descartar` e escreva o que conferiu.
2. Com tudo conferido, outra pessoa usa **Retomar**.

Cada trabalho volta à fila uma vez. O que outra parada ainda cobre continua retido.

### Criar uma política

1. Use **Simular política** para comparar o que muda.
2. Use **Propor política**. O asterisco vale para todos.
3. Outra pessoa usa **Decidir**.

| Nível | O que o agente faz |
|---|---|
| `observar` | Só registra |
| `sugerir` | Propõe e não executa |
| `executar após aprovação` | Espera uma pessoa |
| `executar automaticamente` | Executa dentro do limite diário |

Entre as políticas que se aplicam, vale a mais restritiva. Sem política, o agente só observa. O cadastro do [agente](../cadastros/agentes.md) pode restringir ainda mais. A [configuração](../cadastros/estrutura.md#configuração-efetiva) da fábrica, do setor e da equipe também, e nem uma exceção passa por cima dela.

### Pedir uma exceção

1. Use **Pedir exceção**. Informe a ação e um agente ou setor.
2. Defina **Duração em horas**, até 168.
3. Outra pessoa decide. A exceção pode ser revogada a qualquer momento.

### Dispensar a conferência de uma pessoa

Vale só para `aceitar entrega revisada`, em [Trabalho dos setores](../trabalho/demandas.md#trabalho-dos-setores).

1. Use **Pedir exceção** e escolha a ação `aceitar entrega revisada` e o nível `executar automaticamente`.
2. Escolha o setor e diga quantas entregas de cada cem uma pessoa continua conferindo, de 5 a 100.
3. Outra pessoa decide. A exceção dura no máximo sete dias.

Não vale para trabalho de risco médio ou alto, pedido que veio de fora ou entrega com item não conferido.

### Pedir uma ação

1. Use **Pedir ação** e escolha **Ação** e **Classe dos dados**.
2. A política decide se a ação só é registrada, espera aprovação ou roda.
3. Se esperar, outra pessoa usa **Decidir**.

**Chave para não repetir** impede executar o mesmo pedido duas vezes.

## Resultado

- Com parada ativa, o topo da tela mostra a palavra ATENÇÃO e o número de paradas.
- Trabalho recusado mostra `Suspenso por emergência`, com o escopo e o motivo.
- O pedido de ação termina como Executado, Falhou ou Resultado incerto.

## Erros comuns

| Mensagem | Causa | O que fazer |
|---|---|---|
| `Este escopo já está parado` | Já existe parada igual | Use a que está na lista |
| `Informe o alvo da parada` | O escopo escolhido precisa de nome | Copie de **Alvos disponíveis** |
| `Concilie antes: …` | Há efeitos sem conferência | Confira cada um |
| `Quem parou não autoriza a retomada` | A mesma pessoa tentou retomar | Peça a outra pessoa |
| `A política mudou: …` | A ação não é mais permitida | Refaça o pedido |
| `Aprovação humana obrigatória para este risco ou classe` | Risco alto ou dado sensível | Peça a aprovação |

## Limites

- Risco alto e dado sensível sempre pedem uma pessoa. A única exceção é responder pergunta com dado sensível. Política e exceção não mudam isso.
- A parada vale para uma fábrica em um ambiente.
- A plataforma não desfaz o que já chegou a um sistema externo.

## Veja também

- [Segurança e privacidade](seguranca.md)
- [Permissões](../../tecnica/permissoes.md)
- [Todas as operações e campos](../referencia-operacoes.md)
