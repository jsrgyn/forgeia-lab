# 39 · Conversas, agentes externos, autonomia e catálogo

- **Para quem:** equipes que trabalham com agentes e quem autoriza o que eles podem fazer.
- **Menus:** **Conversas**, **Agentes externos (A2A)**, **Governança e emergência**, **Catálogo de recursos**.
- **Situação:** real na simulação. Os agentes externos são dois programas locais de teste.

## Parar tudo em uma emergência

Leia esta parte antes de precisar dela.

1. Como Davi ou Ana, abra **Governança e emergência**.
2. Use **Ver alcance** para saber o que será atingido.
3. Use **Parar tudo neste projeto** ou **Parar um escopo** (setor, agente, fornecedor ou ferramenta).
4. Escolha **interromper** para soltar o trabalho agora, ou **drenar** para deixar terminar o que já começou.
5. Um aviso aparece para todos. Confira cada efeito pendente em **Conferir efeito**.
6. Para voltar, **outra pessoa** usa **Retomar**.

A parada vale para um projeto e um ambiente. Se o portal estiver fora, pare a pilha: `FORGEIA_ENV=simulation sh lab32 stop`.

## Definir a autonomia de um agente

| Nível | O agente… |
|---|---|
| observar | só lê. É o padrão sem política |
| sugerir | escreve uma sugestão |
| executar após aprovação | espera uma pessoa |
| executar automaticamente | age, com limite diário |

1. Use **Simular política** para ver o efeito em casos conhecidos.
2. Use **Propor política** com ação, risco, ambiente, classe, agente, setor e nível. Outra pessoa aprova.
3. Para algo temporário, **Pedir exceção**, com até sete dias.

Entre as políticas que se aplicam, vale a mais restritiva. A política é conferida de novo na hora de agir. Exceção não dispensa aprovação humana obrigatória.

## Conversar com pessoas e agentes

1. Use **Abrir sala**: setor, demanda, reunião ou conversa direta, com limites de mensagens, chamadas e prazo de guarda.
2. **Convocar especialista** traz um agente com o que ele pode fazer: analisar, propor ou validar.
3. Escreva `@nome` para chamar.
4. **Discutir alternativas** recolhe opiniões. **Decidir formalmente** registra a decisão.
5. **Gerar ata** e, por outra pessoa, **Aprovar ata**.

Escrever "aprovado" no chat não aprova nada. O agente lê só o que todas as pessoas da sala podem ler. Uma cadeia de agentes para depois de quatro passagens. As mensagens aparecem ao clicar em **Atualizar módulo**.

## Delegar a um agente externo

A2A entrega um trabalho a outro agente. MCP oferece uma ferramenta ao ForgeIA. São permissões separadas.

1. Aprove o fornecedor ([guia 35](35-qualidade-seguranca.md#revisar-um-fornecedor)).
2. Use **Cadastrar agente** com o endereço. Para ensaio, `contrato local:tradutor`.
3. Clique em **Ler cartão**. Davi ou Ana usa **Revisar** e escolhe competências, classe, prazo e tetos.
4. Use **Delegar tarefa** e depois **Consultar estado**.
5. **Cancelar** ou suspender o agente encerra o uso.

Se o cartão mudar, o agente fica suspenso até nova revisão. A resposta recebida é tratada como dado e não aciona nada. Para receber pedidos de fora, use **Liberar entrada**; a credencial aparece uma vez. Guarde-a no cofre.

São aceitas mensagens de texto por JSON-RPC, na versão 1.0. Não há streaming, arquivos, gRPC nem conferência da assinatura do cartão.

Para MCP, API e webhooks, veja os guias [11](11-api-rest-graphql.md), [12](12-mcp.md), [13](13-webhooks-n8n.md) e [20](20-central-mcp.md). Para notificações, o [guia 09](09-comunicacao.md).

## Reutilizar recursos (marketplace interno)

1. Em **Catálogo de recursos**, use **Publicar no catálogo** com um item já aprovado no módulo dele. Escolha a licença.
2. Engenharia ou QA revisa.
3. Ana usa **Exportar pacote**.
4. Na outra organização, Bia usa **Prévia do pacote** e **Importar para revisão**.
5. Depois da revisão local, **Ativar**, indicando as pessoas e as conexões de lá.
6. A versão anterior volta pelo próprio cartão da ativação.

Pessoas, permissões e segredos não viajam. Agente importado chega inativo. Trabalho aberto termina na versão em que começou. Não há loja externa: o catálogo é interno às organizações do laboratório.

## Se algo falhar

| Sinal | O que fazer |
|---|---|
| "Suspenso por emergência" | Veja quem parou e o motivo no topo da tela |
| "Limite diário atingido" | O pedido virou "aguarda aprovação" |
| Agente não responde no chat | Ele precisa estar convocado na sala e ativo no quadro |
| Pacote recusado | O arquivo foi alterado ou tem campo não permitido |
