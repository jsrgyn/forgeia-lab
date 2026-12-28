# Dados e SQL

Guarda consultas revisadas, executa leitura em bancos autorizados e mostra o que uma mudança no ERP pode afetar.

Menu: **Engenharia → Dados e SQL**. Situação: a edição, a revisão e a análise de impacto são reais nos três ambientes. A execução depende da aba **Conexões de leitura**, que só existe na simulação. Nenhum banco externo é acessado.

## Quem pode

| Ação | Quem |
|---|---|
| Ver consultas | Perfis Administrador, Operador, Suporte e Auditor |
| Escrever e salvar consulta | Administrador e Operador |
| Aprovar consulta | Função Engenharia, QA ou Operações, por quem não escreveu |
| Liberar consulta a um agente e registrar banco | Administrador |
| Decidir plano de impacto | Função Engenharia, por quem não propôs |

## Consultas

### Escrever e salvar

1. Em **Alias da execução**, escolha o banco. Sem banco, fica **Sem conexão, só edição**.
2. Escolha **Dialeto** e escreva a consulta. Use parâmetros no formato `:nome`.
3. Clique em **Validar dialeto**. A validação não executa.
4. Preencha a ficha e use **Salvar versão e enviar à revisão**.
5. Outra pessoa abre a consulta e usa **Aprovar e publicar consulta**.

| Campo | Regra |
|---|---|
| **Alias da consulta (identificador)** | Nome usado pelo agente |
| **Colunas esperadas (vírgula)** | O resultado precisa trazer exatamente estas colunas |
| **Colunas mascaradas (vírgula)** | Os valores aparecem ocultos |
| **Usar no conhecimento dos agentes depois de aprovada** | Permite levar a consulta a uma base de conhecimento |

### Executar

1. Escolha um banco em **Alias da execução**.
2. Veja cinco linhas em **Amostra** ou até 200 em **Resultados**.
3. **Plano estimado** mostra o custo previsto sem ler os dados.
4. Use **Cancelar execução** se demorar.

### Entregar a um agente

1. Com a consulta aprovada, abra **Liberar a um agente** e escolha o agente.
2. O agente executa só a versão liberada. Outra versão exige outra liberação.
3. Para ensinar as consultas aos agentes, use **Levar consultas aprovadas ao conhecimento**.

O passo a passo com exemplo está em [Do SQL à ferramenta](../../tutoriais/sql-ate-ferramenta.md).

## Conexões de leitura

Disponível só na simulação.

1. Abra **Registrar banco** e use **Registrar perfil**.
2. Escolha **Motor** e **Nome de uso**. O endereço é fixo e não pode ser digitado.
3. Em **Agentes que podem consultar**, marque os agentes.
4. Clique em **Testar conexão** e em **Ver metadados**.
5. **Consultar amostra** traz até 20 linhas, com os valores mascarados.

Só PostgreSQL e SQLite executam. MySQL, MariaDB, Oracle e SQL Server têm só o contrato, sem servidor.

## Impacto no ERP

Analisa textos cadastrados. Não se conecta ao ERP nem roda SQL.

1. Use **Registrar artefato** para cada esquema, consulta, código, relatório ou tela. Em **Depende de, separado por vírgula**, ligue os itens.
2. Use **Analisar mudança de campo** e informe tabela, campo, tipo de mudança e valor.
3. Leia os impactos. Cada um é confirmado, provável ou sem prova.
4. Em **Registrar investigação**, outra pessoa resolve cada ponto sem prova.
5. A função Engenharia usa **Decidir plano**.

**Conferir com gabarito** compara a análise com uma lista que você já conhece.

## Resultado

- A consulta aprovada aparece em **Consultas guardadas**, com as versões.
- O plano de impacto liberado mostra os pontos conferidos e quem decidiu.

## Erros comuns

| Mensagem | Causa | O que fazer |
|---|---|---|
| `Somente SELECT ou WITH de leitura` | O comando grava ou altera | Reescreva como leitura |
| `Instruções múltiplas não são permitidas` | Há mais de um comando | Deixe uma instrução por consulta |
| `Colunas diferentes do contrato` | O resultado não bate com a ficha | Ajuste as colunas esperadas |
| `Alias ausente neste setor ou ambiente` | O banco não existe para o seu setor | Escolha outro ou peça o registro |
| `Campo inexistente no esquema registrado` | O esquema não tem o campo informado | Registre o esquema atual |
| `Investigue os pontos sem prova antes de liberar` | Falta investigação | Registre a investigação |

## Limites

- Cada pessoa executa até duas consultas ao mesmo tempo.
- O resultado fica 10 minutos na memória e depois some.
- Na homologação e na produção, a consulta pode ser escrita, validada e revisada, mas não executada.

## Veja também

- [Agentes](../cadastros/agentes.md)
- [Bases de conhecimento](../conhecimento/bases.md)
- [DBA com MySQL 5.7](../../tutoriais/dba-mysql57.md)
