# 3 · Markdown, do rascunho à recuperação

Você vai publicar um documento com revisão de outra pessoa e encontrá-lo pela busca.

## Antes de começar

- Portal da simulação aberto em http://127.0.0.1:4232 ([instalação](../manuais/01-instalacao-simulacao.md)).
- Use nomes novos a cada repetição. Os exemplos trazem o final `01`: troque por outro número.
- Base `horta-01` ativa ([exercício 1](01-primeira-resposta-rag.md)).
- Perfis Ana (autora na Aurora) e Carla (revisora).

## Passos

1. Como Ana, abra **Conhecimento → Documentos → aba Editorial** e clique em **Novo documento**.
2. Use identificador `poda-01`, título `Poda de teste`, pasta `Horta` e tipo Procedimento.
3. Escreva `# Poda` e, abaixo, `Podar a jabuticabeira em agosto.`
4. Em **RAG e uso por agentes**, escolha a base `horta-01`. Clique em **Enviar para revisão**.
5. Troque para Carla, abra o documento e clique em **Aprovar e publicar**.
6. Volte para Ana e use **Testar recuperação** com `Quando podar a jabuticabeira?`.

## Resultado esperado

O resultado cita `md:poda-01`, versão 1. Antes da aprovação, a mesma pergunta não traz esse documento.

## Se não der certo

Se aparecer edição concorrente, compare as versões e reaplique sua alteração.

## Limpeza

Clique em **Arquivar** na versão publicada. A citação desaparece da busca.
