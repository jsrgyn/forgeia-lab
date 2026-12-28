# 109 · Análise de impacto no ERP

- Estado: validada localmente em 2026-12-25T06:01:39-03:00.
- Menu: Administração → Impacto no ERP.

## Entregue

- `apps/api/impact109.py`: registro, como texto, de metamodelo, esquema MySQL, consultas, código, Helps, relatórios, exportações, APIs, telas, testes e manuais.
- Os artefatos viram nós e relações no grafo da 108.
- Cada consumidor traz alcance, caminho, evidência, efeito e ação sugerida. A ordem de preferência é configuração, extensão e código específico.
- O impacto é confirmado, provável ou desconhecido. SQL dinâmico, dependência não registrada e falta de teste ou manual entram como pontos sem prova.
- Proposta com texto de migração, cuidados, retorno, testes e documentos.
- A liberação exige outra pessoa, todos os pontos investigados, gabarito sem ausentes e artefatos iguais aos analisados.

## Verificação

```sh
sh tests/suite.sh impact109 graph108 tela109.mjs
```

Observado: ampliar um nome de 120 para 200 apontou limite fixo no Help e na exportação, e limite de 60 no relatório. O gabarito achou uma dependência que não tinha sido registrada, e a liberação ficou bloqueada até ela ser incluída e a análise ser refeita.

O teste revelou um erro, já corrigido: uma citação fraca escondia um caminho indireto provado. Agora o caminho provado prevalece.

## Limites

- Nenhum ERP foi acessado e nenhuma consulta encontrada é executada.
- O leitor de esquema cobre `CREATE TABLE` do MySQL. Views, procedures e `ALTER TABLE` não são lidos.
- A busca é textual. Um campo com nome comum pode gerar um impacto provável que não existe.
- O tamanho do índice é estimado com quatro bytes por caractere.

## Reversão

Reverta o commit. Nenhum banco externo é alterado.
