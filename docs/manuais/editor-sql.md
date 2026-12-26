# Editor SQL

- **Público:** quem escreve consultas
- **Menu:** Engenharia → Dados e SQL → aba Consultas
- **Situação:** real no laboratório, perfil de simulação. Executa em PostgreSQL 17 e SQLite; os demais dialetos têm validação estática

## Passos

1. Escolha o **Alias da execução**. O dialeto e os metadados autorizados vêm dele.
2. Escreva um único `SELECT`. Parâmetros usam dois-pontos, como `:minimo`.
3. Use **Formatar** e **Validar dialeto**. As abas **Código formatado**, **Documentação** e **Diagrama** não acessam o banco.
4. Em **Resultados**, preencha os parâmetros e clique em **Executar consulta**. Em **Plano estimado**, clique em **Estimar plano**.
5. Exporte em CSV, JSON ou XLSX.

## Conferir

O resultado informa linhas, tempo e se há mais páginas. Colunas mascaradas aparecem com asteriscos.

## Se algo falhar

| Sinal | O que fazer |
|---|---|
| Instrução recusada | Só leitura é aceita. DELETE, várias instruções, `pg_sleep` e `FOR UPDATE` são barrados. |
| Tempo esgotado | A consulta passou de 1 segundo. Filtre mais ou veja o plano. |
| Coluna negada | A conta de leitura não tem acesso a essa coluna. |

## Desativar e desfazer

**Cancelar execução** interrompe. O resultado some da memória em dez minutos.

Veja também: [biblioteca](biblioteca-sql.md)
