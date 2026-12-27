# Diagnóstico: por que não veio resultado

- **Público:** quem administra o conhecimento
- **Menu:** Conhecimento → Bases de conhecimento
- **Situação:** real no laboratório, perfil de simulação

## Passos

1. Abra a base. Ela está **Ativa**? Se não, clique em **Indexar de novo**.
2. Em **Conteúdo**, o documento aparece como indexado e dentro da validade?
3. Em **Quem usa**, a ligação do agente está **Em vigor**?
4. Em **Testar**, repita com palavras copiadas do documento. Se funcionar, o problema é vocabulário.
5. Em **Avançado**, baixe a **Relevância mínima** de uma base de teste para ver os trechos descartados.
6. Se funciona na base e falha na atividade, use a aba **Testar** da tela com o mesmo agente.

## Conferir

Anote em qual passo o resultado mudou. Esse passo aponta a causa.

## Se algo falhar

| Sinal | O que fazer |
|---|---|
| A base continua indexando | O servidor pode ter reiniciado durante a tarefa. Clique em **Indexar de novo**. |
| Falha ao indexar | A ficha mostra o motivo. Confira o documento e indexe de novo. |
| Aviso de que outra pessoa mudou o registro | Compare os valores na tela e salve de novo. |
| `Muitos pedidos em pouco tempo` (429) | A sessão fez mais de 600 pedidos em um minuto. Aguarde um minuto. |

## Desativar e desfazer

Restaure a relevância mínima usada antes do teste.

Veja também: [exercício de diagnóstico](../tutoriais/05-diagnostico-sem-resultado.md)
