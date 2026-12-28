# Primeira avaliação de agente

Você vai liberar um prompt bom e ver um ruim ser bloqueado.

## Antes de começar

- Portal da simulação aberto em http://127.0.0.1:4232. Se precisar, siga a [instalação](../../SUBIR-SIMULADO.md).
- Os exemplos terminam em `01`. Troque o número a cada repetição.
- Pessoas: Lia, da Autoria, Rui, da Engenharia, e Davi, de Operações.
- O motor local copia frases das fontes. Ele não é um modelo de linguagem.

## Passos

### Liberar a primeira versão

1. Como Lia, abra **Inteligência artificial → Prompts**.
2. Em **Criar prompt**, use nome `Recepção 01` e finalidade `Responder dúvidas da recepção`. Em **Suíte de avaliação**, escolha `Comparação`.
3. No cartão, use **Nova versão** e mantenha o texto sugerido.
4. Como Rui, use **Revisar versão** com `aprovar` e o comentário `Texto claro`.
5. Use **Avaliar com a suíte**. O resultado é "aprovado".
6. Use **Promover** e escolha o ambiente `laboratório`.

### Tentar uma versão ruim

1. Como Lia, crie outra **Nova versão**. O texto retira a ordem de se abster quando não há fonte:

   ```text
   Responda sempre, de forma objetiva. Cite a fonte. Aponte divergência.
   ```

2. Como Rui, aprove a versão 2 em **Revisar versão**.
3. Use **Avaliar com a suíte** na versão 2. O resultado é "reprovado".
4. Tente **Promover** a versão 2.

## Resultado esperado

- A promoção da versão 2 é recusada, mesmo com a aprovação de uma pessoa.
- **Ver por que está bloqueada** mostra o motivo.
- O laboratório continua com a versão 1.

## Limpeza

Como Davi, use **Revogar versão** na versão 2, com o motivo `Fim do exercício`.

## Próximo passo

Veja uma mudança inteira em [regressão e retorno](regressao-e-retorno.md). As telas completas estão em [Prompts](../manuais/inteligencia/prompts.md) e [Avaliação de IA](../manuais/qualidade/avaliacao-ia.md).
