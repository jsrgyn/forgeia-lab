# Da regressão ao retorno

Você vai acompanhar uma mudança de IA inteira: caso de ouro, bloqueio, correção, sombra, canário, rastro e volta.

| Termo | O que é |
|---|---|
| Caso de ouro | Pergunta com resposta conhecida, usada para medir |
| Sombra | A versão candidata responde em paralelo, sem efeito |
| Canário | A versão candidata atende uma parte pequena do uso |
| Retorno | A versão anterior volta a valer |

## Antes de começar

- Portal da simulação aberto em http://127.0.0.1:4232. Se precisar, siga a [instalação](../../SUBIR-SIMULADO.md).
- Os exemplos terminam em `01`. Troque o número a cada repetição.
- Terminal na raiz do laboratório.
- Pessoas: Carla, Rui e Davi.
- A sombra e o canário precisam de muitas respostas. Um ensaio automático cria a massa, e você confere na tela.

## Passos

1. No terminal, rode o ensaio. Ele registra tudo na simulação, com dados inventados:

   ```sh
   (. ./engine.sh && sh tests/suite.sh fluxoA117 fluxoD117)
   ```

2. Casos de ouro: como Carla, abra **Qualidade → Avaliação de IA**. Em **Casos de ouro**, encontre a suíte que começa com `Regulado`.
3. Bloqueio: como Rui, abra **Inteligência artificial → Prompts** e o cartão que começa com `Clínica`. Use **Ver por que está bloqueada** na versão 2.
4. Correção: no mesmo cartão, a versão 3 traz a correção, a aprovação e a avaliação.
5. Sombra e canário: como Davi, abra **Engenharia → Integração e entrega → Publicações**. Em **Mudanças de IA**, o cartão que começa com `clinica-` mostra as amostras, o custo da sombra e os efeitos recusados.
6. Rastro: como Rui, abra **Acompanhar → Rastros de IA**. Em uma resposta, clique em **Ver detalhes** e copie o identificador do trace. Cole em **Seguir uma história → Seguir**.
7. Retorno da IA: em **Publicações**, o cartão está como "revertido". A versão anterior voltou a valer.
8. Retorno do software: ainda em **Publicações**, veja a versão `1.1.0`. A linha que começa com `Retorno` traz o pacote anterior.

## Resultado esperado

| Pergunta | Onde está a resposta |
|---|---|
| Que versão respondeu? | Detalhes do rastro |
| Quem liberou? | Cartão do prompt |
| Por que a versão 2 não saiu? | **Ver por que está bloqueada** |
| Quanto custou? | Detalhes do rastro |
| O que voltou? | Cartões em **Publicações** |

## Fazer com o seu caso

1. Como Carla, registre a suíte com os seus casos em JSON, em **Registrar suíte**.
2. Siga a [primeira avaliação](primeira-avaliacao.md) com essa suíte.
3. Com uso suficiente, Davi avança em **Próximo estado**. Sem amostra, o botão recusa.

## Limpeza

O ensaio reverte a mudança no fim. Os registros ficam no histórico.

A tela completa das publicações está em [Integração e entrega](../manuais/engenharia/entrega.md).
