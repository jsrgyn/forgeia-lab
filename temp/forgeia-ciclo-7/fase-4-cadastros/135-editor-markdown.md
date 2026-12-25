# 135 · Editor Markdown

Fase 4 · Depende de: 134 · Pedido 7

## Objetivo

Escrever um documento com a facilidade dos editores conhecidos, sem saber Markdown e sem perder o Markdown.

## Ponto de partida

- `Editorial.jsx` e `Markdown84.jsx` usam CodeMirror 6 em modo código, com prévia e leitor de Markdown próprios. O leitor cobre só parte da sintaxe.
- Nos outros módulos, instruções e textos longos são `textarea` simples.
- O que já funciona e deve continuar: abas, rascunho automático, versões, comparação, anexos, revisão, publicação, exportação e índice de conhecimento.

## Construir

1. **Escolha do componente.** Compare, nas versões atuais do registro npm, um editor visual pronto com Markdown nativo: MDXEditor, Milkdown e Tiptap com extensão Markdown. Critérios: licença livre sem recurso essencial pago, React 19, ida e volta fiel, tabela, uso offline, tamanho, acessibilidade e manutenção. Consulte a documentação oficial. Registre a decisão, a versão exata, a licença e o hash no arquivo de travas. Se nenhum atender, evolua o CodeMirror e explique.
2. **Dois modos sobre o mesmo texto:** Visual, que é o padrão, e Markdown. Trocar de modo não altera o conteúdo.
3. **Barra de ferramentas** com texto e dica: desfazer, refazer, título, negrito, itálico, riscado, listas, tarefa, citação, código, bloco de código com linguagem, link, imagem, tabela, linha e diagrama. Atalhos usuais e menu por `/`.
4. **Tabela editável** por células, com inserir e remover linha e coluna.
5. **Colar e arrastar:** texto de Word, Google Docs e página web vira Markdown limpo; imagem colada vira anexo, com texto alternativo; arquivo `.md` pode ser aberto.
6. **Prévia fiel** ao resultado publicado, com sumário, tabelas, tarefas e Mermaid. Defina um único motor de renderização para editor, leitura e exportação. Troque o leitor próprio por biblioteca consolidada se já vier com o componente escolhido.
7. **Segurança:** nada de HTML ativo, script, estilo ou endereço perigoso. Imagem externa continua bloqueada. O texto colado passa pela mesma limpeza.
8. **Situação visível:** "Salvo", "Salvando" ou "Não salvo", recuperação após queda, aviso de conflito com comparação e contagem de palavras.
9. **Modelos** para começar: instrução de agente, habilidade, manual, regra, ata e procedimento.
10. **Um componente só** em toda a plataforma: documentos, instruções de agente, habilidades, prompts, personas, artigos e comentários longos, com versão compacta.
11. **Celular:** barra rolável e área de escrita utilizável em 390 px.

## Pronto quando

- Uma coleção de documentos reais do repositório, com todos os recursos da sintaxe usada, passa por Visual e volta sem mudança de sentido. Diferenças de formatação são listadas e nada se perde.
- Texto que o modo visual não representa é preservado e sinalizado.
- Um roteiro de tela escreve título, lista, tabela, imagem colada, código e link sem digitar sintaxe, salva, envia, publica por outra pessoa e o texto aparece na busca do agente.
- Conteúdo malicioso colado não executa nem sai para a rede.
- Funciona sem internet, por teclado e com leitor de tela, com nomes acessíveis na barra.
- Versões, comparação, rascunho e exportação anteriores continuam passando.

## Commit

`feat(editor): [135] adotar editor visual de Markdown em toda a plataforma`
