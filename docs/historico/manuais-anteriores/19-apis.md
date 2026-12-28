# 19 · Conexões e ferramentas de API

Entre na [simulação](01-instalacao-simulacao.md) com dados fictícios de Aurora. Abra **Integrações → Sistemas e APIs → aba APIs**. Ao trocar de perfil, volte ao mesmo módulo.

1. Ana cria a referência loja-teste em Referências do cofre. Em Nova conexão use o nome loja-horta e escolha REST, o destino fictício oferecido pelo laboratório e OAuth de cliente por referência. Justifique a rede local e permita só o destino da loja. Mantenha Idempotência, habilite Leitura e autorize Escrita somente para o ensaio de pedido. Não digite uma senha em cabeçalhos.
2. Em Testar conexão, confira o resultado. Deixe o contrato vazio para importar o OpenAPI de demonstração. Confira seis operações com GET, POST, PUT, PATCH e DELETE. Davi ativa como revisor. Alterar a versão exige nova revisão.
3. Lia gera ferramentas em rascunho. Pelo [guia 17](17-personas.md), separe listarProdutos e obterProduto em leitura e criarPedido em escrita. Ana atribui os kits a personas distintas e vincula agentes locais de teste.
4. Selecione a leitura e use `{}`. Para criar um pedido use o exemplo abaixo. Confira corpo, destino e prévia antes de confirmar. Preserve a mesma chave de idempotência ao repetir o mesmo pedido. Se receber 409, compare os dados. Em 429 aguarde o limite indicado.
5. Suspenda com motivo para interromper temporariamente. Retome só após revisão. Revogue conexão ou referência para encerrar o acesso.

```json
{"body":{"produto":"p1","quantidade":2}}
```

Para expor operações locais, abra Clientes da API, emita só os escopos necessários e consulte [REST e GraphQL](11-api-rest-graphql.md). Confira o contrato em `/api/v1/openapi.json`. O SDK de exemplo fica em `examples/sdk78.py`. Nenhuma loja externa foi validada.

Consulte **Auditoria** no fim do módulo. Confira autor, ação e horário. Se aparecer “Atualize”, recarregue o módulo e confira se a ação já consta no histórico antes de repeti-la.

Evidências e limites das etapas [59](../ciclo-4/etapa-59.md) · [78](../ciclo-4/etapa-78.md).
