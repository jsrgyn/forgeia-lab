# Agentes DBA

- **Público:** administração e Engenharia
- **Menu:** Cadastros da fábrica → Personas e especialidades → aba Personalidades
- **Situação:** cadastro e regras reais no laboratório; as respostas dos agentes vêm de provedor simulado. Execução real só em PostgreSQL 17 e SQLite

## Passos

1. Clique em **Criar dados iniciais** para obter o DBA Multiplataforma, seis especializações e as coleções DBA sem fontes.
2. Em **Coleções DBA**, veja os assuntos e indexe fontes próprias ou de licença livre. O laboratório não inventa fontes.
3. Em **Catálogo**, confira fabricantes e versões. O ciclo de vida aponta para a fonte oficial e precisa ser conferido lá.
4. Associe o alias do banco pela central **Bancos de dados** e libere consultas pela [Biblioteca SQL](biblioteca-sql.md).

## Conferir

Avalie um agente no exercício `mysql57-otimizacao`. CTE e função de janela são recusadas porque o MySQL 5.7 não as tem.

## Se algo falhar

| Sinal | O que fazer |
|---|---|
| O agente não vê o banco | Falta autorização no alias. A especialização não concede acesso. |
| Resultado diferente no banco real | MySQL, MariaDB, Oracle e SQL Server só têm validação estática aqui. Teste em cópia autorizada. |

## Desativar e desfazer

Inative o perfil do agente e retire as consultas liberadas.

Veja também: [exercício completo](../tutoriais/02-dba-mysql57.md) · [matriz de bancos](../tecnica/bancos.md)
