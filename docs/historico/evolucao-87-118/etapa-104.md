# 104 · Engenharia de prompts

- Estado: validada localmente em 2026-12-25T05:49:42-03:00. Envio pendente.
- Menu: Administração → Engenharia de prompts.

## Entregue

- `apps/api/prompt104.py`: prompts por escopo, versões, variáveis tipadas, exemplos, comparação de textos e limite de contexto por modelo.
- Uma variável nunca controla permissão, ferramenta ou escopo. O valor entra delimitado, como dado.
- Promoção entre laboratório, homologação e produção, com retorno e revogação.
- Teste cego entre duas versões, com perguntas e fontes iguais.
- O bloqueio fica na função de promoção. Tela, API, MCP e pipeline passam por ela.

## Verificação

```sh
sh tests/suite.sh aval105 prompt104 tela104.mjs
```

Observado: uma versão já aprovada por pessoa ficou bloqueada enquanto a avaliação era de outro modelo ou de outro texto. A versão pior foi reprovada caso a caso. A saída fora do formato foi recusada. A sessão aberta manteve sua versão, e só a revogação crítica a trocou. A mudança da suíte invalidou somente as aprovações que dependiam dela.

## Limites

- A avaliação usa o motor local da etapa 103, que não é um modelo de linguagem.
- Uma avaliação feita em provedor simulado não promove.

## Reversão

Volte a versão no ambiente e reverta o commit.
