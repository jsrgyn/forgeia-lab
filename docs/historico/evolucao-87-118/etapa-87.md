# 87 · Auditoria de maturidade

- Estado: validada localmente em 2026-12-24T22:22:54-03:00. Envio pendente.
- Revisão base: `a087f4d`, última da etapa 86.
- Escopo: diagnóstico, testes desfeitos ao final e documentação. Nenhum código do produto mudou.

## Conclusão

A base é sólida para simulação: eventos imutáveis, isolamento por organização, separação de funções e 32 suítes aprovadas. Faltam quatro controles que as próximas etapas dependem: portão de qualidade ligado à fila, avaliação de conteúdo antes de promover mudança de IA, controle central de saída de dados e custo com teto executável.

## Rastreio de uma demanda sintética

`tests/maturidade87.py` levou uma ficha da Análise até a Documentação em 0,1 s, com seis pessoas e papéis reais do laboratório.

| Passagem | Pessoa | Observado |
|---|---|---|
| Cadastro, especificação | Lia | autoaprovação recusada (403) |
| Viabilidade | Ana | aprovada |
| Plano, código | Rui | aprovados |
| Integração | Lia | aceita com texto declarado |
| QA | Carla | **aprovada, embora o portão da etapa 50 estivesse Bloqueado por falta de caso obrigatório** |

Esta é a primeira lacuna real da cadeia: a fila e a central de QA não se consultam. A correção pertence à etapa 96.

## Resposta com sucesso técnico e conteúdo errado

No exercício de MySQL 5.7, Ricardo DBA respondeu sem erro técnico e com o mesmo resultado numérico do gabarito, mas usou CTE e função de janela, que o 5.7 não tem. A nota foi 33. André DBA recebeu 100. Tempo de resposta e status não distinguem os dois casos. Por isso saúde técnica e qualidade precisam ser registradas em separado (103 e 105).

## Matriz de requisitos

| Etapa | Já existe | Lacuna | Evidência atual |
|---|---|---|---|
| 88 QA | perfis (83), revisão cruzada (58) | perfis de QA, gabarito protegido, convocação por impacto | `profiles83`, `orch58` |
| 89 Suporte | registro de defeito e módulo de suporte (51) | níveis N1–N3, turnos, transferência | `support51` |
| 90 Segurança e SRE | negativas por papel | perfis e segregação por ambiente | `access14` |
| 91 Engenharia | kit de programação (68) | perfis por tecnologia, ADR versionado | `devkit68` |
| 92 Produto e planejamento | fila com 14 estados | backlog hierárquico, Kanban, Gantt, MS Project | `backlog` |
| 93–95 CI/CD | nenhuma configuração no repositório; importação de resultado do Jenkins | pipelines, YAML, ambientes temporários | busca por arquivos de CI sem resultado |
| 96 Qualidade | casos, execuções, defeitos e portão (50) | ligação com a fila, cobertura e reteste por versão | `qa50` |
| 97 Segurança e LGPD | recusa de segredos, hashes de pacotes | cadastro de fornecedores, saída central, SBOM | `evo.safe` |
| 98 Artefatos | pacotes assinados (57, 86) | registro com digest e retenção | `package78`, `ciclo86` |
| 99 Infraestrutura | três perfis Compose validados | inventário, plano e autorização por hash | `profiles32` |
| 100 Implantação | janela semanal e retorno (37) | canário, sombra e flags | `promotion37` |
| 101–102 GLPI e CMDB | entrada assinada de incidentes (42) | conector, SLA, OLA, CMDB | `inbox42` |
| 103 Observabilidade | `opentelemetry-api`, sem coletor nem SDK | trace por requisição, conectores | `telemetry.py` |
| 104–106 IA | gateway com cotas (61), avaliação por exercício (83) | prompts versionados, casos de ouro, comparação | `gateway61` |
| 107–109 Conhecimento | memória aprovada (68), RAG (81) | ciclo de vida, grafo, impacto | `rag82` |
| 110–111 Colaboração | delegação entre personas (58), MCP (43, 60) | chat, A2A | `central60` |
| 112 Custos | créditos simulados e reserva (21, 61) | tarifas versionadas, teto por requisição, cache | `gateway61` |
| 113 Relatórios | BI com consultas fixas (52) | catálogo de métricas, construtor, dashboards | `bi52` |
| 114–115 Portal e catálogo | pacote ZIP (57) | portal do solicitante, catálogo interno | `package78` |
| 116 Governança | pausa por kit (57) | políticas de autonomia e parada de emergência | `orch58` |
| 117–118 Ensaio e entrega | recuperação (38) | fluxos A a D e guias por ambiente | `recovery38` |

## Arquitetura atual

```mermaid
flowchart LR
    P[Pessoa] --> W[web 4232]
    X[Cliente API ou MCP] --> W
    W --> A[api]
    A --> D[(PostgreSQL · 25 tabelas)]
    K[worker] --> D
    A --> S[(data48 · leitura)]
    A --> O[office66 · sem rede]
    A --> T[tools67]
    A --> M[mcp60]
    A -.->|simulado| F[Fornecedores de IA]
    A -.->|simulado| G[Google Workspace]
    A -.->|captura local| H[Webhooks e e-mail]
```

| Item | Medido |
|---|---|
| Módulos Python na API | 98 |
| Áreas de Administração | 57 |
| Arquivos de teste | 109 Python e 73 de tela |
| Tabelas públicas | 25 |
| Configuração de CI no repositório | nenhuma |
| Cobertura de linhas | não medida; nenhuma ferramenta de cobertura instalada |
| Módulos não citados por nome nos testes | 15 de 98, alguns exercitados indiretamente |

## Caminho dos dados

| Entrada | Tratamento | Destino secundário | Sai da organização? |
|---|---|---|---|
| Pergunta do agente | vínculo, busca, provedor local | recibo com impressões digitais | não |
| Pedido ao Gateway de IA | cota e cache, provedor simulado | histórico | hoje não; sairia ao ligar um fornecedor |
| Arquivo enviado | `office66`, sem rede | cópia e hash em `admin_log` | não |
| Documento editorial | revisão, índice | backup | não |
| Conexão Google | servidor simulado | tokens cifrados | sairia ao conectar conta real |
| Webhook e e-mail | captura local | fila de saída | sairia ao configurar destino real |
| API pública e MCP | cliente com escopo | log por requisição | sim, para o cliente autorizado |

O conteúdo integral fica em eventos editoriais, arquivos, memórias e backups. Os registros de execução guardam contagens e hashes.

## Linha de base

| Medida | Valor |
|---|---|
| Regressão completa | 32 de 32 em 267 s |
| Mediana de abertura de módulo, 10 áreas com 5 amostras | 16 a 41 ms; Orquestração 144 ms |
| Restauração isolada | 3,7 s, 26 comparações iguais |
| Exercício DBA | 100 e 33, uma amostra por agente |

| Classe de tarefa | Qualidade | Privacidade | Custo |
|---|---|---|---|
| Resposta com fonte | citação conferida por teste, sem nota de conteúdo | só provedor local | desconhecido, medido em bytes |
| Consulta SQL | gabarito em um exercício | colunas mascaradas | tempo, sem moeda |
| Texto e imagem | regras determinísticas | local | créditos simulados |
| Decisão de promoção de IA | **sem critério** | — | — |

Amostras pequenas e uma única máquina: estes números servem para comparar versões aqui, não para prever produção.

## Migração, retorno e branches

- As etapas seguintes acrescentam eventos ao `admin_log` por projeto e ambiente. Quando uma tabela for indispensável, ela será aditiva.
- Retorno: reverter o commit da etapa. Eventos novos são ignorados pelo código anterior.
- Antes da 100 e da 117, backup e restauração isolada.

| Branch | Conteúdo | Servidor |
|---|---|---|
| `main` | base anterior ao ciclo 3 | sim |
| `forgeia/ciclo-3-31-55` | 31–55 | sim |
| `forgeia/ciclo-4-56-80` | 56–80 | parcial: no servidor vai até a 77 |
| `forgeia/ciclo-4-81-86-conhecimento-rag` | 81–86 | não |
| `forgeia/87-118-engenharia` | esta evolução | não |

O roteiro indica `master`, que não existe no servidor. A decisão vigente é integrar em `main` ([decisões](../../decisoes.md)).

## Riscos e dependências

| Risco | Tratamento |
|---|---|
| Aprovação de QA sem evidência real | 96 liga o portão à fila |
| Escrita concorrente dá 409 em uso intenso | medir na 117; trava por organização é intencional |
| VM com 2 CPU e 4 GB | ambientes temporários limitados (95) |
| Sem contas externas | conectores com teste de contrato, situação declarada |
| Uma única cópia de trabalho | envio ao servidor depende de autorização |

## Reproduzir

```sh
. ./engine.sh
docker exec -i forgeia33-simulation-api-1 python -Bu - < tests/maturidade87.py
```
