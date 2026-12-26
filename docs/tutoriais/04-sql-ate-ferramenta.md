# 4 · SQL, da edição à ferramenta do agente

Você vai publicar uma consulta e liberá-la para um único agente.

## Antes de começar

- Portal da simulação aberto em http://127.0.0.1:4232 ([instalação](../manuais/01-instalacao-simulacao.md)).
- Use nomes novos a cada repetição. Os exemplos trazem o final `01`: troque por outro número.
- Perfis Ana e Rui.
- Um alias PostgreSQL. Se não houver, abra **Bancos de dados**, escolha PostgreSQL, informe `leitura-01` e clique em **Registrar perfil**.

## Passos

1. Como Ana, abra **Engenharia → Dados e SQL → aba Consultas** e escolha o alias.
2. Escreva `select id, demand, state from work_items where id > :minimo order by id`.
3. Clique em **Formatar** e em **Validar dialeto**.
4. Defina o tipo do parâmetro como inteiro. Preencha nome `Fila 01`, alias da consulta `fila-01`, descrição, objetivo e colunas `id, demand, state`. Mascare `demand`.
5. Clique em **Salvar versão e enviar à revisão**. Em **Resultados**, use `2` e clique em **Executar consulta**.
6. Troque para Rui e clique em **Aprovar e publicar consulta**.
7. Volte para Ana. Em **Autorizar ferramenta**, escolha o agente e clique em **Liberar ao agente**.

## Resultado esperado

A coluna `demand` aparece mascarada. A liberação mostra versão e hash. Uma tentativa com DELETE é recusada antes de chegar ao banco.

## Se não der certo

Se o agente não aparecer, falta autorização dele no alias em **Bancos de dados**.

## Limpeza

Clique em **Retirar** na liberação e em **Revogar consulta**.
