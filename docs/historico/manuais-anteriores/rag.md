# RAG: responder com fontes da própria organização

- **Público:** quem administra o conhecimento
- **Menu:** Conhecimento → Bases de conhecimento
- **Situação:** real no laboratório, perfil de simulação. A comparação é por termos, sem modelo semântico

## O caminho completo

1. Publique o texto em **Conhecimento → Documentos**. Quem escreve não aprova.
2. Na aba **Bases**, clique em **Nova base**. Informe nome, o que ela contém, responsável e sensibilidade.
3. Na base, abra **Conteúdo** e clique em **Incluir documento publicado**. A indexação começa sozinha.
4. Abra **Quem usa**, clique em **Ligar a quem vai usar** e escreva o motivo. [Outra pessoa aprova](vinculacao-rag-agentes.md).
5. Na aba **Testar** da tela, escolha o agente e faça uma pergunta.

A base sozinha não chega à execução. O agente só consulta as bases ligadas a ele, ao setor dele ou ao processo da demanda.

## Conferir

O teste mostra o trecho, o documento, a versão e a seção. Depois que o agente trabalha, os trechos usados aparecem na atividade, com link para o documento.

## Se algo falhar

| Sinal | O que fazer |
|---|---|
| Base em **Precisa indexar** ou **Falha ao indexar** | Abra a base e clique em **Indexar de novo**. |
| Nenhum trecho | Siga o [diagnóstico](diagnostico-rag.md). |
| O agente não recebe nada | Veja em **Quem usa** se a ligação está **Em vigor**. |

## Desativar e desfazer

**Desativar** faz os agentes pararem de consultar a base na próxima atividade. Os documentos continuam guardados. Para voltar, use **Indexar de novo**.

Veja também: [bases](bases-conhecimento.md) · [ajuste da busca](configuracao-embeddings.md) · [segurança](seguranca-conhecimento.md) · [primeiro exercício](../../tutoriais/primeira-resposta-com-fonte.md)
