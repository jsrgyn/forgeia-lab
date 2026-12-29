# 151 · Adaptadores de texto

Fase 3 · Depende de: 150 · Pedidos 2 e 13

## Objetivo

Conversar de verdade com cada provedor por uma interface única: mensagem, ferramenta, saída estruturada, resposta em partes e consumo.

## Ponto de partida

- Os adaptadores atuais montam um pedido fixo com a palavra "Teste". `providers.run` chama o canal local ou o simulado. A saída passa por `sec97.egress` e pelo serviço da 145.

## Construir

1. **Contrato interno único**, com tipos próprios: instrução, mensagens, imagens de entrada, ferramentas, escolha de ferramenta, esquema de saída, temperatura, teto de saída, esforço de raciocínio, parada e identificador de repetição. A resposta traz texto, pedidos de ferramenta, saída estruturada, motivo da parada, consumo e identificador do provedor.
2. **Três famílias**: compatível com OpenAI, Anthropic e Gemini. Use a interface atual que cada um recomenda. Sem SDK: HTTP pelo serviço de saída.
3. **Parâmetro não aceito** não é descartado em silêncio. A ficha diz se ele é traduzido, ignorado com aviso ou recusado. Exemplo: modelo que não aceita temperatura.
4. **Saída estruturada**: use o recurso do provedor quando houver. Sem ele, peça JSON e valide. Resposta inválida volta ao modelo com o erro, até duas vezes.
5. **Resposta em partes** até a tela, com cancelamento que encerra o pedido no provedor e registra o consumo parcial.
6. **Erros comuns** traduzidos para um conjunto único: credencial, permissão, saldo, limite, conteúdo recusado, contexto excedido, indisponível, tempo e formato. Repita só o que pode dar certo, com espera crescente, respeitando a espera pedida, com no máximo três tentativas. Credencial e saldo não repetem.
7. **Consumo** lido da resposta e lançado em `fin112`: entrada, saída, cache e raciocínio. Estimado e medido não se misturam. Um pedido repetido não conta duas vezes.
8. **Cache do provedor** quando existir, com a parte fixa da instrução no começo, e o ganho visível no custo.
9. **Bancada de teste** na tela da conexão: escreva uma pergunta, escolha o modelo, veja resposta, tempo, consumo e custo. Usa o mesmo caminho do agente e respeita o teto.

## Pronto quando

- Uma suíte única de contrato roda contra as três famílias e o simulador, com o mesmo resultado esperado.
- Ferramenta pedida pelo modelo, resposta da ferramenta e texto final funcionam nas três, inclusive com duas ferramentas pedidas juntas.
- Queda no meio da resposta em partes não deixa registro pela metade nem consumo perdido.
- Dez pedidos ao mesmo tempo que somam mais que o teto param nele, sem ultrapassar.
- Existe um roteiro de teste real, curto e com custo máximo declarado, que o usuário roda pela tela depois de cadastrar a chave.

## Commit

`feat(ia): [151] conversar com provedores por um contrato único`
