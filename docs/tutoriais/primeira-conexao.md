# Primeira conexão com um provedor

Você vai ligar um provedor de IA, com teto de gasto baixo, e receber a primeira resposta.

> Este exercício usa um serviço pago, na sua conta. Com os valores abaixo, os envios ficam abaixo de 3 centavos de dólar em um modelo de até 5 dólares por milhão de tokens de entrada e 25 de saída.

## Antes de começar

- Homologação no ar, com uma fábrica criada. Siga [homologação](../../SUBIR-HOMOLOGACAO.md). A simulação não aceita provedor de verdade.
- Uma pessoa com perfil Administrador e **outra** com a função Produto. Se só há uma pessoa ativa, ela decide sozinha e o registro guarda a exceção.
- Conta no site do provedor, com crédito.

A assinatura comum de um chat, como a do ChatGPT ou a do Claude, não substitui a chave. São produtos separados.

## Passos

### No site do provedor

1. Crie uma chave só para o ForgeIA, com o mínimo de permissão.
2. Defina um limite de gasto também lá.

### Cadastrar

1. Abra **Inteligência artificial → Conexões e modelos → Conexões** e escolha **Cadastrar conexão**.
2. Escolha o **Provedor** e leia o que ele faz com os dados.
3. Em **Apelido**, escreva `Primeiro teste`.
4. Cole a chave em **Chave**. É o único lugar em que ela deve ser colada.
5. Em **Teto por mês**, use `1`, na moeda em que o provedor publica os preços.
6. Escolha o **Dado mais sensível que pode sair**. Para o teste, use o nível mais baixo.
7. Escolha **Cadastrar**.

### Liberar

1. Peça à pessoa com a função Produto que abra a conexão e use **Conferir termos do fornecedor**.
2. Use **Conferir chave**. A situação muda para "Verificada em", com a data.
3. Em **Liberar modelo**, escolha o modelo mais barato e marque os tipos de trabalho.
4. Confira os preços com a página do provedor e escolha **Liberar**.
5. Use **Conferir resposta** e confirme o custo.

### Perguntar

1. Use **Testar modelo** e escolha o modelo.
2. Em **Pergunta**, escreva `Diga bom dia em uma frase`. Em **Teto de saída, em tokens**, use `100`.
3. Escolha **Enviar pergunta**.

## Resultado esperado

- A resposta aparece aos poucos, com tempo, tokens e custo no fim.
- A conexão mostra **Pronta para agentes** e o gasto do mês.
- Os agentes passam a usar o modelo nos tipos de trabalho marcados.

## Se não der certo

| O que aparece | O que fazer |
|---|---|
| Recusada | Confira a chave no painel do provedor e cadastre outra |
| Sem saldo | Ponha crédito na conta do provedor |
| Fornecedor sem aprovação vigente | Falta outra pessoa aprovar os termos |
| O pedido passaria do teto | Aumente o teto ou escolha um modelo mais barato |
| O serviço de saída não está no ar | Rode `sh lab32 health` e suba o ambiente de novo |

Colou a chave em outro lugar por engano? Revogue-a no site do provedor e crie outra.

## Limpeza

Use **Revogar a chave** na conexão e apague a chave também no site do provedor.

## Usar mais de um provedor

Repita o cadastro com outro provedor. Para um agente usar sempre o mesmo modelo, escolha-o no passo **O que usa** do [cadastro do agente](../manuais/cadastros/agentes.md). Assim, em uma equipe, quem escreve e quem revisa podem usar modelos diferentes. Sem escolha, vale a [ordem da plataforma](../manuais/inteligencia/escolha.md#como-a-plataforma-escolhe-o-modelo-de-um-trabalho).

Todas as opções estão em [Conexões e modelos](../manuais/inteligencia/modelos.md).
