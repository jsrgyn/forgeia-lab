# Primeiro fluxo com aprovação

Você vai publicar um fluxo que calcula o total de um pedido e pede aprovação só quando ele passa de 500.

## Antes de começar

- Portal da simulação aberto em http://127.0.0.1:4232. Se precisar, siga a [instalação](../../SUBIR-SIMULADO.md).
- Pessoas: Ana, que administra a Aurora, e Davi, de Operações. Quem começa o fluxo não aprova.
- Este fluxo não usa modelo de IA. Ele faz uma conta e segue uma regra.

## Passos

### Publicar

1. Como Ana, abra **Processos e projetos → Modelos de processo**. A aba **Fluxos** já vem aberta.
2. Nos atalhos do topo, vá para **Novo fluxo**. Abra **Usar o exemplo pronto** e clique no botão de mesmo nome. O cartão `Pedido com valor` aparece como Rascunho.
3. Escolha **Abrir o desenho** e siga o caminho com os olhos: calcular o total, decidir se passa de 500, aprovar a compra, fim.
4. Em **Casos**, veja os três casos guardados: compra pequena, grande aprovada e grande recusada.
5. Escolha **Conferir**. A tela responde "3 de 3 caso(s) passaram".
6. Escolha **Publicar** e confirme. O cartão passa a Em uso.

### Um pedido pequeno

1. No cartão, abra **Começar**.
2. Os campos já vêm com um exemplo. Troque **O que está sendo pedido** por `Uma cadeira`, **Quantidade** por `1` e **Preço de cada um** por `80`.
3. Clique no botão **Começar**. O quadro **Resultado** mostra o código da corrida, que começa com FL.
4. Nos atalhos do topo, vá para **Corridas** e use **Atualizar módulo**, no topo. A corrida aparece como Concluída, sem pedir nada a ninguém.

### Um pedido grande

1. Abra **Começar** de novo. Escreva `Dez cadeiras`, `10` e `80`. Anote o código.
2. Em **Corridas**, use **Atualizar módulo**. O total é 800, e a etapa **Aprovar a compra** mostra "Espera uma pessoa". O título da corrida continua como Executando.
3. Na faixa da simulação, no topo, troque Ana por Davi. Abra **Meu trabalho → Minhas atividades**.
4. Busque o código, abra o item na lista e confira o pedido e o total.
5. Escolha **Aprovar** e depois **Confirmar · Aprovar**.
6. Volte para Ana, abra **Modelos de processo** e use **Ver a história** na corrida.

## Resultado esperado

- As duas corridas aparecem como Concluída.
- Na segunda, a história mostra `Passa de 500?: sim`, com o total de 800, e que Davi aprovou.

## O arquivo deste fluxo

A aba **Arquivo**, no desenho, mostra o mesmo fluxo em texto. A decisão é esta condição:

```text
total > 500
```

Mudar o desenho ou o arquivo cria outra versão. As corridas que já começaram seguem na versão antiga.

## Se não der certo

| O que aparece | O que fazer |
|---|---|
| **Falta acertar** | Escolha a etapa indicada e corrija |
| Você não consegue aprovar | Foi você quem começou. Troque de pessoa |
| A publicação foi recusada | Um caso não passou. Abra **Casos** e veja qual |

## Limpeza

Use **Pausar fluxo** no cartão. O histórico fica.

## Próximo passo

Use **Levar uma equipe para um fluxo** com a equipe do tutorial [Primeira equipe](primeira-equipe.md). Todos os tipos de etapa estão em [Modelos de processo](../manuais/processos/modelos.md#aba-fluxos).
