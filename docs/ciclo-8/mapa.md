# Mapa do que já existe para cada pedido

Etapa 143 · 29/12/2026 · código em `3b3fe43`. A lista completa de telas, operações, rotas e tabelas está no [inventário](inventario.md).

Quase tudo que a plataforma decide fica gravado em `admin_log` (diário que só recebe inclusões). Quando a coluna Tabelas diz “diário”, é ele. Nas colunas de módulos, os nomes são de arquivos em `apps/api`.

## Os 23 pedidos

| Nº | Módulos e código | Tabelas | Telas | Testes | O que atende hoje | O que falta | O que será estendido |
|---|---|---|---|---|---|---|---|
| 1 | `apps/web/src`, `telas.json`, `design49`, `design69` | `people` (preferências) | Todas, 51 no menu | `ui.mjs`, `tela08`, `tela127`, `tela129`, `telas129.mjs`, `janela.mjs` | Menu por categoria, busca, tema claro e escuro, tela de celular | Aparência no estilo de gerenciador de arquivos, visões de TV, tablet e relógio | Casca, folha de estilo e componentes. Os endereços das telas ficam |
| 2 | `connections`, `providers`, `model_profiles`, `routing`, `local_ai`, `sec97` | Diário, `credentials` (chaves de API da própria plataforma) | Conexões e modelos, Escolha automática, Segurança e privacidade | `provedores.py`, `ciclo18`, `ciclo19`, `sec97`, `local19` | Cadastro de conexão, contrato de cinco provedores contra servidor fictício, regra de escolha por alcance, decisão de saída | Cofre, saída de rede, chamada real, modelo local, autenticar e testar | `connections` ganha destino e credencial do cofre; `sec97.egress` passa a emitir o recibo que o serviço de saída exige |
| 3 | `kits57`, `dep100`, `saberes`, `personas88` | Diário | Kits, Personas e especialidades | `kits57`, `dep100`, `personas88` | Kits com instrução, ferramenta e prova simulada | Kit que usa o modelo configurado e entrega arquivo real | O kit escolhe o modelo pela configuração efetiva |
| 4 | `orch58`, `agents`, `jobs`, `scheduler`, `apps/worker` | `jobs`, `queue_members`, `effects`, `agent_facts`, diário | Demandas, Orquestradores, Monitor de agentes | `jobs.py`, `orch58`, `agentes133`, `worker25.sh`, `monitor139` | Fila durável, plano com aprovação, situação de cada agente | Execução com provedor. Hoje o resultado vem do executor simulado | O executor ganha o motor da etapa 154; fila, trava e repetição continuam |
| 5 | `image63`, `movie64`, `video64`, `audio65`, `sound65`, `gateway61` | `files`, `file_blobs`, diário | Texto, imagem, áudio, vídeo e documentos; Arquivos produzidos | `image63`, `video64`, `audio65`, `gateway61`, `arquivos138` | Geração simulada, com versão, custo e aprovação | Geração por provedor | Um adaptador por mídia atrás do mesmo contrato |
| 6 | `ambiente`, `providers`, `fixtures`, `profiles32.py`, `instancia.py` | Todas | Todas | `simulacao141.txt`, `fluxoA117` a `fluxoD117`, `ambiente122`, `roteiros141.mjs` | Fluxo completo com dados inventados, sem rede | Conexão marcada como simulador ao lado das reais | O simulador vira um tipo de provedor no catálogo |
| 7 | `apps/web/src/style.css` e componentes | — | Todas | `tela129`, `telas129.mjs` | Conferência de largura nas telas principais | Regra única de quebra de texto, medida em cada largura | Folha de estilo e conferência automática |
| 8 | `roster`, `structure`, `orch58`, `kits57`, `designer` | `agent_nodes`, `nodes`, diário | Agentes; Fábrica, escritórios e setores; Modelos de processo | `structure13`, `roster17`, `agentes133`, `orch58` | Equipe na estrutura, chefe, líder e orquestrador | Equipe que executa, com a saída de um como entrada do outro | O nó do tipo Equipe ganha tarefas e processo |
| 9 | `roster`, `personas88`, `profiles83`, `profissoes`, `prompt104`, `kits57` | Diário | Agentes, Personas e especialidades, Prompts | `personas88`, `profiles83`, `prompt104`, `agentes133` | Papel, personalidade, competência, versões | Temperatura, delegação, modo verboso, YAML, saída estruturada e entrada humana por tarefa | Ficha do agente e ficha da tarefa. O modo verboso já entra na configuração por escopo |
| 10 | `orch58`, `delegation`, `designer` | Diário | Orquestradores (Planos, Delegações), Modelos de processo | `orch58`, `ciclo23`, `selection12` | Plano por área com dependências | Processo sequencial ou hierárquico iniciado com entradas do caso | `orch58` |
| 11 | `library`, `kits57`, `tools67`, `adapters46`, `databases48`, `api59` | Diário | Ferramentas e habilidades, Sistemas e APIs, Dados e SQL | `tech67`, `mcp43`, `databases48`, `api59`, `adapters46` | Ferramenta com permissão, execução isolada, banco de leitura, API fictícia | Busca, arquivo e API reais; ferramenta própria com permissão desenhada | `library` e `tools67`. A lista permitida é resolvida por escopo |
| 12 | `mem107`, `memories`, `rag81`, `retrieval81`, `bindings82`, `saberes`, `graph108` | `conteudo107`, `rag81`, `memory68`, diário | Memória, Bases de conhecimento, Mapa de conhecimento | `mem107`, `memoria141`, `rag81`, `rag82`, `saberes134`, `graph108` | Memória curta e longa com revisão e esquecimento; busca textual e por vetor de termos | Alcance por setor, equipe, agente e orquestrador; embedding de modelo; índice vetorial | `mem107` e `rag81`, com o setor de origem |
| 13 | `routing`, `model_profiles`, `gov116`, `fin112`, `prompt104` | Diário | Escolha automática, Conexões e modelos, Autonomia e emergência, Custos | `ciclo18`, `ciclo22`, `gov116`, `fin112`, `prompt104` | Regra por alcance, teto por organização, setor e agente, reaproveitamento | Uma só resposta para “que valor vale aqui e quem definiu” | Configuração por escopo (etapa 144) sobre essas regras |
| 14 | `designer`, `durable`, `gov116` (automações) | Diário, `event_outbox` | Modelos de processo, Execuções, Autonomia e emergência | `ciclo26`, `auto116`, `wait25`, `crash25`, `react136` | Etapas, espera, retomada depois de queda | Rota por resultado, escuta, ramificação e equipe dentro da etapa | `designer` |
| 15 | `orch58`, `delegation`, `chat110`, `skills`, `peer111` | Diário | Orquestradores, Conversas, Ferramentas e habilidades | `orch58`, `chat110`, `ciclo20`, `a2a111` | Divisão do trabalho por área, salas, habilidade por alcance | Decidir quando dividir; habilidade e persona por etapa | `orch58`, `skills` |
| 16 | `connectors`, `api59`, `databases48`, `mail44`, `mail_transport44`, `service40`, `webhooks41`, `notify45`, `peer111` | Diário, `event_outbox` | Sistemas e APIs, Acesso externo à plataforma, Mensagens | `connectors39`, `api59`, `mail44`, `transport44`, `webhooks41`, `mcp43` | Contratos contra serviço fictício local, com registro e repetição | Serviço real, navegador, Slack | Todos passam pelo serviço de saída (etapa 145) |
| 17 | `sec97`, `motor103`, `gov116`, `obs103` | Diário | Segurança e privacidade, Rastros de IA, Autonomia e emergência | `sec97`, `resiliencia117`, `falhas141`, `obs103` | Dado pessoal retirado, instrução maliciosa recusada, repetição com limite, parada de emergência | As mesmas proteções na chamada real, dos dois lados | `sec97` |
| 18 | `profiles32.py`, `instancia.py`, `recovery38.py`, `situacao`, `ops90`, `ci93`, `env95`, `fin112`, `bi113` | `heartbeat`, `jobs`, diário | Roteiro de implantação, Cópia e recuperação, Integração e entrega, Custos | `ops90`, `ci93`, `env95`, `status127`, `operacoes131`, `recupera141` | Três ambientes, cópia, monitoramento, custo por origem | Alerta e retorno com serviço real; preparo para nuvem | `situacao`, `ops90` |
| 19 | `designer`, `chat110`, `kits57`, `durable` | Diário | Modelos de processo, Conversas | `chat110`, `ciclo26` | Conversa com decisão e ata; processo com aprovação longa | Protótipo rápido por equipe; conversa que para quando converge | `chat110`, `orch58` |
| 20 | Todos | Todas | Todas | `menu127`, `docs118`, `guarda142`, `inventario143` | Uma tela por assunto, com endereço antigo redirecionado | Prova, no fim do ciclo, de que nada sumiu | O inventário é conferido na etapa 171 |
| 21 | `fabricas`, `access`, `structure`, `people`, `perfis`, `matriz`, `selection`, `qual96` | `factories`, `lab_orgs`, `nodes`, `members`, `grants_lab`, `agent_nodes` | Fábrica, escritórios e setores; Perfis e permissões | `matriz125`, `rls.py`, `estrutura132`, `selection12` | Fábricas isoladas pelo banco; alcance da pessoa por setor | Setor isolado também para o agente; custo de quem cuida de um só setor; agente que revisa outro | Configuração e isolamento (144), revisão por agente (167) |
| 22 | `ambiente`, `profiles32.py`, `environment32`, `instancia.py`, `lab32` | Todas | Cópia e recuperação, Roteiro de implantação | `ambiente122`, `essencial122`, `zerar121`, `descartavel120.sh` | Os três ambientes, com regras próprias | Conexão real nos dois últimos | Serviço de saída por ambiente |
| 23 | `docs`, `README.md` | — | Guia de cada tela | `docs118`, `guarda142`, `manual142`, `tutoriais118.mjs` | Um manual por tela, conferido por teste | Manuais do que este ciclo acrescentar | A cada etapa, o manual da área |

## Dois módulos no mesmo assunto

Nenhum é removido nesta fase. A coluna Destino diz qual recebe o que é novo. Unificação só acontece com destino e prova, como manda a decisão 6.

| Par | Diferença real | Destino |
|---|---|---|
| `mem107` e `memories` | `mem107` guarda lembranças de pessoas e equipes, com revisão, prazo e esquecimento. `memories` só consulta documentos já aprovados do projeto e não grava texto | O que o agente aprende vai para `mem107`. `memories` continua como consulta aos documentos aprovados (etapa 161) |
| `orch58` e `delegation` | `orch58` monta plano, executa e revisa. `delegation` registra posse, pausa e transferência de responsabilidade entre agentes | Equipe e processo estendem `orch58`. A delegação durante a tarefa usa as regras de `delegation` (etapas 157 e 160) |
| `gateway61` e `connections` | `gateway61` é a fila de mídia simulada, com ativos. `connections` cadastra a conexão com o provedor e testa o contrato | Conexão e credencial ficam em `connections`. A fila de `gateway61` passa a chamar a conexão (etapas 150 e 155) |
| `connectors` e `api59` | `connectors` tem conectores declarados e versionados, só para o serviço fictício. `api59` importa OpenAPI e Postman e gera ferramentas | API real entra por `api59`. `connectors` fica com os conectores declarados (etapa 165) |
| `rag81` e `bindings82` | O primeiro guarda e busca; o segundo decide que base cada agente usa | Continuam separados; os dois usam o setor de origem |
| `gov116`, `fin112`, `routing` e `skills` | Cada um resolve o alcance do seu jeito e com a sua lista | A resposta única é a da configuração por escopo. As regras de cada um continuam valendo |

## Alcances de hoje

| Módulo | Níveis | Como decide |
|---|---|---|
| `routing` | Da sessão ao padrão, 9 níveis | Mais específico vence |
| `skills` | Organização, Fábrica, Setor, Processo, Etapa, Evento, Perfil, Agente | Mais específico vence, por finalidade |
| `bindings82` | Da instância à sessão, 19 níveis | Mais específico vence; fonte obrigatória e negativa somam |
| `gov116` | Políticas e limite do cadastro do agente | Mais restritivo vence |
| `fin112` | Organização, Setor, Funcionalidade, Fornecedor, Agente, Tarefa, Sessão | Todos os tetos valem; manda o menor saldo |
| `mem107` | Pessoal, Equipe, Projeto | Quem lê precisa estar no alcance |
| `rag81` | Agente de origem ou ligação aprovada por agente, setor ou processo | Sem ligação, não consulta |
