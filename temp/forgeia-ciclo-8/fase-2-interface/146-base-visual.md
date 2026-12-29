# 146 · Base visual com componentes livres

Fase 2 · Depende de: 143 e a lista de pacotes aprovada · Pedido 1

## Objetivo

Trazer os componentes React livres do TailGrids para dentro do projeto e fazer deles a base de toda tela.

## Ponto de partida

- `tokens.css` já concentra cor, espaço, letra e raio, com tema claro e escuro e o tema da etapa 69. `Pecas.jsx`, `campos.jsx`, `Lista.jsx`, `Ficha.jsx`, `Formulario.jsx` e `Dialogo.jsx` são as peças usadas pelas telas.
- São cerca de 700 linhas de CSS em nove arquivos. A imagem do portal é construída sem rede, com `package-lock.json` travado.
- Leia a parte de licenças do [FONTES.md](../FONTES.md).

## Construir

1. **Origem comprovada.** Traga só o que está no repositório MIT, em revisão fixada. Guarde a licença, a revisão e a lista de arquivos em `apps/web/componentes/LICENCA.md`. Nada do template pago entra. Componente cuja licença não esteja clara fica fora.
2. **Tailwind na construção**, com versões travadas e arquivo de estilo gerado sem rede. Os tokens atuais continuam sendo a fonte: Tailwind os lê. Não deixe duas paletas.
3. **Peças da plataforma sobre os componentes.** Troque o interior das peças existentes e mantenha as propriedades, para que as telas não precisem mudar todas de uma vez: botão, campo, seleção, busca com escolha, data, envio de arquivo, marcação, abas, tabela, cartão, selo, aviso, diálogo, gaveta, menu, dica, caminho, paginação, progresso, esqueleto, estado vazio, avatar, linha do tempo e árvore.
4. **Só o que falta** é escrito à mão, com o mesmo estilo.
5. **Acessibilidade não vem de graça.** Confira cada componente trazido: nome, papel, teclado, foco, contraste nos dois temas e movimento reduzido. Corrija na cópia local e anote.
6. **Tela "Peças da interface"** mostra cada peça em todos os estados, nos dois temas e em larguras estreitas. Ela serve de referência para as próximas etapas.
7. **Segurança e peso.** A política de conteúdo do portal continua sem estilo ou script de fora, sem fonte remota e sem ícone remoto. Registre o tamanho inicial antes e depois.

## Pronto quando

- `docker build` do portal funciona sem rede e o resultado se repete.
- Toda dependência nova está na lista aprovada e travada por hash, com licença conferida por teste.
- As telas antigas abrem com as peças novas sem perder função: os roteiros de tela passam.
- As peças passam no exame de contraste, nome, teclado e foco nos dois temas.
- O JavaScript inicial não cresce mais que 15%. Se crescer, divida a carga ou justifique com número.
- Busca no repositório não encontra código, imagem ou texto do template pago.

## Commit

`feat(portal): [146] adotar componentes livres como base das peças da interface`
