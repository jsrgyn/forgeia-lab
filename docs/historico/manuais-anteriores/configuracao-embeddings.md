# Ajustar a busca de uma base

- **Público:** quem administra o conhecimento
- **Menu:** Conhecimento → Bases de conhecimento → uma base → Avançado
- **Situação:** real no laboratório, perfil de simulação. O único motor é `termos-pt`, revisão 1: frequência de termos com hashing e normalização L2, sem pesos externos

Os valores padrão servem para começar. Só mude depois de testar com perguntas reais.

## Passos

1. Abra a base, vá em **Avançado** e clique em **Ajustar a busca**.
2. Mude um campo por vez. Cada um explica o que faz e o padrão.
3. Clique em **Salvar ajustes**. Os campos que dizem "Mudar refaz o índice" põem a base para indexar de novo.

| Campo | Padrão | Quando mudar |
|---|---|---|
| Tamanho do trecho | 450 | Textos com parágrafos longos |
| Sobreposição | 40 | Ideias cortadas ao meio |
| Dimensão | 256 | Muitos termos parecidos |
| Resultados | 5 | Respostas incompletas |
| Relevância mínima | 0,18 | Trechos sem relação (suba) ou nada encontrado (baixe) |
| Contexto em caracteres | 2000 | Trechos cortados |

A sobreposição deve ser menor que o trecho, e o trecho não pode passar do contexto.

## Conferir

A base volta a **Ativa** quando o índice termina. Repita uma pergunta conhecida.

## Se algo falhar

| Sinal | O que fazer |
|---|---|
| A busca parou após a mudança | É esperado até o índice novo terminar. |
| Sinônimos não são encontrados | O motor não entende sinônimos. Inclua no texto as palavras que as pessoas usam. |

## Desativar e desfazer

**Voltar ao índice anterior** só funciona com a mesma dimensão e os mesmos documentos. Caso contrário, indexe de novo.

Veja também: [RAG](rag.md) · [testar perguntas](playground-rag.md)
