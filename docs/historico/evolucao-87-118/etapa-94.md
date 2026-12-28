# 94 · Editor visual e YAML de pipelines

- Estado: validada localmente em 2026-12-24T22:52:24-03:00. Envio pendente.
- Menu: Administração → Pipelines.

## Entregue

- `apps/api/pipe94.py`: esquema versão 1 com parâmetros, limites, segredos por referência, cobertura, matriz, condição e dependências.
- O YAML é lido no contêiner isolado e tratado como dado. Nenhum comando do arquivo é executado.
- O diagrama e o YAML editam a mesma representação. Matriz e segredos são mantidos quando a edição é visual.
- Campo desconhecido, âncora, tag e chave repetida são recusados. Se houver comentários, o diagrama fica bloqueado até a normalização explícita.
- Histórico, comparação, restauração, simulação e três modelos.
- Publicação por outra pessoa. Reduzir a cobertura exige a Qualidade.

## Regras que o arquivo não contorna

- Todo pacote depende de testes, cobertura, qualidade e regressão de IA.
- Etapas de controle não aceitam condição. Uma condição faria o controle ser pulado em parte dos eventos.
- Publicação depende de aprovação. Código de PR não recebe segredo.

## Verificação

```sh
sh tests/suite.sh pipe94 tela94.mjs
```

Observado: YAML → diagrama → YAML devolveu texto idêntico. Treze variações inválidas foram recusadas. Um PR com 87,5% ficou bloqueado pelo mínimo de 90%, com a linha não coberta.

## Limites

O executor tem uma versão de Python. Outras versões da matriz aparecem como indisponíveis e bloqueiam o pacote.

## Reversão

Reverter o commit. Sem pipeline publicado, vale a sequência padrão completa.
