# 12 · Traces com OpenTelemetry, Langfuse, Phoenix e LangSmith

Você vai cadastrar os quatro destinos, testar com dado inventado e desligar tudo.

## Antes de começar

- Portal da simulação aberto em http://127.0.0.1:4232 ([instalação](../manuais/01-instalacao-simulacao.md)).
- Use nomes novos a cada repetição. Os exemplos trazem o final `01`: troque por outro número.
- Perfis Davi (Operações) e Rui.
- Nenhum dado sai da máquina. Os quatro destinos apontam para o coletor local.

## Passos

1. Como Davi, abra **Observabilidade de IA → Conectores e política**.
2. Em **Coletor de ensaio**, escolha `disponível`.
3. Em **Cadastrar destino**, crie um para cada tipo:

   | Nome | Tipo | Endereço | Região | Usos enviados |
   |---|---|---|---|---|
   | `OTel 01` | OTLP | `coletor local` | `local` | ensaio |
   | `Langfuse 01` | Langfuse | `coletor local` | `local` | ensaio |
   | `Phoenix 01` | Arize Phoenix | `coletor local` | `local` | ensaio |
   | `LangSmith 01` | LangSmith | `coletor local` | `local` | ensaio |

4. Em cada cartão, clique em **Testar com dado sintético** e depois em **Ativar**.
5. Como Rui, use **Traces → Fazer pergunta de ensaio** com `Qual o prazo de troca?`.
6. Como Davi, confira a fila e a saúde de cada destino.
7. Em **Coletor de ensaio**, escolha `indisponível` e faça outra pergunta. A resposta chega mesmo assim. Volte para `disponível`.

## Prova

Os cartões mostram "Ativo" e a fila esvazia. O que é enviado tem nomes, tempos e contagens. Não tem a pergunta nem a resposta.

## Limpeza

Clique em **Desativar** nos quatro destinos.

## Para usar um destino real

Revise o fornecedor primeiro ([exercício 15](15-fornecedor-auditoria.md)) e guarde a chave no cofre. Informações conferidas nas páginas oficiais em 25/12/2026:

| Destino | Endereço documentado | Credencial documentada | Alternativa local |
|---|---|---|---|
| OpenTelemetry | `/v1/traces` do seu coletor | a do seu coletor | OpenTelemetry Collector |
| [Langfuse](https://langfuse.com/integrations/native/opentelemetry) | `/api/public/otel/v1/traces` | `Authorization`, mais o cabeçalho `langfuse-project-id` | instalação própria |
| [Phoenix](https://arize.com/docs/phoenix) | não confirmado na página consultada | não confirmado | instalação própria |
| [LangSmith](https://docs.langchain.com/langsmith/trace-with-opentelemetry) | `/otel/v1/traces` | `x-api-key` | instalação própria, com licença |

Três cuidados:

- O adaptador do Langfuse não envia `langfuse-project-id`. A página do LangSmith também cita cabeçalhos de identificação do agente que o ForgeIA não envia. Teste na sua conta e ajuste antes de usar.
- A convenção de IA generativa do OpenTelemetry [mudou de repositório](https://opentelemetry.io/docs/specs/semconv/gen-ai/). Os nomes dos campos ainda podem mudar.
- Os planos na nuvem têm custo e guardam dados fora do país, conforme a região. Isso passa por revisão de privacidade.
