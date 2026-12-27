# React: fontes oficiais e o que elas mudam no trabalho

Texto próprio, feito a partir da documentação oficial consultada em 27/12/2026. Confira a página antes de decidir por versão.

## Versão

- A versão mais nova é a 19.3, de 9 de setembro de 2026: https://react.dev/versions
- O verificador do ForgeIA usa a 19.2.4, a mesma travada no portal.
- Para chegar à 19, passe pela 18.3. O guia lista o que saiu: https://react.dev/blog/2024/04/25/react-19-upgrade-guide

## Componentes e estado

- Hooks só no começo do componente, nunca depois de um retorno: https://react.dev/reference/rules/rules-of-hooks
- Valor que sai de outro valor é calculado na renderização, sem efeito: https://react.dev/learn/you-might-not-need-an-effect
- Uma situação única evita estados que se contradizem: https://react.dev/learn/choosing-the-state-structure

## Formulários

- `action` no formulário roda em transição e limpa campos não controlados: https://react.dev/reference/react-dom/components/form
- `useActionState` devolve estado, envio e espera. Erro esperado volta como estado: https://react.dev/reference/react/useActionState

## Desempenho, acesso e segurança

- `memo` é uma sugestão. O React Compiler faz esse trabalho na maioria dos casos: https://react.dev/reference/react/memo
- `useId` liga rótulo e mensagem ao campo, mas não serve de chave de lista: https://react.dev/reference/react/useId
- `dangerouslySetInnerHTML` abre a página para código de outra pessoa: https://react.dev/reference/react-dom/components/common

## Testes

- `act` vem do pacote `react` e se usa na forma assíncrona: https://react.dev/reference/react/act
