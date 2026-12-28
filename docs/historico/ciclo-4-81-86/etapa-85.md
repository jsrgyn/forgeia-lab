# 85 · Biblioteca, editor e prévia SQL

Estado: validada localmente em 2026-12-24T21:22:08-03:00. Sem push.

## Entregue

- `apps/api/evo.py`: núcleo das etapas 85+ (eventos em admin_log por projeto e ambiente, revisão independente, recusa de texto com padrão de segredo, efeitos somente após a confirmação da transação, CSV e XLSX sem fórmulas). Sem migração.
- `apps/api/sqltext85.py`: analisador léxico próprio para sete dialetos. Formata, extrai parâmetros e recusa instruções múltiplas, comandos com efeito, funções fora da lista e relações fora dos metadados.
- `apps/api/sql85.py`, Administração → Biblioteca SQL: versões com concorrência por base, publicação por outra pessoa, execução por alias da central 48, liberação a agente com versão e hash fixados, indexação opcional no RAG sem resultados.
- `apps/web/SqlStudio.jsx`: abas, pastas, favoritos, recentes, metadados, sete modos, plano, exportação e histórico.
- `apps/web/Evo.jsx`: tela genérica usada pelas próximas etapas. Busca de módulo na Administração.
- `@codemirror/lang-sql` 6.10.0 e `@codemirror/lang-yaml` 6.1.2 (MIT), com integridade no lockfile.

## Verificação

```sh
sh tests/suite.sh sql85 databases48 profiles83 tela85.mjs tela83.mjs
```

Observado: abrir, formatar, validar e documentar não abriram conexão (conexão substituída por falha no teste e operações registradas na tela). Injeção em parâmetro inteiro recusada. DELETE, múltiplas instruções, `pg_sleep`, `FOR UPDATE` e CTE com escrita recusados. Coluna `responsible` negada pelo próprio PostgreSQL. Tempo limite de 1 s no PostgreSQL e cancelamento no SQLite. Colunas mascaradas não aceitam filtro. Mesmo contrato em dois aliases com linhas iguais. Agente usa só a versão liberada; nova versão exige nova liberação. As avaliações da 83 repetidas pela tela. Sem rolagem horizontal em quatro tamanhos.

## Cobertura por banco

| Dialeto | Situação |
|---|---|
| PostgreSQL 17, SQLite 3.46 | Execução comprovada |
| MySQL 5.7, MySQL 8, MariaDB, Oracle, SQL Server | Somente validação estática |

## Limites

O analisador é léxico, sem gramática completa: a proteção final é a conta `reader`, a transação somente leitura e o tempo limite. O plano é estimado, nunca ANALYZE. Resultados ficam em memória por dez minutos. Escrita não existe.

## Reversão

Reverter o commit. Os eventos da área permanecem no histórico e são ignorados.
