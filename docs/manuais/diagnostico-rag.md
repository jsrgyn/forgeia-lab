# Diagnóstico: por que não veio resultado

- **Público:** quem administra o conhecimento
- **Menu:** Conhecimento → Bases de conhecimento → aba Bases e coleções
- **Situação:** real no laboratório, perfil de simulação

## Passos

1. A base está **Ativa** e **Disponível**? Se o provedor estiver indisponível, clique em **Restabelecer provedor** e reindexe.
2. A fonte aparece na lista, com fragmentos e dentro da retenção? Se não, indexe de novo.
3. O agente da consulta é o autorizado na base?
4. Repita com palavras copiadas da fonte. Se funcionar, o problema é vocabulário.
5. Baixe a **Relevância mínima** em uma base de teste para ver os trechos descartados.
6. Se funciona aqui e falha na atividade, abra **Conhecimento e RAG** e confira a configuração efetiva do agente.

## Conferir

Anote em qual passo o resultado mudou. Esse passo aponta a causa.

## Se algo falhar

| Sinal | O que fazer |
|---|---|
| Índice preso em Na fila | A API reiniciou durante a tarefa. Clique em **Reindexar**. |
| Prova de recuperação falhou | A primeira geração não encontrou a fonte de teste. Revise dimensão e relevância mínima. |
| Atualize o módulo (409) | Outra pessoa alterou os dados. Clique em **Atualizar módulo** e repita. |
| Limite temporário (429) | Houve mais de 30 acessos de sessão em um minuto. Aguarde a janela passar. |

## Desativar e desfazer

Restaure a relevância mínima usada antes do teste.

Veja também: [exercício de diagnóstico](../tutoriais/05-diagnostico-sem-resultado.md)
