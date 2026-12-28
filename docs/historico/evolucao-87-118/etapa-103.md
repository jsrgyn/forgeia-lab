# 103 · Observabilidade de IA e de serviço

- Estado: validada localmente em 2026-12-24T23:28:47-03:00. Envio pendente.
- Menu: Administração → Observabilidade de IA.

## Entregue

- `apps/api/obs103.py`: um registro por requisição, cascata de passos, custo por tarifa versionada, avaliação por ID, objetivos, orçamento de erro e alertas.
- `apps/api/motor103.py`: motor local que extrai frases das fontes autorizadas. O texto do prompt muda o comportamento.
- `apps/api/coletor103.py`: coletor OTLP de contrato, só em loopback e só na simulação.
- Destinos opcionais OTLP, Langfuse, Arize Phoenix e LangSmith, com fila limitada, saúde e botão para desativar.
- O contexto do pedido acompanha a fila da integração contínua e do gateway.
- Busca que parte de trace, demanda, commit, versão ou chamado e chega ao incidente.

## Verificação

```sh
sh tests/suite.sh obs103 ci93 gateway61 tela103.mjs
```

Observado: uma resposta com duas fontes e uma tentativa repetida foi reconstruída. O custo somou cada chamada uma vez. Uma resposta errada com HTTP 200 foi identificada pela avaliação, sem alterar o registro. Com 100 requisições, 3 falhas e meta de 99%, o orçamento consumido foi 300%. O alerta abriu uma vez e se recuperou. Com o coletor fora do ar, as respostas continuaram. Se o registro mínimo falha, a operação falha.

## Limites

- O motor local não é um modelo de linguagem. Os tokens são estimados.
- Nenhum provedor de traces externo foi acessado. As convenções GenAI do OpenTelemetry ainda estão em desenvolvimento.
- O cabeçalho de autenticação do Phoenix não foi confirmado na documentação.
- O prazo de retenção esconde os passos antigos. A remoção física não ocorre, porque o diário só aceita acréscimos. Os passos não contêm texto.

## Reversão

Desative os destinos e reverta o commit. A integração contínua volta a gerar traces próprios.
