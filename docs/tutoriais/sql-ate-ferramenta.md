# SQL, da edição à ferramenta do agente

Você vai publicar uma consulta e liberá-la para um único agente.

## Antes de começar

- Portal da simulação aberto em http://127.0.0.1:4232. Se precisar, siga a [instalação](../../SUBIR-SIMULADO.md).
- Os exemplos terminam em `01`. Troque o número a cada repetição.
- Pessoas: Ana, que escreve, e Rui, que aprova.
- Um banco PostgreSQL registrado. A conexão de leitura existe só na simulação.

Se não houver banco registrado:

1. Abra **Engenharia → Dados e SQL → Conexões de leitura** e use **Registrar banco**.
2. Em **Motor**, escolha PostgreSQL. Em **Nome de uso**, escreva `leitura-01`.
3. Em **Agentes que podem consultar**, marque o agente que vai receber a consulta.
4. Clique em **Registrar perfil**.

## Passos

1. Como Ana, abra **Engenharia → Dados e SQL → Consultas**. Em **Alias da execução**, escolha o banco.
2. No editor, escreva:

   ```sql
   select id, demand, state from work_items where id > :minimo order by id
   ```

3. Clique em **Formatar** e em **Validar dialeto**.
4. Abra **Salvar consulta** e preencha:

   | Campo | Valor |
   |---|---|
   | **Nome** | `Fila 01` |
   | **Alias da consulta (identificador)** | `fila-01` |
   | **Descrição** e **Objetivo** | uma frase em cada |
   | Tipo de `:minimo` | inteiro |
   | **Colunas esperadas (vírgula)** | `id, demand, state` |
   | **Colunas mascaradas (vírgula)** | `demand` |

5. Clique em **Salvar versão e enviar à revisão**.
6. Escolha o modo **Resultados**, informe `2` no parâmetro e clique em **Executar consulta**.
7. Troque para Rui, abra a consulta e clique em **Aprovar e publicar consulta**.
8. Volte para Ana. Em **Liberar a um agente**, escolha quem recebe em **Liberar ao agente** e confirme.

## Resultado esperado

- A coluna `demand` aparece mascarada.
- A situação mostra qual agente pode usar qual versão e quem liberou.
- Uma consulta com `DELETE` é recusada antes de chegar ao banco. Teste com **Validar dialeto**.

## Se não der certo

Se o agente não aparecer, falta a autorização dele no banco. Confira em **Conexões de leitura**.

## Limpeza

1. Como Ana, use o botão que começa com `Retirar de`, ao lado do agente.
2. Como Rui, clique em **Revogar consulta**.

A tela completa está em [Dados e SQL](../manuais/engenharia/dados.md).
