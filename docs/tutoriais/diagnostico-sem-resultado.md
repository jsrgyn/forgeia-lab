# Diagnosticar a falta de resultado

Você vai provocar três falhas de busca e reconhecer cada uma.

## Antes de começar

- Portal da simulação aberto em http://127.0.0.1:4232. Se precisar, siga a [instalação](../../SUBIR-SIMULADO.md).
- Os exemplos terminam em `01`. Troque o número a cada repetição.
- Base `Horta 01` ativa, com o documento `Canteiro`. Ela vem de [primeira resposta com fonte](primeira-resposta-com-fonte.md).
- Pessoa: Ana.

## Passos

### Falta de termo em comum

1. Abra **Conhecimento → Bases de conhecimento**, escolha `Horta 01` e a aba **Testar**.
2. Em **Filtrar a busca**, mude **Como buscar** para Textual.
3. Pergunte `Quando molhar as flores?`. Nada aparece, porque o texto usa outras palavras.
4. Pergunte `Quando regar lavanda?` e compare.

### Busca parada

1. Na aba **Avançado** da base, clique em **Simular busca fora do ar** e confirme. Este botão existe só na simulação.
2. Volte a **Testar** e repita a pergunta. A consulta é recusada.
3. Em **Avançado**, clique em **Religar a busca** e confirme.
4. Clique em **Indexar de novo** e espere a base ficar ativa.

### Falta de ligação

1. Feche a base e abra **Conhecimento → Bases de conhecimento → Testar**. Esta aba mostra o que um agente receberia.
2. Escolha um agente que não tenha ligação com `Horta 01`.
3. Em **Pergunta ou tarefa**, escreva `Quando regar lavanda?`.
4. Clique em **Ver o que o agente receberia**. O trecho do `Canteiro` não aparece.

## Resultado esperado

| O que você vê | Causa | O que fazer |
|---|---|---|
| Nenhum trecho, sem erro | O texto usa outras palavras | Perguntar com as palavras do texto ou melhorar o texto |
| Consulta recusada | A busca está parada | Religar e indexar de novo |
| A base responde, o agente não | Falta ligação em vigor | Pedir e aprovar a ligação na aba **Quem usa** |

## Limpeza

Confirme que a busca foi religada e que a base está ativa.

A tela completa está em [Bases de conhecimento](../manuais/conhecimento/bases.md).
