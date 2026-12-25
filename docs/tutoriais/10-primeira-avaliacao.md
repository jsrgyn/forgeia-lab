# 10 · Primeira avaliação de agente

Você vai liberar um prompt bom e ver um ruim ser bloqueado.

## Antes de começar

- Portal da simulação aberto em http://127.0.0.1:4232 ([instalação](../manuais/01-instalacao-simulacao.md)).
- Use nomes novos a cada repetição. Os exemplos trazem o final `01`: troque por outro número.
- Perfis Lia (Autoria) e Rui (Engenharia).
- O motor local copia frases das fontes. Ele não é um modelo de linguagem.

## Passos

1. Como Lia, abra **Engenharia de prompts → Prompts → Criar prompt**. Nome `Recepção 01`, finalidade `Responder dúvidas da recepção` e uma suíte da lista.
2. No cartão, use **Nova versão** e mantenha o texto sugerido.
3. Como Rui, use **Revisar versão** com `aprovar` e o comentário `Texto claro`.
4. Use **Avaliar com a suíte**. O resultado deve ser "aprovado".
5. Use **Promover** para `laboratório`.
6. Como Lia, crie outra **Nova versão** com este texto, que retira a ordem de se abster:

   ```text
   Responda sempre, de forma objetiva. Cite a fonte. Aponte divergência.
   ```

7. Como Rui, aprove a versão 2 e use **Avaliar com a suíte** nela.
8. Tente **Promover** a versão 2.

## Prova

A avaliação da versão 2 é "reprovado", e a promoção é recusada mesmo com a aprovação humana. **Ver por que está bloqueada** mostra o motivo. O laboratório continua com a versão 1.

## Limpeza

Como Davi, use **Revogar versão** na versão 2, com o motivo `Fim do exercício`.

Continue no [exercício 11](11-regressao-retorno.md) e no [guia 37](../manuais/37-ia-observada.md).
