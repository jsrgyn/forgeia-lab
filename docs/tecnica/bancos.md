# Bancos e dialetos

A Biblioteca SQL aceita consultas de leitura. A coluna Execução diz onde a consulta roda de fato.

| Dialeto | Execução | Plano | Validação |
|---|---|---|---|
| PostgreSQL | no banco de exemplo `data48`, só na simulação | estimado, sem executar a consulta | léxica |
| SQLite | em arquivo de exemplo aberto só para leitura, na simulação | estimado | léxica |
| MySQL 5.7 e 8, MariaDB | indisponível: não há servidor nem driver | não | léxica, com recursos por versão |
| Oracle, SQL Server | indisponível: não há servidor nem driver | não | léxica |

A validação léxica lê o texto da consulta. Ela não prova que a consulta funciona no banco de destino.

## Barreiras contra escrita

1. O analisador aceita uma única instrução de leitura e recusa função fora da lista.
2. No PostgreSQL, a conta `reader` só enxerga objetos autorizados. No SQLite, a conexão recusa escrita.
3. No PostgreSQL, a transação é somente leitura e tem limite de 1 segundo.
4. Os parâmetros seguem separados do texto.

O analisador não substitui as barreiras da conta e da transação.

O resultado de uma consulta fica na memória da API por dez minutos. Ele não vai para o diário.

Uso pela tela: [Dados e SQL](../manuais/engenharia/dados.md).
