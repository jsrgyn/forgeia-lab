# Markdown, do rascunho à recuperação

Você vai publicar um documento com a revisão de outra pessoa e encontrá-lo pela busca.

## Antes de começar

- Portal da simulação aberto em http://127.0.0.1:4232. Se precisar, siga a [instalação](../../SUBIR-SIMULADO.md).
- Os exemplos terminam em `01`. Troque o número a cada repetição.
- Base `Horta 01` ativa. Ela vem de [primeira resposta com fonte](primeira-resposta-com-fonte.md).
- Pessoas: Ana, que escreve, e Carla, que revisa.

## Passos

1. Como Ana, abra **Conhecimento → Documentos → Editorial** e clique em **Novo documento**.
2. Em **Identificador**, escreva `poda-01`. Em **Título editorial**, escreva `Poda de teste`.
3. Em **Pasta editorial**, escreva `Horta`. Em **Tipo documental**, escolha Procedimento.
4. No texto, escolha **Título 1** e escreva `Poda`. Tecle Enter e escreva `Podar a jabuticabeira em agosto.`
5. Em **Uso pelos agentes**, escolha `Horta 01` em **Base de conhecimento**.
6. Clique em **Enviar para revisão**.
7. Abra **Testar recuperação** e pergunte `Quando podar a jabuticabeira?`. O documento ainda não aparece.
8. Troque para Carla, abra o documento e clique em **Aprovar e publicar**.
9. Volte para Ana e repita a pergunta.

## Resultado esperado

O resultado cita `md:poda-01`, versão 1. Antes da aprovação, a mesma pergunta não trazia esse documento.

## Se não der certo

- A citação não aparece: a indexação pode estar em andamento. Espere e repita.
- Outra pessoa salvou antes: compare os dois textos na tela e escolha qual continua.
- Não há botão de aprovar: quem escreveu não aprova. Confira se você está como Carla.

## Limpeza

Guarde o documento se for fazer a [transferência entre fábricas](transferencia-entre-fabricas.md). Para encerrar, Carla abre a versão publicada e clica em **Arquivar**. O documento sai da busca.

A tela completa está em [Documentos](../manuais/conhecimento/documentos.md).
