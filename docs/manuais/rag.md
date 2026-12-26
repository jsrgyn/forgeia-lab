# RAG: responder com fontes da própria organização

- **Público:** quem administra o conhecimento (Ana na Aurora, Bia na Boreal)
- **Menu:** Conhecimento → Bases de conhecimento → aba Bases e coleções
- **Situação:** real no laboratório, perfil de simulação. A comparação é por termos, sem modelo semântico

## Passos

1. Entre como Ana e abra o menu acima. Em **Assistente de configuração**, informe nome `Manual da horta`, alias `horta-teste` e o agente autorizado.
2. Clique em **Criar e testar base**. O assistente indexa a fonte fictícia Mudas e só publica a base se conseguir recuperá-la.
3. Em **Fontes, documentos e biblioteca SQL**, cadastre uma fonte, marque a autorização e clique em **Indexar fonte**.
4. Em **Teste de recuperação**, escolha o agente, escreva a pergunta e clique em **Buscar trechos**.
5. Para um agente usar a base durante o trabalho, [crie e aprove um vínculo](vinculacao-rag-agentes.md). A base sozinha não chega à execução.

## Conferir

O resultado mostra o trecho, a fonte, a versão, a seção e a relevância. A pergunta `Qual o prazo de revisão das mudas?` deve trazer o trecho com quarenta dias.

## Se algo falhar

| Sinal | O que fazer |
|---|---|
| Base inativa ou sem índice | Clique em **Atualizar indexação**. Se a tarefa falhou, use **Reindexar**. |
| Nenhum trecho | Siga o [diagnóstico](diagnostico-rag.md). |
| Acesso negado | O agente da consulta não é o autorizado na base, ou você não é responsável por ele. |

## Desativar e desfazer

**Desativar base** interrompe o uso e mantém o histórico. Para voltar, use **Reindexar**.

Veja também: [bases](bases-conhecimento.md) · [embeddings](configuracao-embeddings.md) · [segurança](seguranca-conhecimento.md) · [primeiro exercício](../tutoriais/01-primeira-resposta-rag.md)
