# 11 · Da regressão ao retorno

Você vai acompanhar uma mudança de IA inteira: caso de ouro, bloqueio, correção, sombra, canário, trace e volta.

## Antes de começar

- Portal da simulação aberto em http://127.0.0.1:4232 ([instalação](../manuais/01-instalacao-simulacao.md)).
- Use nomes novos a cada repetição. Os exemplos trazem o final `01`: troque por outro número.
- Terminal na raiz do laboratório.
- A sombra e o canário precisam de dezenas de respostas. Por isso o ensaio automático cria a massa, e você confere na tela.

## Passos

1. No terminal, rode:

   ```sh
   (. ./engine.sh && sh tests/suite.sh fluxoA117 fluxoD117)
   ```

   Ele registra tudo na simulação, com dados inventados.
2. **Casos de ouro.** Como Carla, abra **Avaliações de IA → Casos de ouro** e encontre a suíte `Regulado …`. Dois casos são críticos: um pede a resposta certa e outro pede "não sei".
3. **Bloqueio.** Como Rui, abra **Engenharia de prompts** e o cartão `Clínica …`. Use **Ver por que está bloqueada** na versão 2: ela respondeu com HTTP 200, mas sem fonte.
4. **Aprovação.** No mesmo cartão, a versão 3 traz a correção, a aprovação e a avaliação.
5. **Sombra e canário.** Como Davi, abra **Publicações → Mudanças de IA**. O cartão `clinica-…` mostra as amostras, o custo da sombra e os efeitos recusados.
6. **Trace.** Como Rui, abra **Observabilidade de IA**. Em uma resposta, clique em **Ver detalhes**, copie o campo Trace e cole em **Seguir uma história → Seguir**.
7. **Retorno.** Ainda em **Publicações**, o cartão está como "revertido". A versão 1 voltou.
8. **Canário de software.** Em **Publicações**, veja a versão `1.1.0`, interrompida por excesso de erros, e a linha **Retorno**, com o pacote anterior.

## Prova

| Pergunta | Onde está a resposta |
|---|---|
| Que versão respondeu? | Cartão do trace |
| Quem liberou? | Cartão do prompt |
| Por que a versão 2 não saiu? | **Ver por que está bloqueada** |
| Quanto custou? | Linha "Custo" do trace |
| O que voltou? | Estado "revertido" e **Retorno** |

## Fazer com o seu caso

1. Carla registra a suíte com os seus casos em JSON. Exporte uma existente em **Exportar para Promptfoo** para ver o formato.
2. Siga o [exercício 10](10-primeira-avaliacao.md) com essa suíte.
3. Com uso suficiente, avance em **Próximo estado**. Sem 50 amostras, o botão recusa.

## Limpeza

Nada fica ligado: o ensaio reverte a mudança e libera o fornecedor de teste. Os registros ficam no histórico.
