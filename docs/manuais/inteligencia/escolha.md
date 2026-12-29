# Escolha automática

Define qual modelo atende cada pedido e mostra por que os outros ficaram de fora.

Menu: **Inteligência artificial → Escolha automática**.

| Aba | Situação |
|---|---|
| Regras de escolha | real para os trabalhos dos agentes quando a política cita um modelo liberado. **Simular** e **Reservar** são ensaio e só usam o simulador |
| Comparação | real com os modelos locais. Fornecedores externos são simulados e só aparecem na simulação |

## Quem pode

| Tarefa | Quem |
|---|---|
| Ver | quem lê agentes: Administrador, Operador, Suporte, Curador de conhecimento, responsáveis, monitores e Auditor |
| Criar política | Administrador e responsáveis por escritório, setor ou agentes |
| Simular ou reservar uma escolha | Administrador |
| Comparar modelos | Administrador com função Engenharia, QA ou Produto |
| Pedir habilitação | Administrador com função Engenharia, Operações ou Produto |
| Decidir habilitação | outra pessoa, Administrador com função Operações ou Produto |
| Perguntar com roteamento | Administrador |

## Aba Regras de escolha

### Criar uma política

1. Cadastre antes os perfis em [Conexões e modelos](modelos.md).
2. Abra **Inteligência artificial → Escolha automática → Regras de escolha** e escolha **Nova política**.
3. Escolha o modo, o primeiro modelo e a alternativa. Em **Só modelo deste Mac**, use **Sim** para deixar provedor externo de fora.
4. Informe o orçamento e a cota.
5. Escolha **Salvar política**.

| Modo | Como escolhe |
|---|---|
| **Fixo** | sempre o primeiro modelo |
| **Preferência ordenada** | o primeiro que puder atender |
| **Automático limitado** | o melhor pela soma dos pesos de qualidade, custo e rapidez. Exige comparação já feita |

Quando há mais de uma preferência, vale a primeira nesta ordem: Sessão, Atividade, Evento, Etapa, Agente, Processo, Setor, Fábrica, Padrão.

### Como a plataforma escolhe o modelo de um trabalho

A ordem é sempre esta:

1. O modelo com que o trabalho já começou.
2. O modelo definido na [configuração efetiva](../cadastros/estrutura.md) do agente ou do lugar.
3. A última política criada nesta aba que cite um modelo liberado para o tipo de trabalho.
4. Sem política, o tipo de trabalho decide. Raciocínio complexo, revisão e QA usam o mais forte. Os outros usam o mais barato.

Antes disso, saem da lista os modelos que não podem receber aquele dado, os de provedor não permitido, os sem preço e os sem a capacidade pedida.

A plataforma não mede a qualidade de cada modelo externo. Ela considera mais forte o de maior preço de saída entre os que você liberou. Se isso não servir, defina o modelo no agente ou crie uma política.

Para os agentes, **Automático limitado** segue a regra do item 4 entre os modelos da política. O orçamento e a cota da política valem só no ensaio. Para limitar gasto real, use os tetos.

### Ensaiar uma escolha

1. Na política, abra **Simular e reservar**.
2. Informe a atividade e a classe dos dados.
3. Escolha **Simular** para ver o resultado sem gravar.
4. Escolha **Reservar** para separar um crédito.
5. Depois do uso, informe como terminou em **Reconciliar**.

Duas falhas seguidas tiram o modelo da escolha por 30 segundos. **Revogar modelo** o tira da política.

## Aba Comparação

Usa o menor modelo que passou na avaliação da tarefa.

### Colocar um modelo em uso

1. Tenha uma suíte aprovada em [Avaliação de IA](../qualidade/avaliacao-ia.md).
2. Na parte de perfis, use **Pedir habilitação**. Informe a classe máxima e as tarefas.
3. Outra pessoa decide a habilitação.
4. Use **Comparar modelos** com a suíte e até 3 repetições.
5. Leia os casos certos, o tempo e o custo por tarefa.

A medição vale 30 dias. Ela deixa de valer se o modelo, a configuração ou a suíte mudar.

### Ver a escolha ou perguntar

- **Ver escolha sem executar** mostra o modelo escolhido e o motivo de cada exclusão.
- **Perguntar com roteamento** responde. Se a validação reprovar a resposta, um segundo modelo tenta uma vez.

| Campo | Regra |
|---|---|
| **Classe dos dados** | dado que não é público nunca vai para fornecedor externo |
| **Qualidade mínima** | padrão 0,9 |
| **Teto em BRL** | modelo sem preço cadastrado fica de fora |

## Resultado

A tela mostra o modelo escolhido e a lista de excluídos, cada um com o motivo.

## Erros comuns

| Mensagem ou sintoma | Causa | O que fazer |
|---|---|---|
| Perfil não habilitado | falta habilitar o modelo | peça a habilitação |
| Sem histórico válido nesta tarefa | não há medição ou ela venceu | rode a comparação |
| Quem pede não aprova | você fez o pedido | peça a outra pessoa |
| Suíte sem revisão independente | a suíte não foi aprovada | peça a revisão da suíte |
| Custo desconhecido com teto definido | falta tarifa | cadastre o preço em [Rastros de IA](../acompanhar/rastros.md) |
| Aguardar intervenção | nenhum modelo da política pode atender | leia os motivos e mude a política |
| Métrica ausente | modo automático sem comparação dos perfis | compare os perfis ou use outro modo |
| Situação **Revisão humana** | a resposta não passou na validação e foi retida | trate com uma pessoa |

## Limites

- A comparação não aponta vencedor comercial, porque nenhum fornecedor real foi medido.
- Os modelos locais desta tela extraem frases das fontes. Eles não são modelos de linguagem.

## Veja também

- [Prompts](prompts.md)
- [Custos](custos.md)
- [Primeira avaliação](../../tutoriais/primeira-avaliacao.md)
- [Referência de operações](../referencia-operacoes.md)
