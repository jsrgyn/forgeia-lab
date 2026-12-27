# 5 · Diagnosticar a falta de resultado

Você vai provocar três falhas e reconhecer cada uma.

## Antes de começar

- Portal da simulação aberto em http://127.0.0.1:4232 ([instalação](../manuais/01-instalacao-simulacao.md)).
- Use nomes novos a cada repetição. Os exemplos trazem o final `01`: troque por outro número.
- Base `Horta 01` ativa com o documento Canteiro.
- Perfil Ana.

## Passos

1. **Vocabulário:** na aba **Testar** da base, pergunte `Quando molhar as flores?`. A busca Textual não encontra, porque o documento usa outras palavras.
2. Pergunte `Quando regar lavanda?` e compare.
3. **Busca parada:** em **Avançado**, clique em **Simular busca fora do ar** e repita a pergunta. A consulta é recusada.
4. Clique em **Religar a busca** e depois em **Indexar de novo**.
5. **Permissão:** na aba **Testar** da tela, escolha um agente sem ligação e repita a pergunta. Nenhum trecho das bases aparece.

## Resultado esperado

Você distingue três causas: falta de termo em comum, busca parada e falta de ligação.

## Se não der certo

Se a base não voltar, use **Indexar de novo**.

## Limpeza

Confirme que a busca foi religada e a base está ativa.
