# Bases, coleções e fontes

- **Público:** quem administra o conhecimento
- **Menu:** Conhecimento → Bases de conhecimento → aba Bases e coleções
- **Situação:** real no laboratório, perfil de simulação

## Passos

1. Crie a base com o assistente. Cada base tem uma coleção, um agente autorizado e um alias único.
2. Em **Título da fonte**, dê um nome estável. Cadastrar o mesmo título outra vez cria nova versão, sem duplicar a fonte.
3. Escolha **Categoria**, **Formato** e **Licença**, envie o arquivo ou cole o texto e confirme a autorização.
4. Clique em **Indexar fonte** e depois em **Atualizar indexação** para ver a situação da tarefa.

PDF digitalizado não tem texto para indexar aqui. Passe antes pelo [OCR com revisão](arquivos-ocr-contratos.md#ler-pdf-digitalizado-ou-imagem-ocr). SQL é indexado como texto e nunca executado.

## Conferir

A lista de fontes mostra a versão de cada uma, e a contagem de fragmentos muda após a indexação.

## Se algo falhar

| Sinal | O que fazer |
|---|---|
| Documento duplicado | O mesmo conteúdo já está na base com outro título. |
| Arquivo recusado | Confira o formato. O limite é 200 KB por arquivo e 32 mil caracteres por fonte. |
| Limite local de fontes | Cada base aceita até 40 fontes. Remova as vencidas ou crie outra base. |
| A fonte sumiu dos resultados | A retenção venceu. Cadastre novamente. |

## Desativar e desfazer

Remover uma fonte a retira do índice atual e do anterior. Isso não apaga cópias de backup.

Veja também: [editor Markdown](editor-markdown.md) · [biblioteca SQL](biblioteca-sql.md)
