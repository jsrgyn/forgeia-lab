# Estados e repetição

A seta indica a ordem. O ponto separa resultados possíveis.

## Situações de cada item

| Item | Onde | Situações |
|---|---|---|
| Demanda | Demandas | veja [Transições da fila](transicoes.md) |
| Trabalho de agente | Execuções | veja [Trabalhos dos agentes](#trabalhos-dos-agentes) |
| Agente | Agentes | Rascunho → Em avaliação → Ativo · Pausado · Encerrando · Inativo |
| Fluxo | Modelos de processo | Rascunho → Em uso · Pausado · Encerrado |
| Corrida de fluxo | Modelos de processo | Executando · Pausada → Concluída · Recusada · Parada · Cancelada |
| Arquivo produzido | Arquivos produzidos | Aguardando decisão → Em revisão → Aprovado · Ajustes pedidos · Reprovado · Substituído |
| Base de conhecimento | Bases de conhecimento | Sem documento → Indexando → Ativa · Precisa indexar · Falha ao indexar · Desativada |
| Vínculo de conhecimento | Bases de conhecimento | Espera aprovação → Em vigor → Encerrada |
| Execução de integração | Integração e entrega | Na fila → Executando → Aguardando aprovação → Pacote aprovado · Recusada · Concluída · Reprovada · Indisponível · Cancelada |
| Ambiente temporário | Integração e entrega | Solicitado → Ativo → Encerrando → Encerrado · Expirado · Falhou · Cancelado |
| Plano de infraestrutura | Integração e entrega | Planejado → Autorizado → Aplicado · Substituído |
| Publicação | Integração e entrega | Preparada → Autorizada → Em andamento → Ativa · Pausada · Interrompida · Revertida · Substituída |
| Defeito | Qualidade e evidências | Aberto → Corrigido → Fechado · Reaberto |
| Prompt | Prompts | Aguardando avaliação → Em revisão → Aprovada · Devolvida |
| Fornecedor | Segurança e privacidade | Em revisão → Aprovado · Recusado; Aprovado → Revogado. Vence pela data |
| Chamado | Chamados | Aberto · Em atendimento · Pendente · Resolvido · Fechado |
| Problema | Incidentes e mudanças | Em investigação → Erro conhecido → Encerrado |
| Envio ao GLPI | Incidentes e mudanças | Pendente → Enviando → Enviado |
| Mudança de serviço | Incidentes e mudanças | Proposta → Aprovada · Recusada; Aprovada → Aguardando revisão → Revisada |
| Memória | Memória | Proposta → Em revisão → Aprovada · Contestada · Expirada · Revogada · Esquecida |
| Tarefa de agente de fora | Acesso externo à plataforma | Na fila → Acompanhando → Encerrada · Retida · Cancelada · Falhou |
| Reserva de gasto | Custos | Reservada → Conciliada · Liberada · Sem resposta |
| Relatório | Relatórios | Rascunho → Em revisão → Aprovada · Devolvida; Aprovada → Publicada → Substituída |
| Versão do catálogo | Ferramentas e habilidades | Em revisão → Aprovada · Devolvida; Aprovada → Revogada |
| Instalação do catálogo | Ferramentas e habilidades | Ativa → Retirada |
| Pedido de ação de agente | Autonomia e emergência | Registrado · Sugerido · Aguardando aprovação → Executando → Executado · Recusado · Falhou |
| Parada | Autonomia e emergência | Ativa → Encerrada |

Uma execução de integração sem estágio de aprovação termina em Concluída. A memória aprovada aparece na tela como Vigente, e a expirada, como Vencida.

## Trabalho dos setores

O trabalho anda por trechos, um por setor. O código está em [percurso.py](../../apps/api/percurso.py). A [fila de demandas](transicoes.md) não muda por causa dele.

| Situação do trecho | O que falta | Próxima |
|---|---|---|
| Chegada | a pessoa responsável pelo setor receber | Espera ou Recusado |
| Espera | equipe ou fluxo do setor que possa começar | Escolha ou Fazendo |
| Escolha | o orquestrador do setor dizer quem faz | Fazendo |
| Fazendo | a equipe ou o fluxo entregar | Revisão ou Pessoa |
| Revisão | o parecer, item por item | Pessoa, ou Espera para corrigir |
| Pessoa | aprovar, devolver ou reprovar | Concluído, Espera ou Recusado |

- O trabalho tem cinco situações: Triagem, Andando, Concluído, Recusado e Cancelado.
- Recusar a passagem devolve o trabalho ao setor anterior. No primeiro setor, o trabalho termina.
- O parecer vale só para a entrega conferida, e cai se quem conferiu também fez. Item não conferido deixa o parecer sem conclusão.
- A mesma chave de entrada não cria dois trabalhos.
- Quem pede não aprova. Quando não resta ninguém para decidir, o cartão e o aviso dizem isso.

## Trabalhos dos agentes

| Situação | Significado |
|---|---|
| `fila` | espera uma vaga |
| `executando` | um executor tem a posse |
| `pausado` | uma pessoa pausou |
| `aguardando` | o agente tem uma dúvida, ou falta provedor apto. A falta de provedor não gasta tentativa |
| `falhas` | as três tentativas acabaram; Operações pode mandar reprocessar |
| `respondido` | a dúvida do agente foi respondida em outra versão da demanda |
| `concluído` | a entrega está gravada |
| `cancelado` | encerrado sem entrega |

- Na simulação são três vagas, duas comuns e uma de emergência, com uma por especialidade. Isso mantém os ensaios iguais a cada vez.
- Em homologação e produção, o dono define as vagas da instalação, por fábrica, setor, conexão e ferramenta. A especialidade não limita nada.
- As vagas são contadas no banco e valem para a soma dos executores.
- Quem espera pessoa, vídeo, lote ou limite do provedor não ocupa vaga.
- Pedidos iguais em curso são juntados quando o ajuste **Reaproveitar resposta igual** está ligado. O segundo espera a resposta do primeiro.
- Banco que falha dentro de um trabalho devolve o trabalho à fila. Gravação recusada cinco vezes também.
- A posse dura 8 segundos e é renovada a cada segundo.
- São três tentativas, com espera de 2 e de 4 segundos.
- Permissão, regras e parada são conferidas ao começar e antes de gravar.
- O trabalho fixa a ficha e as fontes por versão e hash. Outra versão da demanda encerra a reserva antiga.

## O que impede efeito repetido

| Situação | Proteção |
|---|---|
| Dois cliques ou tela desatualizada | Versão esperada. O segundo pedido recebe 409 |
| O mesmo evento de integração ou do GLPI chega duas vezes | Identificador da entrega. A resposta é a da primeira |
| Resposta perdida depois da gravação no GLPI | Marca no texto enviado, conferida antes de repetir |
| Delegação a agente de fora sem resposta | Identificador da mensagem. A tarefa é consultada antes de criar outra |
| Executor cai no meio do trabalho | Posse com prazo. Outro assume e o efeito é gravado uma vez |
| O mesmo pedido de ação de um agente | Chave para não repetir |
| Pergunta igual à IA | Cache opcional, com chave por acesso e versão |

## Autorização presa ao conteúdo

Plano de infraestrutura, publicação, prompt, pacote, arquivo produzido e cartão de agente guardam um hash. Se o conteúdo muda, a autorização deixa de valer.
