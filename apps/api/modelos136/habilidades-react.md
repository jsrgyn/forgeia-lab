=== React: componentes e hooks
finalidade: Criar componentes React previsíveis e usar hooks do jeito certo
fontes: https://react.dev/reference/rules/rules-of-hooks · https://react.dev/learn/you-might-not-need-an-effect
instrucoes:
1. Separe um componente por responsabilidade. Dados entram por propriedades, avisos saem por funções.
2. Chame hooks só no começo do componente ou de outro hook. Nunca em condição, laço, função interna ou depois de um retorno.
3. Calcule durante a renderização o que dá para calcular a partir do que já existe. Não copie para outro estado.
4. Use `useEffect` só para conversar com algo de fora: rede, relógio, assinatura. Devolva a limpeza sempre.
5. Reaja a clique e digitação na própria função do evento, não em um efeito.
exemplos: Total do pedido: some os itens na renderização. Não guarde o total em estado nem o atualize em um efeito.
testes: Procure hook em condição e efeito sem limpeza. O verificador do projeto aponta arquivo e linha dos hooks fora de lugar.
=== React: estado e dados
finalidade: Organizar estado e carregar dados em React sem corrida nem contradição
fontes: https://react.dev/learn/choosing-the-state-structure · https://react.dev/learn/you-might-not-need-an-effect
instrucoes:
1. Guarde o mínimo. Se um valor sai de outro, calcule.
2. Troque vários marcadores de sim ou não por uma situação só: carregando, erro ou pronto.
3. Toda tela com dados tem quatro estados visíveis: carregando, erro com nova tentativa, vazio e pronto.
4. Descarte a resposta que chega depois de a pessoa sair ou pedir outra coisa.
5. Confira o formato do que vem de fora antes de usar. Tipo escrito no código não valida resposta de API.
6. Guarde o identificador do item escolhido, não uma cópia dele.
exemplos: Situação única: `carregando`, `erro` ou `pronto` com a lista junto. Assim a tela nunca mostra erro e carga ao mesmo tempo.
testes: Simule falha, lista vazia, resposta lenta e troca rápida de tela. Nenhuma pode deixar a tela parada ou com dado antigo.
=== React: formulários
finalidade: Construir formulários React que validam, avisam e não perdem o texto
fontes: https://react.dev/reference/react-dom/components/form · https://react.dev/reference/react/useActionState
instrucoes:
1. Ligue cada rótulo ao campo. Use `useId` para formar o identificador.
2. Valide ao enviar e diga o que fazer, ao lado do campo. Marque o campo com `aria-invalid` e ligue a mensagem por `aria-describedby`.
3. Bloqueie o segundo envio enquanto o primeiro não termina.
4. Se o envio falhar, mantenha o que a pessoa escreveu.
5. Com `action` no formulário, o React limpa os campos não controlados depois do sucesso. Devolva o erro esperado como estado, com `useActionState`.
6. A validação da tela ajuda a pessoa. A que protege o dado fica no servidor.
exemplos: Mensagem boa: “Use um número inteiro a partir de 1.” Mensagem ruim: “Valor inválido.”
testes: Envie vazio, com valor errado, duas vezes seguidas e com o servidor fora do ar. Confira foco, mensagem e texto preservado.
=== React: rotas
finalidade: Dar endereço a cada tela de uma página React
fontes: https://react.dev/reference/react/useSyncExternalStore · https://developer.mozilla.org/docs/Web/API/History_API
instrucoes:
1. O endereço é a fonte da tela atual. Não guarde a mesma informação em outro estado.
2. Voltar, avançar, recarregar e copiar o endereço precisam funcionar.
3. Navegação é link. Ação é botão.
4. Endereço desconhecido mostra uma saída, não uma tela em branco.
5. Leve o foco para o título da tela nova e atualize o título da página.
6. Não coloque dado pessoal nem código de acesso no endereço.
exemplos: Detalhe de um item em `#/muda/m1`. Um item retirado mostra “Muda não encontrada” e o link para a lista.
testes: Abra o endereço do detalhe direto, volte, avance e peça um item que não existe.
=== React: acessibilidade
finalidade: Garantir que toda pessoa use a página React
fontes: https://react.dev/reference/react-dom/components/common · https://react.dev/reference/react/useId · https://www.w3.org/TR/WCAG22/
instrucoes:
1. Use o elemento certo: botão para ação, link para endereço, lista para lista.
2. Todo controle tem nome. Toda imagem tem `alt`, vazio quando for enfeite.
3. Um título principal por tela e uma região principal.
4. Contraste de 4,5 para 1 no texto comum e alvo de toque de 24 px ou mais.
5. Anuncie carga com `role` igual a `status` e erro com `role` igual a `alert`.
6. Ao abrir uma janela, leve o foco para ela. Ao fechar, devolva para onde estava.
exemplos: Clique em linha de lista: coloque um link no nome do item, em vez de tratar o clique na linha inteira.
testes: Percorra tudo só com o teclado, amplie a 200% e use 390 px de largura. O verificador confere nome, rótulo, contraste e alvo na tela pronta.
=== React: desempenho
finalidade: Deixar a página React rápida com medida, sem ajuste às cegas
fontes: https://react.dev/reference/react/memo · https://react.dev/learn/react-compiler
instrucoes:
1. Meça antes com o Profiler e registre o número.
2. Mantenha o estado perto de quem usa. Estado alto demais redesenha a página inteira.
3. Divida listas longas em páginas ou mostre só o trecho visível.
4. Use identificador estável como `key`, nunca a posição.
5. `memo` é sugestão, não garantia. O código precisa funcionar sem ele. Com o React Compiler, quase sempre sobra.
6. Compare o tamanho do pacote antes e depois de aceitar uma biblioteca.
exemplos: Busca que trava ao digitar: deixe o texto no campo e filtre a lista com `useDeferredValue`.
testes: Compare tempo e tamanho antes e depois, na mesma máquina. Sem diferença medida, desfaça o ajuste.
=== React: testes de componente
finalidade: Provar o comportamento de componentes React como a pessoa os usa
fontes: https://react.dev/reference/react/act · https://react.dev/reference/react/StrictMode
instrucoes:
1. Procure por nome, rótulo e texto. Não procure por classe nem por estado interno.
2. Cubra o caminho certo, o vazio, o erro e a recusa.
3. Envolva mudanças em `act`, na forma assíncrona.
4. Espere pela condição na tela, não por um tempo fixo.
5. Troque a rede por um serviço de mentira com o mesmo contrato.
6. Dê a cada teste um nome que diga o resultado esperado.
exemplos: “Falha ao carregar permite tentar de novo”: a primeira chamada falha, a pessoa toca em tentar e a lista aparece.
testes: Estrague de propósito a regra e veja o teste falhar. Teste que nunca falhou não prova nada.
=== React: segurança no navegador
finalidade: Evitar que a página React execute ou revele o que não deve
fontes: https://react.dev/reference/react-dom/components/common#dangerously-setting-the-inner-html · https://developer.mozilla.org/docs/Web/HTTP/Guides/CSP
instrucoes:
1. Tudo o que vai para o navegador é público. Senha, chave e código de acesso ficam no servidor.
2. Mostre texto como texto. Não use `dangerouslySetInnerHTML` com conteúdo de pessoas.
3. Aceite só endereços `https` e `mailto` em links montados com dado de fora.
4. Quem decide permissão é o servidor. Esconder um botão não protege nada.
5. Prefira cookie `HttpOnly` a guardar a sessão em `localStorage`.
6. Trave versão e origem de cada pacote.
exemplos: Comentário com marcação: converta para um conjunto pequeno de elementos conhecidos, em vez de inserir o texto como HTML.
testes: Escreva marcação em um campo e veja se ela aparece como texto. O verificador recusa segredo no código e HTML ativo.
=== React: atualização entre versões
finalidade: Trocar a versão do React com risco controlado
fontes: https://react.dev/versions · https://react.dev/blog/2024/04/25/react-19-upgrade-guide
instrucoes:
1. Leia o guia oficial da versão e liste o que o projeto usa e foi retirado.
2. Suba uma versão principal por vez, em mudança só para isso.
3. Para chegar à 19, passe antes pela 18.3, que avisa o que vai sair.
4. Troque `ReactDOM.render` por `createRoot`, referência em texto por `useRef`, e `defaultProps` de função por valor padrão no parâmetro.
5. Suba `react`, `react-dom` e os tipos juntos.
6. Guarde a versão anterior pronta para voltar.
exemplos: Projeto na 17: 17 para 18.3, corrigir avisos, depois 19. Cada passo com testes e captura.
testes: Rode verificação, testes e capturas antes e depois. Os avisos do console precisam sumir, não ficar escondidos.
