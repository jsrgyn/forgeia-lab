# Tutoriais

Exercícios completos, com dados inventados. Cada um diz o que preparar, os passos, o resultado esperado e a limpeza.

Precisa só saber o que uma tela faz? Use os [manuais](../manuais/README.md).

## Comece aqui

| Tutorial | Ambiente | Você termina com |
|---|---|---|
| [Do convite à primeira entrega](do-convite-a-primeira-entrega.md) | Homologação vazia | Uma fábrica montada e uma entrega aprovada |

Este tutorial exige pessoas nas cinco funções do processo, porque quem escreve não aprova.

## Agentes em equipe

Rodam na simulação, sem custo. Faça a equipe antes do fluxo.

| Tutorial | Você termina com |
|---|---|
| [Primeira equipe](primeira-equipe.md) | Uma equipe testada, ativa e com uma entrega aprovada |
| [Primeiro fluxo com aprovação](primeiro-fluxo.md) | Um fluxo que só chama uma pessoa quando precisa |

## Modelos de IA de verdade

Rodam na homologação, com a sua conta ou o seu computador. Foram escritos a partir das telas e ainda não foram percorridos com um serviço real.

| Tutorial | Custa | Você termina com |
|---|---|---|
| [Primeira conexão com um provedor](primeira-conexao.md) | Centavos, na sua conta | Um modelo pronto para os agentes, com teto |
| [Modelo neste Mac](modelo-neste-mac.md) | Nada | Um modelo local pronto para os agentes |
| [Primeira imagem com IA](primeira-imagem.md) | O preço de uma imagem | Uma imagem aprovada por outra pessoa |

## Os outros usam a simulação

A simulação já vem com exemplos. Você troca de pessoa em uma lista, sem senha. Instale em [simulação](../../SUBIR-SIMULADO.md) e abra http://127.0.0.1:4232.

### Conhecimento

Faça a primeira resposta antes das outras. O Markdown e o diagnóstico usam a base dela. A transferência usa o documento do Markdown. O DBA e o SQL são independentes.

| Tutorial | Você termina com |
|---|---|
| [Primeira resposta com fonte](primeira-resposta-com-fonte.md) | Uma base que responde citando a origem |
| [Markdown até a recuperação](markdown-ate-recuperacao.md) | Um documento revisado e citado |
| [Diagnóstico sem resultado](diagnostico-sem-resultado.md) | Três causas reconhecidas |
| [Transferência entre fábricas](transferencia-entre-fabricas.md) | Um documento levado a outra fábrica |
| [DBA de MySQL 5.7](dba-mysql57.md) | Dois especialistas avaliados |
| [SQL até a ferramenta](sql-ate-ferramenta.md) | Uma consulta liberada a um agente |

### Trabalho e entrega

| Tutorial | Você termina com |
|---|---|
| [Primeiro projeto](primeiro-projeto.md) | Um plano com quadro, cronograma e arquivo do Project |
| [Primeiro pipeline](primeiro-pipeline.md) | Um PR testado e um pacote aprovado |
| [Primeiro atendimento com GLPI](primeiro-atendimento-glpi.md) | Um chamado recebido, resolvido e respondido |
| [Primeiro relatório com painel](primeiro-relatorio.md) | Um PDF e um painel de TV |
| [Escolher hospedagem](escolher-hospedagem.md) | Uma recomendação justificada |

### Inteligência artificial

Faça a primeira avaliação antes da regressão.

| Tutorial | Você termina com |
|---|---|
| [Primeira avaliação](primeira-avaliacao.md) | Um prompt liberado e outro bloqueado |
| [Regressão e retorno](regressao-e-retorno.md) | A história completa de uma mudança de IA |
| [OpenTelemetry e outros destinos](opentelemetry.md) | Rastros em quatro destinos de teste |
| [Ragas e Promptfoo](ragas-promptfoo.md) | Casos exportados |
| [Orçamento e cache](orcamento-e-cache.md) | Uma chamada barrada antes do gasto |
| [Fornecedor e auditoria](fornecedor-e-auditoria.md) | Um fornecedor revisado e uma pergunta retida |

## Conferência automática

Com a simulação no ar, este comando percorre pela tela os tutoriais de trabalho, entrega e inteligência artificial:

```sh
node tests/tutoriais118.mjs
```

O tutorial de regressão depende do ensaio que ele mesmo descreve. Rode o ensaio antes.
