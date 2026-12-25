# Bancos e dialetos

| Dialeto | Driver | Execução | Plano | Validação |
|---|---|---|---|---|
| PostgreSQL 17 | psycopg | comprovada em `data48` | estimado, sem ANALYZE | léxica |
| SQLite 3.46 | sqlite3 | comprovada em memória | estimado | léxica |
| MySQL 5.7 e 8, MariaDB | nenhum | não há servidor no laboratório | não | léxica, com recursos por versão |
| Oracle, SQL Server | nenhum | não há servidor no laboratório | não | léxica |

## Barreiras contra escrita

1. O analisador aceita uma única instrução de leitura e recusa funções fora da lista.
2. A conta `reader` só enxerga objetos autorizados.
3. A transação é somente leitura e tem limite de 1 segundo.
4. Parâmetros são enviados separados do texto.

O analisador é léxico e não substitui as barreiras 2 e 3.
