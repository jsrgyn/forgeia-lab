# 111 · Comunicação externa A2A e MCP

- Estado: validada localmente em 2026-12-25T06:22:12-03:00.
- Menu: Administração → Agentes externos (A2A).
- Protocolo: Agent2Agent 1.0, conforme a especificação oficial v1.0.1 (Apache 2.0), ligação JSON-RPC 2.0. Conferido em 25/12/2026.

## Entregue

- `apps/api/a2a111.py`: adaptador opcional, com código próprio e sem dependência nova.
- Saída: cadastro, leitura do cartão, aprovação por outra pessoa, delegação, consulta, resposta a pedido de dados e cancelamento.
- Entrada: `/.well-known/agent-card.json` e `POST /a2a/{projeto}` pelo portal, com credencial por agente.
- `apps/api/peer111.py`: dois agentes locais de contrato, só em loopback e só na simulação.

## Capacidades

| Recurso | Situação |
|---|---|
| Cartão, SendMessage, GetTask, ListTasks e CancelTask | Atendidos |
| Texto | Atendido |
| Streaming, avisos por webhook, cartão estendido, arquivos | Recusados com o erro do protocolo |
| gRPC e HTTP+JSON | Não oferecidos |
| Assinatura do cartão | Não conferida; o cartão é fixado por hash |

## Regras

- Nenhum agente é habilitado sozinho. Mudança no cartão suspende o uso até nova revisão.
- O texto passa pela porta única de saída. Dado pessoal marcado como público é bloqueado.
- Há limite de classe, competência, prazo, tarefas por dia e custo. Preço desconhecido com teto impede o envio.
- Delegação com escopos ou função é recusada nos dois sentidos.
- A resposta externa é tratada como dado. Ela não aciona ferramenta nem aprova nada.
- A2A delega trabalho a outro agente. MCP oferece ferramenta ao ForgeIA. As permissões são separadas.

## Verificação

```sh
sh tests/suite.sh a2a111 host:http111 tela111.mjs
```

Observado: descoberta, entrega, recusa, pedido de dados, evento repetido, evento atrasado, resposta perdida sem tarefa duplicada, prazo vencido, cancelamento, suspensão com envio na fila, cartão alterado e isolamento entre credenciais.

## Limites

- Houve apenas teste de contrato, com dois agentes locais escritos neste laboratório. Não houve teste com o SDK oficial nem com agente de terceiros.
- A conexão HTTPS com agente externo existe no código, mas fica bloqueada na simulação e não foi exercitada.
- Para uso real falta guardar a credencial de saída no cofre. Hoje só o contrato local recebe credencial.
- A consulta de estado é manual. Não há acompanhamento em segundo plano.

## Reversão

Suspenda os agentes e revogue as entradas na tela. Depois, reverta o commit. Não há migração.
