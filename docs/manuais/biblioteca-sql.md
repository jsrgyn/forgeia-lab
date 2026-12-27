# Biblioteca SQL e ferramentas para agentes

- **Público:** autoria, Engenharia e administração
- **Menu:** Engenharia → Dados e SQL → aba Consultas
- **Situação:** real no laboratório, perfil de simulação

## Passos

1. No editor, preencha nome, alias, descrição, objetivo e colunas esperadas. Indique as colunas mascaradas.
2. Clique em **Salvar versão e enviar à revisão**.
3. Como Rui, abra a consulta e clique em **Aprovar e publicar consulta**. O autor não aprova.
4. Como Ana, em **Autorizar ferramenta**, escolha o agente e clique em **Liberar ao agente**.
5. Se quiser que a documentação seja encontrada, use **Levar consultas aprovadas ao conhecimento** e clique em **Usar esta base**.

## Conferir

O agente executa somente a versão liberada, identificada por versão e hash.

## Se algo falhar

| Sinal | O que fazer |
|---|---|
| O agente usa a versão antiga | Uma nova versão exige nova liberação. |
| O resultado não aparece na busca | Correto: só a definição é indexada, nunca o resultado. |

## Desativar e desfazer

**Retirar** remove a liberação do agente. **Revogar consulta** interrompe o uso por todos.

Veja também: [exercício](../tutoriais/04-sql-ate-ferramenta.md)
