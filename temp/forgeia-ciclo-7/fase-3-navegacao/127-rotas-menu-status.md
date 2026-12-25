# 127 · Rotas, menu lateral e página de status

Fase 3 · Depende de: 126 · Pedidos 5, 6 e 11

## Objetivo

Trocar a página única de blocos por uma plataforma com menu lateral fixo, área central de trabalho e endereço para cada tela. A saúde dos serviços ganha página própria.

## Ponto de partida

- `main.jsx` empilha cabeçalho, `Catalog.jsx` e o painel de serviços na mesma página.
- `Catalog.jsx` cuida de sessão, projeto e conhecimento. `Queue.jsx` guarda a navegação em estado. `Admin.jsx` lista os módulos como botões.
- `server.js` devolve 404 para qualquer caminho além de `/`, `/?tv`, `/index.html` e `/assets/`.
- Folhas de estilo globais afetam todo `article`, `section`, `label` e `span`. Isso causa boa parte da disposição ruim.

## Construir

1. **Rotas com endereço próprio** e botão voltar funcionando: `/entrar`, `/primeiro-acesso`, `/minha-conta`, `/status`, `/` para o início e `/<categoria>/<tela>/<registro>` para o restante. Recarregar mantém a tela. Um roteador pequeno sobre a API de histórico do navegador é suficiente.
2. **Proxy:** entregue a página para rotas conhecidas e 404 para o resto. Mantenha a lista de caminhos da API fechada e acrescente uma política de segurança de conteúdo restritiva.
3. **Estrutura da tela:**
   - topo com ambiente, fábrica ativa, busca de telas, avisos e conta;
   - menu lateral fixo por categoria, recolhível para ícones, com a categoria atual aberta e a posição lembrada;
   - caminho da tela, título, selo de natureza e ação principal sempre visíveis;
   - conteúdo com rolagem própria. Em celular o menu vira gaveta.
4. **Página `/status`:** API, banco, worker e serviços opcionais, com situação, versão, última verificação e o que fazer quando algo falha. Tem botão "Voltar à plataforma". Funciona sem login, mostrando só operacional ou indisponível; o detalhe exige administrador, operador ou suporte.
5. **Atalho de status** no topo: um indicador discreto que muda de texto e cor quando há problema e abre a página. O painel sai da tela principal.
6. **Início por perfil:** o que aguarda a pessoa, o que está parado e atalhos do seu trabalho. Monitor vê painel; administrador de instância vazia vê o roteiro da etapa 130.
7. **Base visual** em tokens: cor, espaço, tipografia, raio e foco, nos temas claro e escuro. Estilos por componente, sem seletor global de elemento. Preserve o tema aplicado pela etapa 69 e o modo TV.
8. **Carga sob demanda** dos módulos, para a primeira tela não baixar tudo.
9. **Telas antigas** continuam abrindo dentro da nova estrutura até serem migradas.

## Pronto quando

- Abrir, recarregar, voltar e compartilhar o endereço de qualquer tela funciona. Sem permissão, a tela explica; sem sessão, leva ao login e retorna.
- Rolar uma lista longa não esconde menu, título nem ação principal.
- Com o worker parado, o atalho avisa e `/status` explica. A tela principal não mostra mais o painel antigo.
- Menu, busca e gaveta funcionam por teclado e leitor de tela, e não há rolagem lateral nas larguras do mestre.
- O arquivo inicial de JavaScript é menor que o atual, com os números registrados.
- `tests/ui.mjs` abre os módulos pela nova navegação e os roteiros continuam comprovando o mesmo.

## Commit

`feat(portal): [127] criar rotas, menu lateral e página de status`
