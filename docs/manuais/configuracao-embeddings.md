# Configurar a representação vetorial

- **Público:** quem administra o conhecimento
- **Menu:** Conhecimento → Bases de conhecimento → aba Bases e coleções → Assistente de configuração
- **Situação:** real no laboratório, perfil de simulação. O único motor é `termos-pt`, revisão 1: frequência de termos com hashing e normalização L2, sem pesos externos

## Passos

1. No assistente, escolha a **Dimensão**: 128, 256 ou 512. Dimensões maiores reduzem colisões entre termos e ocupam mais espaço.
2. Ajuste **Tamanho do trecho** (450), **Sobreposição** (40), **Resultados** (5), **Relevância mínima** (0,18) e **Contexto em caracteres** (2000). A sobreposição deve ser menor que o trecho, e o trecho não pode passar do contexto.
3. Escolha a **Busca padrão**: Textual compara palavras, Vetorial compara a representação e Híbrida combina as duas.
4. Para mudar a dimensão depois, abra a base, escolha **Nova dimensão** e clique em **Trocar e reindexar**.

## Conferir

A base volta ao estado Ativa quando a nova geração termina. Repita uma pergunta conhecida antes de liberar o uso.

## Se algo falhar

| Sinal | O que fazer |
|---|---|
| A base parou após a troca de dimensão | É o comportamento esperado até a nova geração terminar. |
| Sinônimos não são encontrados | O motor não entende sinônimos. Inclua os termos usados pelas pessoas no texto da fonte. |

## Desativar e desfazer

**Retornar ao índice anterior** só funciona com a mesma dimensão e com as fontes inalteradas. Caso contrário, reindexe.

Veja também: [RAG](rag.md) · [playground](playground-rag.md)
