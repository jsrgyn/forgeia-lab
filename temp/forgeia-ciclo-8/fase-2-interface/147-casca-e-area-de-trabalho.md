# 147 · Casca e área de trabalho

Fase 2 · Depende de: 146 · Pedido 1

## Objetivo

Uma organização moderna e limpa, no estilo de um gerenciador de arquivos: menu lateral recolhível, topo enxuto, conteúdo em cartões, troca entre grade e lista e painel de detalhe ao lado.

## Ponto de partida

- `Casca.jsx`, `casca.css`, `rotas.js` e `telas.json` já têm menu por categoria, busca, caminho, endereço por tela e carga sob demanda.
- Abra o demo no navegador para estudar a **organização**. Descreva o que vai adotar com suas palavras e desenhe o próprio.

## Construir

1. **Menu lateral** com categorias, ícones próprios ou de licença livre, estado recolhido, favoritos e recentes de cada pessoa. A fábrica ativa fica no alto, com troca rápida quando a pessoa tem mais de uma.
2. **Topo** com caminho da tela, busca geral, avisos, situação dos serviços, tema e conta. O selo do ambiente fica visível sem ocupar uma linha inteira.
3. **Cabeçalho da tela**: título, frase do que é, selo de natureza, uma ação principal e as demais em menu.
4. **Área de coleção** única para cadastros e arquivos: busca, filtros, ordem, seleção múltipla, **grade ou lista** com a escolha lembrada, e paginação no servidor.
5. **Painel de detalhe** ao lado da lista: resumo, situação, responsáveis, últimas ações e atalhos. Abrir um item não perde a posição da lista. O endereço muda, e recarregar volta ao mesmo item.
6. **Arquivos produzidos** ganha a visão mais próxima da referência: pastas por fábrica, setor, equipe e demanda, montadas a partir dos registros, com recentes, favoritos, prévia, versão, decisão e uso de espaço. Pasta é uma visão, não outro lugar de guardar.
7. **Painel inicial** por perfil: o que espera decisão, equipes em execução, gasto do mês contra o teto e falhas. Só número calculado de registro, com a origem.
8. **Atalhos de teclado** para busca, criar, alternar grade e fechar painel, com a lista acessível na própria tela.

## Pronto quando

- As três áreas (menu, lista e detalhe) funcionam por teclado e com leitor de tela, com a ordem de foco correta.
- Abrir, voltar, recarregar e compartilhar endereço continuam funcionando, inclusive com o painel aberto.
- Trocar grade por lista mantém filtro, página e seleção. Com 5.000 registros, a troca não refaz a consulta sem necessidade.
- `tela127`, `tela128`, `tela129` e `tela138` passam, ajustadas só onde a tela mudou.
- Uma comparação lado a lado, feita por outra sessão de agente, confirma que o desenho é próprio.

## Commit

`feat(portal): [147] reorganizar a casca, as coleções e o painel de detalhe`
