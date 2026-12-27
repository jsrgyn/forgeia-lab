# Minhas atividades

- **Público:** quem decide e quem acompanha setores e agentes. Na simulação, Ana, Lia, Rui, Carla e Davi
- **Menu:** Meu trabalho → Minhas atividades
- **Situação:** real no laboratório

A tela junta demandas, execuções, planos, tarefas de plano, delegações e pedidos de ajuste ou revisão de [arquivo](arquivos.md). O número ao lado do nome no menu diz quantas esperam uma decisão sua.

## Passos

1. Abra **Para eu decidir**. Cada linha é uma atividade parada em você.
2. Clique na atividade. Leia **Pedido**, **Resultado**, **Linha do tempo** e **Versão anterior**.
3. Clique na decisão. A tela diz o que vai acontecer e, ao pausar, reprovar ou cancelar, o que já aconteceu e não volta.
4. Escreva o motivo quando for pedido e confirme.

## As três visões

| Visão | O que mostra |
|---|---|
| **Para eu decidir** | O que está parado esperando você |
| **Meus setores e agentes** | O trabalho dos setores, agentes e pedidos pelos quais você responde |
| **Tudo** | Tudo o que o seu acesso alcança |

**Lista** e **Quadro** mostram as mesmas atividades. Os filtros, a busca e a página ficam no endereço: dá para guardar ou mandar o link.

## Situações

As nove situações são as mesmas para todos os tipos. A etapa de origem continua escrita na aba **Pedido**.

| Situação | Demanda | Execução | Plano | Tarefa de plano | Delegação |
|---|---|---|---|---|---|
| **Na fila** | Análise, viabilidade, desenvolvimento, integração ou documentação sem agente trabalhando | fila | Aprovado | fila | Fila |
| **Em andamento** | alguma execução da versão atual em curso | executando | Executando | executando | Executando |
| **Com dúvida** | o agente perguntou | aguardando, com pergunta | — | — | Intervenção humana, com dúvida |
| **Aguardando aprovação** | etapa de revisão, ou o agente já entregou e falta registrar | — | Aguardando aprovação, inicial ou final | revisão | — |
| **Devolvida** | Devolvida | — | Devolvido | fila, com correção pedida | — |
| **Pausada** | Bloqueada por uma pessoa | pausado | Pausado | plano pausado | Pausada |
| **Bloqueada** | falta regra ou dependência, ou falhou | falhas, sem provedor ou retida por parada | Limite atingido ou intervenção humana | falhas, bloqueada ou laço detectado | Falha, limite atingido, ciclo interrompido ou intervenção humana |
| **Finalizada** | Publicada em laboratório | concluído | Entregue | aprovada | Entregue |
| **Cancelada** | Cancelada ou Rejeitada | cancelado | Cancelado | cancelada | Cancelada |

**Ajuste de arquivo** e **Revisão de arquivo** usam as mesmas situações: esperam quem vai corrigir ou revisar e ficam **Com dúvida** quando o agente pergunta.

## Decisões

| Botão | O que acontece |
|---|---|
| **Aprovar** | A atividade segue. A tela pede o que você conferiu |
| **Registrar etapa** | Grava que a sua etapa terminou e passa para a próxima função |
| **Reprovar** | Encerra. Não dá para reabrir |
| **Devolver para revisão** | Volta para quem fez, com o que corrigir. As aprovações dadas deixam de valer |
| **Corrigir e reenviar** | Cria outra versão do plano, que precisa de nova aprovação |
| **Responder dúvida** | A resposta entra nas regras da demanda, em uma versão nova, e o agente recebe o trabalho de novo |
| **Pausar** e **Retomar** | Para e continua. Nada é perdido |
| **Cancelar** | O agente para. Nada mais é entregue, mesmo que a aprovação já tenha sido dada |

Só aparecem os botões que a sua função permite naquele momento. Quando não há botão, a tela diz de quem é a vez. Ninguém aprova o que escreveu.

## Decidir várias de uma vez

Marque a caixa das atividades e escolha **Aprovar**, **Pausar** ou **Retomar as escolhidas**. A caixa só aparece em atividades de baixo risco. São até 20 por vez, do mesmo tipo. Cada uma é conferida em separado e o resultado aparece item a item.

## Prazo e avisos

- **Combinar prazo** fica na ficha da demanda, para Produto e Autoria. Vale também para as execuções dela.
- **Avisos** aparecem no alto da tela quando algo passa a esperar você, quando um agente responde e quando o prazo vence em até dois dias. O aviso não mostra o conteúdo do pedido. Quem responde por um agente também recebe os alertas do [monitor](monitor-agentes.md).

## Quando alguém está fora

Durante um afastamento, o substituto recebe as pendências da pessoa e a tela avisa. Para decidir, ele precisa ter a função que a etapa pede. Quem corrigiu no lugar de outra pessoa também não aprova aquela versão.

## Se algo não der certo

| Mensagem | O que fazer |
|---|---|
| Outra pessoa decidiu antes | Leia o que ela registrou. O seu texto continua na tela, para copiar |
| Atividade não encontrada | Ela não existe ou está fora do seu alcance |
| As regras da demanda aceitam 350 caracteres | Encurte a resposta ou edite as regras em **Demandas** |

Veja também: [Processos e aprovações](07-processos-aprovacoes.md) e [Perfis](perfis.md).
