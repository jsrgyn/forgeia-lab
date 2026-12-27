# Bases e documentos

- **Público:** quem administra o conhecimento
- **Menu:** Conhecimento → Bases de conhecimento
- **Situação:** real no laboratório, perfil de simulação

A aba **Bases** lista as bases, com responsável, sensibilidade e situação. A aba **Conteúdo** lista os documentos de todas elas, com origem, versão, aprovação e indexação.

## Passos

1. Clique em **Nova base** e escolha uma pessoa como responsável. O responsável mantém o conteúdo e decide quem usa.
2. Para texto que precisa de aprovação, use **Incluir documento publicado**. Só aparece o que outra pessoa já aprovou.
3. Para um arquivo pronto, use a opção de incluir arquivo ou texto. O mesmo título cria outra versão.
4. Aguarde a situação voltar para **Ativa**.

Documento restrito ou confidencial só entra em base **Restrita**. PDF digitalizado não tem texto para indexar aqui: passe antes pelo [OCR com revisão](arquivos-ocr-contratos.md#ler-pdf-digitalizado-ou-imagem-ocr). SQL é indexado como texto e nunca executado.

## Conferir

Na aba **Conteúdo**, cada documento mostra a versão e se foi indexado.

## Se algo falhar

| Sinal | O que fazer |
|---|---|
| Documento duplicado | O mesmo conteúdo já está na base com outro título. |
| Arquivo recusado | Confira o formato. O limite é 200 KB por arquivo e 32 mil caracteres por documento. |
| Limite local de fontes | Cada base aceita até 40 documentos. Retire os vencidos ou crie outra base. |
| O documento sumiu dos resultados | A validade venceu. Inclua de novo. |
| Responsável suspenso | O aviso aparece na base e na Prontidão. Use **Trocar responsável**. |

## Desativar e desfazer

Retirar um documento tira o texto do índice atual e do anterior. Isso não apaga cópias de segurança.

Veja também: [editor Markdown](editor-markdown.md) · [biblioteca SQL](biblioteca-sql.md)
