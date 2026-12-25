# Estados e idempotência

Estados observados no banco da simulação em 25/12/2026.

## Ciclo dos principais itens

| Item | Módulo | Estados |
|---|---|---|
| Execução | Integração e entrega contínuas | Na fila → Executando → Aguardando aprovação → Pacote aprovado · Reprovada · Indisponível · Cancelada |
| Ambiente temporário | Ambientes temporários | Solicitado → Ativo → Encerrando → Encerrado · Expirado · Falhou · Cancelado |
| Defeito | Central de qualidade | Aberto → Corrigido → Fechado |
| Plano de infraestrutura | Infraestrutura | Planejado → Autorizado → Aplicado · Substituído |
| Publicação | Publicações | Preparada → Autorizada → Em andamento → Ativa · Interrompida · Revertida · Substituída |
| Mudança de IA | Publicações | candidato → regressão → sombra → canário → ativo · revertido |
| Prompt | Engenharia de prompts | Em revisão → Aprovada; promoção e revogação ficam por ambiente |
| Fornecedor | Segurança e privacidade | Em revisão → Aprovado → Revogado; vence pela data |
| Problema | Incidentes e problemas | Em investigação → Erro conhecido → Encerrado |
| Envio ao GLPI | Incidentes e problemas | Pendente → Enviando → Enviado |
| Mudança de serviço | Prazos, serviços e mudanças | Proposta → Aprovada → Aguardando revisão → Revisada |
| Memória | Memória e provas | Proposta → Aprovada → Contestada · Expirada · Revogada · Esquecida |
| Tarefa A2A | Agentes externos (A2A) | Na fila → Acompanhando → Encerrada · Retida |
| Reserva de gasto | Custos e orçamento | Reservada → Conciliada · Liberada · Sem resposta |
| Relatório | Relatórios e painéis | Rascunho → Em revisão → Aprovada → Publicada → Substituída |
| Versão do catálogo | Catálogo de recursos | Em revisão → Aprovada → Revogada |
| Pedido de ação | Governança e emergência | Registrado → Sugerido ou Aguardando aprovação → Executando → Executado |
| Parada | Governança e emergência | Ativa → Encerrada |

A fila de demandas tem a [própria matriz](../transicoes.md).

## O que impede efeito repetido

| Situação | Proteção |
|---|---|
| Dois cliques ou tela antiga | Versão esperada; a segunda recebe 409 |
| O mesmo evento de CI ou GLPI chega duas vezes | Identificador da entrega; devolve o resultado da primeira |
| Resposta perdida depois da gravação no GLPI | Marca no texto enviado; confere antes de repetir |
| Delegação A2A sem resposta | Identificador da mensagem; consulta a tarefa antes de criar outra |
| Worker cai no meio do trabalho | Posse com prazo; outro assume e o efeito é gravado uma vez |
| Nenhum provedor apto para a especialidade | Trabalho em `aguardando`, com o motivo, sem gastar tentativa; **retomar** é recusado até haver provedor |
| O mesmo pedido de ação de um agente | "Chave para não repetir" |
| Resposta igual de IA | Cache opcional, com chave por acesso e versão |

## Autorização presa ao conteúdo

Plano de infraestrutura, publicação, prompt, pacote e cartão de agente guardam um hash. Se o conteúdo muda, a autorização deixa de valer.
