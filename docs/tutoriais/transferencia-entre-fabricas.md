# Transferir conhecimento entre fábricas

Você vai levar um documento da Aurora para a Boreal em um pacote assinado.

## Antes de começar

- Portal da simulação aberto em http://127.0.0.1:4232. Se precisar, siga a [instalação](../../SUBIR-SIMULADO.md).
- Os exemplos terminam em `01`. Troque o número a cada repetição.
- Documento `poda-01` publicado. Ele vem de [Markdown até a recuperação](markdown-ate-recuperacao.md).
- Pessoas: Ana, na Aurora. Bia, Eva e Bruno, na Boreal.

Bia confere, Eva importa e Bruno revisa. Só a autoria do destino cria rascunhos.

## Passos

1. Como Ana, abra **Conhecimento → Transferir conhecimento**.
2. Em **Gerar pacote**, marque `poda-01` e envie. O navegador baixa `conhecimento-86.json`.
3. Troque para Bia e abra a mesma tela.
4. Em **Prévia do pacote**, escolha o arquivo em **Arquivo do pacote** e confira o efeito previsto.
5. Troque para Eva. Em **Importar tipo selecionado**, escolha o arquivo e o tipo `documentos`. Confirme.
6. Troque para Bruno e abra **Conhecimento → Documentos → Editorial**.
7. Abra o documento importado, leia e clique em **Aprovar e publicar**.

## Resultado esperado

- O documento chega em revisão, sem base nem agente.
- O pacote não leva segredos, resultados, bancos nem liberações.
- Um arquivo alterado é recusado. Mude um caractere em uma cópia e tente a prévia.

## Se não der certo

Se a importação disser que somente a autoria cria rascunhos, você ainda está como Bia. Troque para Eva.

## Limpeza

Como Bruno, clique em **Arquivar** no documento importado. Apague o arquivo baixado.

A tela completa está em [Transferir conhecimento](../manuais/conhecimento/transferencia.md).
