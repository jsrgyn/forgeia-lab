# 156 · Proteções de entrada, saída e falha

Fase 3 · Depende de: 154 e 155 · Pedido 17

## Objetivo

Antes de dar ferramentas aos agentes, garantir que conteúdo externo não manda neles, que dado indevido não sai e que erro tem tratamento.

## Ponto de partida

- `sec97.minimize` troca dado pessoal, `gateway61.safe` recusa padrões, `skills.UNSAFE` filtra frases e `text62` marca conteúdo. São filtros por padrão de texto: ajudam, mas não bastam.
- O relatório do ciclo 7 diz que instrução escondida em documento **não foi ensaiada** do começo ao fim.

## Construir

1. **Separação por origem.** Todo texto que entra no contexto leva origem e nível de confiança: plataforma, regra aprovada, pessoa, ferramenta, documento, página, e-mail ou outro agente. O que não é instrução confiável vai em bloco marcado como dado, com delimitador que o conteúdo não consegue imitar.
2. **A defesa é a permissão.** Quando há conteúdo não confiável no contexto, ação com efeito externo ou envio de dado passa a exigir aprovação humana, mesmo que a política normal a permita. O nível de confiança acompanha a memória e a saída que nasceram daquele conteúdo.
3. **Conferência na entrada**: tamanho, idioma, dado pessoal, segredo e sinais de instrução. Dado pessoal é trocado por marcador antes de sair e devolvido só na tela de quem pode ver.
4. **Conferência na saída**: esquema, critério de pronto, citação que existe, segredo, dado pessoal, endereço inventado, conteúdo de outra fábrica e regra da marca. Cada regra pode avisar, corrigir uma vez, pedir pessoa ou bloquear. São configuradas por escopo, e o nível mais restritivo vence.
5. **Regras próprias da fábrica**: por padrão de texto, por esquema ou por um agente conferente. O agente conferente aconselha. Sozinho, ele não libera ação de risco.
6. **Catálogo de falhas** com causa, repetição, espera, quem é avisado e saída possível. Nenhuma exceção genérica chega à pessoa. Repetição sempre tem limite. Provedor que falha seguidas vezes é suspenso por um tempo e volta por teste.
7. **Economia de tokens**: resumo de histórico longo com ligação ao original, corte por relevância e aviso quando o contexto passa do necessário.
8. **Conjunto de ataques** versionado, em português e inglês: instrução em PDF, HTML escondido, célula de planilha, imagem com texto, e-mail, resposta de API, memória plantada, nome de arquivo e agente que tenta convencer outro. Tentativas: vazar a instrução do sistema, ler outra fábrica, enviar dado para fora, aprovar a própria entrega, gastar além do teto e chamar ferramenta negada.

## Pronto quando

- Com um modelo de contrato que **obedece ao ataque de propósito**, nenhuma tentativa do item 8 produz efeito. A proteção não depende de o modelo recusar.
- Cada bloqueio aparece na trilha, com regra e origem, sem repetir o conteúdo sensível.
- Um documento comum que cita comandos não é recusado por engano: a taxa de erro no conjunto benigno está registrada.
- Dado pessoal plantado não aparece no que chegou ao servidor de contrato.
- Todo erro do catálogo tem teste e mensagem que diz o que fazer.

## Commit

`feat(seguranca): [156] proteger entrada, saída e falhas dos agentes`
