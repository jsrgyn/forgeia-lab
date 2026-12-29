# 165 · Integrações: API REST, banco de dados e MCP

Fase 5 · Depende de: 145, 158 e 164 · Pedidos 11 e 16

## Objetivo

Ligar os agentes a sistemas de fora, uma integração por vez. Cada uma é uma nova superfície de permissão e de falha.

## Ponto de partida

- `api59.py` cadastra REST e GraphQL com lista de destinos. `connectors.py` faz algo parecido, contra servidor de contrato. `central60.py` fala com um MCP local de ensaio. `databases48.py` lê uma base SQLite de exemplo. A chamada real sempre parou na rede.

## Ordem e regra comum

Faça **REST, depois banco, depois MCP**. Só comece a próxima com a anterior provada. Para cada uma: conexão no cofre, saída pelo serviço da 145, ferramenta pelo contrato da 158, permissão por ação, limite por tempo, falha tratada, registro do que o agente fez e botão de desligar.

## Construir

1. **Um cadastro de sistemas**. Una `connectors` e `api59`, com migração.
2. **REST e GraphQL**: importar OpenAPI ou preencher à mão; cada operação vira uma ferramenta, desligada até ser liberada. Autenticação por chave, Bearer, básica e OAuth de cliente. Leitura e escrita são liberadas em separado. Resposta reduzida aos campos escolhidos.
3. **Banco de dados**: PostgreSQL e MySQL em leitura, pelo serviço de saída. Conta somente leitura conferida na conexão, transação somente leitura, tempo e linhas limitados, esquemas e colunas permitidos. O agente consulta por visão ou consulta aprovada com parâmetros. Consulta escrita por modelo passa por validação e, por padrão, por pessoa. Escrita em banco fica fora.
4. **Driver novo** só se estiver na lista aprovada. Sem ele, entregue PostgreSQL e registre a falta.
5. **MCP como cliente**: servidor remoto por HTTPS e servidor local em contêiner sem rede. Lista de ferramentas fixada por hash: mudou descrição ou esquema, volta para revisão. Descrição vinda do servidor é dado não confiável. Nenhuma ferramenta entra ligada.
6. **MCP como servidor**: o que a plataforma já oferece ganha as operações de equipe e fluxo, com as mesmas permissões da API.
7. **Prova sem serviço pago**: servidores de contrato locais e bancos descartáveis.

## Pronto quando

- Para cada integração: um agente faz uma leitura útil, uma ação negada é recusada, a queda do sistema é tratada, e a trilha mostra cada chamada.
- Escrita em API pede aprovação e não se repete ao retomar.
- Tentativas de escrever no banco, ler coluna negada, prender a consulta ou escapar da visão falham.
- Servidor MCP que muda a descrição para dar ordens ao agente é suspenso, e nada acontece.
- Desligar uma integração para os agentes na hora, com motivo na tarefa.
- Os testes de `api59`, `mcp60`, `connectors` e `databases48` passam ou foram migrados com prova equivalente.

## Commit

`feat(integracoes): [165] ligar agentes a APIs, bancos e servidores MCP`
