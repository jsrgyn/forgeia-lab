# 148 · Leitura e dispositivos

Fase 2 · Depende de: 147 · Pedidos 1 e 7

## Objetivo

Acabar com as frases quebradas e as letras empilhadas, e fazer cada tela servir ao tamanho em que é aberta: relógio, celular, tablet, computador e TV.

## Ponto de partida

- `tokens.css` aplica `overflow-wrap:anywhere` ao `body`. A regra permite partir palavra em qualquer letra e reduz a largura mínima das colunas. Com `min-width:0` em grades e linhas flexíveis, a coluna pode encolher até uma letra. **Reproduza antes de corrigir**, com captura de cada caso.
- O modo TV fica em `tv.css` e `Television.jsx`.
- O portal só atende em 127.0.0.1. Celular, TV e relógio de verdade não o alcançam.

## Construir

1. **Correção na origem.** O padrão passa a ser quebra só entre palavras. Crie uma classe para código, endereço, hash e identificador, que podem partir. Retire as regras antigas uma a uma, conferindo o que cada uma protegia.
2. **Larguras mínimas de leitura**: coluna de texto, rótulo, botão e célula têm mínimo em caracteres. Abaixo dele, a peça troca de forma. Botão e rótulo não partem palavra.
3. **Texto longo** tem destino definido: título em até duas linhas com o texto inteiro acessível; tabela com colunas por prioridade; frase corrida com largura máxima confortável.
4. **Faixas de tamanho**, definidas pelo espaço da peça e não só pela janela:

   | Faixa | Largura | Comportamento |
   |---|---|---|
   | Relógio | até 280 | Só o essencial: pendências, uma por vez, com situação e abrir. Sem cadastro |
   | Celular | 281 a 640 | Menu em gaveta, cartões, ação principal ao alcance do polegar, detalhe em tela cheia |
   | Tablet | 641 a 1100 | Menu recolhido, duas colunas |
   | Computador | 1101 a 1920 | Menu, lista e detalhe |
   | Tela grande e TV | acima de 1920 | Letra maior, painel de acompanhamento com atualização sozinha, navegação por setas |

5. **Toque e controle remoto**: alvos de 44 px, nada que dependa só de passar o mouse, foco visível de longe na TV.
6. **Teste que mede.** Um roteiro abre toda tela em todas as larguras do mestre, nos dois temas, com texto curto e longo, e falha quando: uma palavra é partida, um bloco de texto fica com menos de 12 caracteres por linha havendo espaço, há rolagem lateral da página, texto sobreposto ou botão cortado. Plante o defeito original e prove que o teste o acusa.
7. **Zoom de 200%** e letra aumentada no navegador continuam legíveis.

## Pronto quando

- O teste do item 6 passa em todas as telas e falha com o defeito plantado.
- Capturas antes e depois dos casos relatados estão no registro da etapa, fora do Git.
- Criar uma demanda, decidir uma pendência e abrir um arquivo funcionam a 390 px, só por toque e só por teclado.
- O modo TV se lê a 3 metros: letra mínima calculada e registrada, sem dado pessoal na tela.
- O registro diz com clareza que relógio, celular e TV foram testados **por emulação**. Abrir o portal para a rede local fica como decisão do usuário, com os riscos e o que seria preciso.

## Commit

`fix(portal): [148] corrigir quebra de texto e adaptar telas a cada dispositivo`
