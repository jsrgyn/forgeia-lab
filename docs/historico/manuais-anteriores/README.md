# Manuais do ForgeIA Lab

Guias para quem nunca usou a plataforma, escritos a partir do código das etapas 31 a 118. Todos os dados são fictícios: organizações Aurora (Fábrica de Software) e Boreal (Agência de Marketing), pessoas Ana, Lia, Rui, Carla, Davi, Bia, Eva, Bruno, Ivo e Teo. Nenhum guia contém token, senha ou dado de cliente.

Situação em 25/12/2026, conforme o [ensaio da etapa 117](../evolucao-87-118/etapa-117.md): simulação **apta para ensaio**, homologação **pendente** e produção **bloqueada**. Documentar um procedimento não autoriza executá-lo em produção.

## O que você quer fazer?

| Tarefa | Guia | Exercício |
|---|---|---|
| **Parar tudo em uma emergência** | [39 · Emergência](39-colaboracao-governanca.md#parar-tudo-em-uma-emergência) | — |
| Instalar e abrir o portal | [01](01-instalacao-simulacao.md) | — |
| Subir homologação ou preparar produção | [02](02-homologacao.md) · [03](03-producao.md) | — |
| Cadastrar pessoas, setores e perfis | [Usuários](usuarios.md) · [Perfis](perfis.md) · [04](04-primeira-administracao.md) · [05](05-equipe-virtual.md) | — |
| Preparar agentes e especialistas | [32](32-especialistas.md) · [17](17-personas.md) | [2](../../tutoriais/dba-mysql57.md) |
| Dar conhecimento e consultas a um agente | [RAG](rag.md) · [Editor SQL](editor-sql.md) | [1](../../tutoriais/primeira-resposta-com-fonte.md) · [4](../../tutoriais/sql-ate-ferramenta.md) |
| Planejar requisitos, quadro e cronograma | [33](33-produto-planejamento.md) | [7](../../tutoriais/primeiro-projeto.md) |
| Testar, empacotar e publicar código | [34](34-integracao-entrega.md) | [8](../../tutoriais/primeiro-pipeline.md) |
| Aprovar qualidade e cuidar de segurança | [35](35-qualidade-seguranca.md) | [15](../../tutoriais/fornecedor-e-auditoria.md) |
| Atender chamados e ligar ao GLPI | [36](36-atendimento.md) | [9](../../tutoriais/primeiro-atendimento-glpi.md) |
| Avaliar respostas de IA e controlar gasto | [37](37-ia-observada.md) | [10](../../tutoriais/primeira-avaliacao.md) a [14](../../tutoriais/orcamento-e-cache.md) |
| Guardar memória e ver impacto no ERP | [38](38-memoria-grafo-impacto.md) | — |
| Conversar, delegar e reutilizar | [39](39-colaboracao-governanca.md) | — |
| Montar relatório e painel de TV | [40](40-relatorios-paineis.md) | [16](../../tutoriais/primeiro-relatorio.md) |
| Saber o que cada integração faz | [41](41-catalogo-integracoes.md) | [12](../../tutoriais/opentelemetry.md) · [13](../../tutoriais/ragas-promptfoo.md) |
| Andar pela plataforma, ver a situação dos serviços | [Navegação](navegacao.md) | — |
| Achar um campo ou botão | [31](31-referencia-operacoes.md) | — |

## Comece pela sua função

| Função | Primeiro | Depois |
|---|---|---|
| Solicitante | [36 · Pedir e acompanhar](36-atendimento.md#pedir-e-acompanhar) | — |
| Autoria | [33](33-produto-planejamento.md) | [34](34-integracao-entrega.md), [37](37-ia-observada.md) |
| Produto | [33](33-produto-planejamento.md) | [35](35-qualidade-seguranca.md), [40](40-relatorios-paineis.md) |
| Engenharia | [34](34-integracao-entrega.md) | [38](38-memoria-grafo-impacto.md), [32](32-especialistas.md) |
| QA | [35](35-qualidade-seguranca.md) | [37](37-ia-observada.md) |
| Suporte | [36](36-atendimento.md) | [32](32-especialistas.md) |
| Operações | [15](15-operacao-continua.md) | [39](39-colaboracao-governanca.md), [37](37-ia-observada.md) |

Em todos os módulos: escreva o nome na busca do topo e escolha a tela. Veja [Navegação](navegacao.md). Um conflito 409 quer dizer que alguém gravou antes: clique em **Atualizar módulo** e repita. O histórico fica em **Auditoria**, no fim da tela.

## Índice por função das etapas 31–80

| Se você é… | Comece por | Depois |
|---|---|---|
| Operador do laboratório (instala e mantém) | [01 · Instalação e simulação](01-instalacao-simulacao.md) | [02 · Homologação](02-homologacao.md), [15 · Operação contínua](15-operacao-continua.md), [14 · Portabilidade e recuperação](14-portabilidade-recuperacao.md) |
| Operador autorizado de produção | [03 · Produção](03-producao.md) | [15 · Operação contínua](15-operacao-continua.md) |
| Administrador da organização (Ana, Bia) | [04 · Primeira administração](04-primeira-administracao.md) | [05 · Equipe virtual](05-equipe-virtual.md), [06 · IA e conhecimento](06-ia-conhecimento.md) |
| Produto, Engenharia, QA e Operações | [07 · Processos e aprovações](07-processos-aprovacoes.md) | [10 · Fábrica ao vivo](10-fabrica-animada.md) |
| Responsável por integrações | [08 · Ferramentas e conexões](08-ferramentas-conexoes.md) | [09 · Comunicação](09-comunicacao.md), [13 · Webhooks e n8n](13-webhooks-n8n.md) |
| Desenvolvedor de cliente externo | [11 · API REST e GraphQL](11-api-rest-graphql.md) | [12 · MCP](12-mcp.md), [13 · Webhooks e n8n](13-webhooks-n8n.md) |
| Suporte | [13 · Webhooks e n8n](13-webhooks-n8n.md) (entrada de incidentes) | [08 · Suporte e logs](08-ferramentas-conexoes.md#6-suporte-e-logs-etapa-51) |
| Quem procura um recurso específico | [16 · Inventário de recursos](16-inventario-recursos.md) | — |

## Guias 01 a 16

| Nº | Guia | Assunto |
|---|---|---|
| 01 | [Instalação e simulação](01-instalacao-simulacao.md) | Cópia limpa, ferramentas, build, migrações, dados de demonstração, login inicial, parada sem perda |
| 02 | [Subir homologação](02-homologacao.md) | Perfil staging, segredos por referência, convite do dono, saúde, primeira demanda, QA, rollback |
| — | [Entrada, contas e dono](acesso.md) | Convite único, entrada, senha, sessões, recuperação e propriedade da instância |
| 03 | [Subir produção](03-producao.md) | Guia para operador autorizado; comandos de leitura separados dos que alteram estado; critérios de interrupção |
| 04 | [Primeira administração](04-primeira-administracao.md) | Organização, estrutura, setores, perfis, regras, teste com operador e aprovador distintos |
| — | [Fábrica, escritórios e setores](estrutura.md) | Fuso, responsáveis, substituto, férias, mudar de lugar e inativar |
| — | [Roteiro de implantação](roteiro-implantacao.md) | Próximo passo, criar e voltar, prontidão da fábrica e modelos prontos |
| 05 | [Equipe virtual](05-equipe-virtual.md) | Maria, João, líder, orquestrador, ferramentas, fila, pausa, transferência, inativação |
| 06 | [IA e conhecimento](06-ia-conhecimento.md) | Conexões simuladas, modelo local, perfis, políticas, memória, regras, skills, biblioteca editorial |
| 07 | [Processos e aprovações](07-processos-aprovacoes.md) | Demanda de ponta a ponta, revisão, QA, pacote semanal, rollback simulado, montar processo, Agência de Marketing |
| 08 | [Ferramentas e conexões](08-ferramentas-conexoes.md) | Fichas de cada integração: bancos, Git, serviços, design, QA, suporte, BI, runtimes |
| 09 | [Comunicação](09-comunicacao.md) | E-mail, notificações, Web Push (ausente), WhatsApp, SMS; push de notificação × git push |
| 10 | [Fábrica ao vivo](10-fabrica-animada.md) | Salas, situações, passagens de trabalho, linha do tempo, reprodução, reconexão, acessibilidade e modo TV |
| 11 | [API REST e GraphQL](11-api-rest-graphql.md) | Clientes com escopo, token, consultas, alterações, paginação, idempotência, erros |
| 12 | [MCP](12-mcp.md) | Servidor MCP, cliente compatível, ferramentas, recursos, bloqueio sem escopo, revogação |
| 13 | [Webhooks e n8n](13-webhooks-n8n.md) | Entrada e saída assinadas, repetição segura, exemplo de incidente até a versão |
| 14 | [Portabilidade e recuperação](14-portabilidade-recuperacao.md) | Exportação, importação, promoção, transfer37, backup e restauração |
| 15 | [Operação contínua](15-operacao-continua.md) | Logs, métricas, falhas, worker, atualização, retorno de versão, checklist diário |
| 16 | [Inventário de recursos](16-inventario-recursos.md) | Rotas, menus, módulos, comandos, variáveis e lacunas cruzados com os guias |

## Guias anteriores reaproveitados

| Documento | Quando usar |
|---|---|
| [docs/MANUAL.md](MANUAL.md) | Conceitos e telas das etapas 11–30 (pilha `lab-ciclo`, porta 4175) |
| [docs/refatoracao/manual.md](../refatoracao/manual.md) | Procedimentos de administração da pilha 11–30 |
| [docs/recuperacao.md](recuperacao.md) | Inicialização e recuperação da VM no macOS |
| [docs/decisoes.md](../../decisoes.md) | Papéis, aprovações e separação de funções |
| [docs/ciclo-3/etapa-NN.md](../ciclo-3/) | Registro técnico de cada etapa do ciclo 3 |

## Convenções de situação

Os guias usam as classes abaixo para indicar o que foi verificado.

- **Real no laboratório:** executado e testado localmente.
- **Contrato local:** adaptador implementado e validado contra contrato local; integração externa não verificada.
- **Intercâmbio por arquivo:** importa ou exporta arquivo, sem chamada ao produto.
- **Simulado:** reproduzido por simulador local.
- **Dependente de plano:** requer plano ou edição comercial do fornecedor.
- **Ausente:** não existe no código.
- **Não testado:** descrito a partir do código, sem execução no ensaio.

## Ciclo 4 por função e área

Quem configura começa nos guias 17 a 21. Autoria e revisão usam 22 a 29. Operações e auditoria consultam o [inventário 30](30-inventario.md) e a [decisão por área](../ciclo-4/etapa-79.md).

| Procedimento | Área ou módulo |
|---|---|
| [17 · Personas, habilidades e kits](17-personas.md) | Personas e kits |
| [18 · Planos e revisão cruzada](18-planos.md) | Orquestração |
| [19 · Conexões e ferramentas de API](19-apis.md) | Central de APIs |
| [20 · Servidor local e MCP Builder](20-central-mcp.md) | Central MCP |
| [21 · Provedores, cotas e orçamento](21-gateway.md) | Gateway de IA |
| [22 · Revisão e guia de estilo](22-texto.md) | Revisão de texto |
| [23 · Imagem, marca e exportação](23-imagens.md) | Estúdio de imagem |
| [24 · Vídeo, som e legendas](24-midia.md) | Vídeo local |
| [25 · Modelos de documentos e arquivos](25-documentos.md) | Documentos locais |
| [26 · Análise e execução técnica isolada](26-tecnicas.md) | Ferramentas técnicas |
| [27 · Programação e Design](27-programacao-design.md) | Programação e Design |
| [28 · Marketing, Social e Vendas](28-campanha.md) | Campanha |
| [29 · Dados, Finanças, Operações, Jurídico e Direção](29-gestao.md) | Gestão |

## Ciclo 81–86 · conhecimento, especialistas e bibliotecas

Siga primeiro os [tutoriais](../../tutoriais/README.md). A parte técnica está em [docs/tecnica](../../tecnica/README.md).

| Você quer… | Guia |
|---|---|
| Criar uma base e obter resposta com fonte | [RAG](rag.md) |
| Cadastrar e atualizar fontes | [Bases de conhecimento](bases-conhecimento.md) |
| Ajustar dimensão, trechos e busca | [Embeddings](configuracao-embeddings.md) |
| Liberar conhecimento a um agente | [Vínculos](vinculacao-rag-agentes.md) |
| Comparar buscas antes de liberar | [Playground](playground-rag.md) |
| Descobrir por que nada foi encontrado | [Diagnóstico](diagnostico-rag.md) |
| Revisar riscos e acessos | [Segurança do conhecimento](seguranca-conhecimento.md) |
| Definir como o agente trabalha | [Personalidades](personalidades-agentes.md) · [Especializações](especializacoes.md) · [Competências](competencias.md) |
| Preparar especialistas em banco | [Agentes DBA](agentes-dba.md) |
| Medir e escolher especialistas | [Avaliação](avaliacao-agentes.md) · [Roteamento](roteamento-por-competencia.md) |
| Decidir o que espera por você | [Minhas atividades](atividades.md) |
| Ver, baixar e decidir sobre um arquivo | [Arquivos produzidos](arquivos.md) |
| Entender o que um agente fez e onde falhou | [Monitor de agentes](monitor-agentes.md) |
| Escrever e publicar documentos | [Editor de texto](editor-markdown.md) |
| Criar páginas React e aplicativos React Native com agentes | [React e React Native](react-e-react-native.md) |
| Escrever, publicar e liberar consultas | [Editor SQL](editor-sql.md) · [Biblioteca SQL](biblioteca-sql.md) |
| Ler arquivos, OCR, REST, SOAP e criar landing page | [Arquivos e contratos](arquivos-ocr-contratos.md) |
| Conectar Google Drive e Workspace | [Google Workspace](google-workspace.md) |
| Levar conhecimento a outro projeto | [Transferência](transferencia-conhecimento.md) |
