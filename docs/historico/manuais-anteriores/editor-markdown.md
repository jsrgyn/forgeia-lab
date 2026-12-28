# Editor de texto

- **Público:** quem escreve e quem revisa. Na simulação, Ana e Eva escrevem; Carla e Bruno revisam
- **Menu:** Conhecimento → Documentos → aba Editorial. O mesmo editor aparece nas instruções de agentes, habilidades e perfis, nos prompts, na memória, nas propostas para as bases, nos artigos de atendimento e nos comentários
- **Situação:** real no laboratório

Você escreve como em um editor de documentos. O portal guarda o texto em Markdown, um formato aberto que qualquer editor abre. Não é preciso conhecer a sintaxe.

## Passos

1. Clique em **Novo documento**. Preencha **Identificador**, **Título editorial**, pasta e tipo.
2. Comece do zero, use **Usar um modelo…** ou clique em **Abrir arquivo .md**.
3. Escreva no modo **Visual**. Use a barra ou digite `/` para inserir título, lista, tabela, código, imagem e diagrama.
4. Confira o estado embaixo do texto: **Não salvo**, **Salvando** ou **Salvo**.
5. Em **Uso pelos agentes**, escolha a base se o texto deve chegar aos agentes.
6. Clique em **Enviar para revisão**. Outra pessoa clica em **Aprovar e publicar**.
7. Use **Testar recuperação** para confirmar que a busca acha o texto.

## Os dois modos

| Modo | Para que serve |
|---|---|
| **Visual** | Escrever vendo o resultado. É o modo inicial. |
| **Markdown** | Ver e mudar o texto como ele é guardado. Tem **Buscar e substituir**. |

Trocar de modo não muda o texto. O portal lembra o último modo usado neste navegador. Só o trecho em que você mexe é reescrito; o resto fica como estava.

Quando o texto tem algo que o Visual não mostra por completo, aparece um aviso. Essa parte fica guardada. Para mudar, clique em **Ir para o Markdown**.

## Tabelas, código e imagens

- **Tabela:** com o cursor dentro dela, a barra **Tabela** acrescenta e tira linhas e colunas e muda o alinhamento. Tab vai para a próxima célula.
- **Bloco de código:** escreva a linguagem em **Linguagem do código**. **Continuar abaixo do código** sai do bloco.
- **Imagem:** cole, arraste ou clique em **Imagem**. Ela vira anexo do documento, em PNG de até 60 KB. O portal reduz a imagem maior.
- **Descrição da imagem:** clique na imagem e preencha **Texto alternativo**. O rodapé conta quantas ainda faltam.
- **Diagrama:** escreva em Mermaid. São aceitos `graph` e `flowchart` nas direções TD, TB e LR.

## Colar de outro lugar

O texto colado do Word, do Google Docs ou de uma página mantém títulos, negrito, itálico, listas, links e tabelas. Cores, fontes e tamanhos saem. Scripts, molduras e formulários são retirados, e imagens que estão em outro site não entram: baixe a imagem e coloque como anexo.

## Atalhos

| Ação | Atalho |
|---|---|
| Negrito, itálico, código | Ctrl+B, Ctrl+I, Ctrl+E |
| Link | Ctrl+K |
| Títulos 1, 2 e 3 | Ctrl+Alt+1, 2 e 3 |
| Lista, lista numerada | Ctrl+Alt+8, Ctrl+Alt+7 |
| Citação, bloco de código | Ctrl+Shift+B, Ctrl+Alt+C |
| Desfazer, refazer | Ctrl+Z, Ctrl+Shift+Z |
| Sair da tabela | Ctrl+Enter |
| Entre os botões da barra | setas, Home e End |

No Mac, use Command no lugar de Ctrl. A tecla Tab sai do texto e vai para o próximo campo. No modo Markdown, tecle Esc antes de Tab.

## Conferir

Só a versão publicada chega aos agentes. **Ver trechos guardados** mostra a versão usada.

## Se algo falhar

| Sinal | O que fazer |
|---|---|
| Outra pessoa salvou uma versão mais nova | Compare os dois textos lado a lado. Escolha **Continuar com o meu texto** ou **Usar o texto da vN**. O outro texto continua no histórico. |
| O navegador fechou antes de salvar | Reabra a tela e clique em **Recuperar rascunho** ou **Recuperar texto**. O rascunho fica só neste navegador e só para a sua pessoa. |
| O contador fica vermelho | O texto passou do limite do campo. Um documento aceita 16.000 caracteres. Divida o texto. |
| Uma imagem de fora não entrou | Baixe a imagem e use **Imagem**. |
| O limite de anexos foi atingido | Cada documento aceita 4 anexos, até 120 KB somados. |
| A pasta tem mais de 8 documentos | A exportação de pasta aceita até 8 publicados. Exporte um de cada vez. |
| Diagrama sem desenho | Confira se ele começa com `graph` ou `flowchart`. |

## Desativar e desfazer

**Arquivar** tira a versão do conhecimento dos agentes. Em **Versões deste documento**, **Recuperar v1 como nova versão** traz um texto antigo de volta à revisão.

Veja também: [exercício](../../tutoriais/markdown-ate-recuperacao.md)
