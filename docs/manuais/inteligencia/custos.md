# Custos

Mostra o gasto do mês com IA, por origem, e aplica limites antes de cada chamada.

Menu: **Inteligência artificial → Custos**. Situação: real. O valor é um controle interno. A cobrança final é a do fornecedor.

## Quem pode

| Tarefa | Quem |
|---|---|
| Ver o consumo e comparar | quem lê painéis: Administrador, Operador, Suporte, responsáveis, Curador de conhecimento, monitores e Auditor |
| Reservar e conciliar | Administrador |
| Definir limite e cadastrar preço | Administrador com função Operações ou Produto |
| Definir e expurgar cache | Administrador com função Operações |

## Campos

| Campo | O que escrever |
|---|---|
| **Alcance** | Organização, Setor, Funcionalidade, Fornecedor, Agente, Tarefa ou Sessão |
| **Nome, ou * para cada um** | o nome exato, ou `*` para dar o mesmo teto a cada item |
| **Período** | mês, ou total desde o início |
| **Avisar em (%)** | padrão 80 |
| **Sem tarifa, não chamar** | recusa a chamada de modelo sem preço cadastrado, quando há teto em dinheiro |

Informe ao menos um teto: valor, tokens, chamadas ou segundos.

## Passos

### Ler o consumo

1. Abra **Inteligência artificial → Custos**.
2. Em **Consumo do mês**, veja medido, estimado e sem tarifa.
3. Use **Ver por outra dimensão** para agrupar por agente, demanda, fornecedor ou modelo.

Não some duas dimensões. Elas mostram o mesmo gasto de jeitos diferentes. A previsão do mês exige consumo em pelo menos três dias.

### Definir um limite

1. Na parte **Limites**, use **Definir limite**.
2. Escolha o alcance e o nome.
3. Informe o período e os tetos.
4. Envie.

Quando há vários limites, o menor saldo manda. O **Teto de gasto por mês** da [configuração](../cadastros/estrutura.md#configuração-efetiva) de cada nível entra na mesma conta. Para parar de usar um limite, escolha **Encerrar limite**.

### Cadastrar um preço

1. Na parte **Preços**, use **Cadastrar preço** para itens cobrados por chamada ou por hora.
2. Informe a fonte do preço e a data de início.
3. Para modelos cobrados por token, cadastre a tarifa em [Rastros de IA](../acompanhar/rastros.md).

O preço vale da data em diante. O que já aconteceu mantém o preço da época.

### Reservar para uma chamada externa

1. Na parte **Reservas**, use **Reservar saldo**.
2. Depois da chamada, use **Conciliar** com o uso real e, se houver, o valor da fatura.
3. Se a chamada passou do tempo, use **Marcar sem resposta**. O valor continua ocupando saldo até a conciliação.

### Conciliar uma chamada da plataforma que ficou sem resposta

A plataforma acerta sozinha o custo das chamadas que ela faz. Quando o provedor não responde, a estimativa continua contada no teto.

1. Confira a fatura no painel do provedor.
2. Em **Reservas**, abra o item **Sem resposta** e use **Conciliar**, com o **Valor da fatura**. Sem esse valor, a estimativa fica.

Quem fez a chamada não concilia o próprio gasto, a menos que seja a única pessoa da instalação.

### Ligar o cache

1. Na parte **Cache de respostas**, use **Definir cache**.
2. Escolha a validade, as classes e o uso.
3. Para apagar tudo, use **Expurgar cache**.

O cache só reaproveita resposta para o mesmo acesso, prompt, modelo e versão das fontes. Dado pessoal ou sensível não entra. Mudar a configuração apaga o que estava guardado.

### Comparar trabalho manual e assistido

Use **Comparar manual e assistida** e informe suas premissas. O resultado é uma estimativa, não uma economia comprovada.

## Resultado

O limite aparece com o gasto atual e o teto. Ao passar da porcentagem de aviso, a tela mostra um cartão de aviso. Ao passar do teto, a chamada é recusada antes de acontecer.

## Erros comuns

| Mensagem ou sintoma | Causa | O que fazer |
|---|---|---|
| Orçamento: passaria do teto | o limite acabou | espere o período ou mude o limite |
| custo desconhecido com teto obrigatório | falta preço do modelo na moeda do limite | cadastre a tarifa |
| Defina ao menos um teto | nenhum valor foi informado | preencha um dos tetos |
| Vigência retroativa mudaria custos já apurados | a data já passou | use a data de hoje ou futura |
| Já conciliada com outros números | a reserva já foi encerrada | confira o valor registrado |
| A plataforma ainda acerta esta chamada | a resposta pode chegar | espere. O item muda sozinho |
| Quem fez a chamada não concilia o próprio gasto | a mesma pessoa pediu e tentou baixar o valor | peça a outra pessoa com função Operações |
| O teto da conexão muda em IA · Conexões | o limite pertence à conexão | mude o teto na conexão |
| Previsão ausente | menos de três dias com consumo | espere mais dados |

## Limites

- Quem tem perfil limitado a um escritório, setor ou agente vê nesta tela só os registros que a própria pessoa gerou. Os totais ficam parciais.
- Custo sem tarifa aparece como desconhecido, nunca como zero.
- Valores em moedas diferentes não são convertidos.
- A reserva não chama o fornecedor. Ela só separa o saldo.

## Veja também

- [Orçamento e cache](../../tutoriais/orcamento-e-cache.md)
- [Rastros de IA](../acompanhar/rastros.md)
- [Referência de operações](../referencia-operacoes.md)
