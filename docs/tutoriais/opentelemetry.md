# Rastros com OpenTelemetry, Langfuse, Phoenix e LangSmith

Você vai cadastrar quatro destinos, testar com dado inventado e desligar tudo.

## Antes de começar

- Portal da simulação aberto em http://127.0.0.1:4232. Se precisar, siga a [instalação](../../SUBIR-SIMULADO.md).
- Os exemplos terminam em `01`. Troque o número a cada repetição.
- Pessoas: Davi, de Operações, e Rui.
- Os quatro destinos apontam para um coletor local de ensaio, disponível só na simulação. Nenhum dado sai da máquina.

## Passos

1. Como Davi, abra **Acompanhar → Rastros de IA** e a seção **Conectores e política**.
2. Em **Coletor de ensaio**, escolha `disponível`.
3. Em **Cadastrar destino**, crie um para cada linha. Em todos, use o endereço `coletor local`, a região `local` e o uso `ensaio`.

   | Nome | Tipo |
   |---|---|
   | `OTel 01` | OTLP |
   | `Langfuse 01` | Langfuse |
   | `Phoenix 01` | Arize Phoenix |
   | `LangSmith 01` | LangSmith |

4. Em cada cartão, clique em **Testar com dado sintético** e depois em **Ativar**.
5. Como Rui, em **Traces → Fazer pergunta de ensaio**, pergunte `Qual o prazo de troca?`.
6. Como Davi, confira a situação de cada destino.
7. Em **Coletor de ensaio**, escolha `indisponível` e faça outra pergunta. A resposta chega mesmo assim.
8. Volte o coletor para `disponível`.

## Resultado esperado

- Os quatro cartões mostram "Ativo".
- A falha do destino não derruba a resposta.
- O texto da pergunta não é gravado no rastro.

## Limpeza

Como Davi, clique em **Desativar** nos quatro destinos.

## Usar um destino real

Este laboratório não testou nenhum serviço externo. Antes de ligar um:

1. Aprove o fornecedor, como em [fornecedor e auditoria](fornecedor-e-auditoria.md).
2. Guarde a chave no cofre e informe só a referência.
3. Confira o endereço e os cabeçalhos na página oficial.
4. Comece com dado inventado.

O que o ForgeIA envia para cada tipo:

| Tipo | Caminho | Cabeçalho da credencial | Página oficial |
|---|---|---|---|
| OTLP | `/v1/traces` | `Authorization` | [OpenTelemetry](https://opentelemetry.io/docs/) |
| Langfuse | `/api/public/otel/v1/traces` | `Authorization` | [Langfuse](https://langfuse.com/integrations/native/opentelemetry) |
| Arize Phoenix | `/v1/traces` | `Authorization` | [Phoenix](https://arize.com/docs/phoenix) |
| LangSmith | `/otel/v1/traces` | `x-api-key` | [LangSmith](https://docs.langchain.com/langsmith/trace-with-opentelemetry) |

Se o serviço exigir outro cabeçalho, o envio pode ser recusado. Um serviço na nuvem também pode ter custo e guardar dados em outro país.

A tela completa está em [Rastros de IA](../manuais/acompanhar/rastros.md).
