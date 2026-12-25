# 116 · Governança e modo de emergência

- Estado: validada localmente em 2026-12-25T09:22:02-03:00.
- Menu: Administração → Governança e emergência.

## Parar

- Escopos: todo o projeto, setor, agente, fornecedor ou ferramenta.
- **Drenar** deixa terminar o que está rodando. **Interromper** solta agora e lista o que precisa ser conferido.
- Operações ou Produto param. "Ver alcance" mostra o efeito antes.
- Consulta continua. Cancelar e revogar também continuam.

## Onde o bloqueio vale

| Entrada | Ponto de conferência |
|---|---|
| Portal e operações internas | `admin.manage` |
| REST, GraphQL, kits e MCP | `service40.session` |
| Demandas e fila | `backlog.execute`, `jobs.manage`, worker em `gov116.admit` |
| Perguntas de IA, chat e avaliação | `obs103.ask` |
| A2A de entrada | `a2a111.serve` |
| Webhook de entrada | recebe e guarda; processa na retomada |
| Envios pendentes | webhooks, GLPI, A2A, telemetria, conectores e Google, no momento do envio |

## Retomar

1. Confira cada efeito incerto: repetir, já concluído ou descartar.
2. Outra pessoa de Operações ou Produto autoriza.
3. Cada trabalho volta uma vez. Se outra parada ainda cobre, continua retido.

## Fornecedor

- Suspensão, revogação e validade são conferidas de novo a cada tentativa, não só ao enfileirar.
- Os termos têm revisão humana por finalidade. Aprovar o fornecedor registra a leitura; cada finalidade pode ser recusada à parte.
- O teto de custo do fornecedor também é conferido na saída.

## Autonomia

- Níveis: observar, sugerir, executar após aprovação, executar automaticamente.
- A política combina ação, risco, ambiente, classe, agente e setor. Vale a mais restritiva. Sem política, só observa.
- Risco alto e dado sensível sempre pedem aprovação humana, mesmo com política ou exceção.
- Exceção dura até sete dias, tem motivo, aprovação de outra pessoa e contagem de uso.
- "Simular política" compara antes e depois sem gravar.

## Verificação

```sh
sh tests/suite.sh auto116 jobs gov116 tela116.mjs
```

Observado: Autoria parou com um trabalho em curso. Portal, REST, GraphQL, MCP, A2A, chat e webhooks recusaram ou guardaram o pedido. O trabalho de Operações terminou e Boreal seguiu. Na retomada o trabalho concluiu uma vez. Com o fornecedor suspenso e depois revogado, três novas tentativas e uma rota nova não fizeram nenhuma chamada ao simulador.

`tests/jobs.py` falhava desde a etapa 82. O teste esperava saída de especialidades que a fila não aceita. Foi corrigido.

## Limites

- "Global" vale para um projeto e um ambiente. Parar Aurora não para Boreal, por causa do isolamento entre organizações.
- Conversão de áudio, vídeo e RAG já iniciada termina o passo atual. Novos pedidos param.
- Módulos anteriores à etapa 85 só oferecem a lista durante a parada; prévias também ficam bloqueadas.
- Todos os destinos do ensaio são simuladores em loopback.
- Fornecedor aprovado antes desta etapa precisa de nova leitura de termos para voltar a receber dados.

## Reversão

Encerre as paradas e reverta o commit. Trabalho retido volta com "Retomar" na fila.
