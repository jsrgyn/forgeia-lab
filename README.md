# ForgeIA Lab

> Laboratório local de uma **fábrica de trabalho orquestrada por IA com aprovação humana obrigatória**. Duas organizações fictícias — uma fábrica de software e uma agência de marketing — rodam no mesmo núcleo, isoladas por políticas de linha no banco, com processos versionados, agentes, skills, roteamento de modelos, memória aprovada, execução durável e um escritório virtual ao vivo.

![Estado](https://img.shields.io/badge/estado-laborat%C3%B3rio%20validado-blue)
![Etapas](https://img.shields.io/badge/etapas-11%E2%80%93118%20validadas%20localmente-success)
![Homologação](https://img.shields.io/badge/homologa%C3%A7%C3%A3o-PENDENTE-orange)
![Produção](https://img.shields.io/badge/produ%C3%A7%C3%A3o-BLOQUEADO-lightgrey)

**[Manuais por função e tarefa](docs/manuais/README.md)** · **[Tutoriais](docs/tutoriais/README.md)** · **[Documentação técnica](docs/tecnica/README.md)** · **[Relatório final 87–118](docs/evolucao-87-118/relatorio-final.md)**

## Situação hoje

| Ambiente | Situação | O que falta |
|---|---|---|
| Simulação | **Apta para ensaio** | Nada para uso com dados inventados |
| Homologação | **Pendente** | Login oficial com segundo fator e uma integração real |
| Produção | **Bloqueada** | Identidade, infraestrutura, carga real, parecer jurídico e decisão humana |

Tudo roda em uma máquina, com dados e pessoas fictícios. Nenhum serviço externo foi chamado. Enviar código a este repositório não implanta nada.

## Começar em cinco minutos

Para uma instalação já preparada, na raiz `/Volumes/MyDisc/Projetos/forgeia-lab`:

```sh
sh start-vm                                  # se a VM estiver parada
(. ./engine.sh && docker context show)       # prossiga só com colima-forgeia-lab
export FORGEIA_ENV=simulation
sh lab32 validate && sh lab32 up && sh lab32 health
sh lab32 portal                              # deixe aberto; Ctrl+C encerra
```

Abra http://127.0.0.1:4232 e escolha uma pessoa. Não há senha na simulação. Primeira vez na máquina? Siga a [instalação](docs/manuais/01-instalacao-simulacao.md). Depois faça o [primeiro projeto](docs/tutoriais/07-primeiro-projeto.md).

| Ambiente | Endereço | Primeiro acesso | Guia |
|---|---|---|---|
| Simulação | http://127.0.0.1:4232 | Seletor de pessoas fictícias | [01](docs/manuais/01-instalacao-simulacao.md) |
| Homologação | https://127.0.0.1:4233 | Convite de uso único, gerado no terminal | [02](docs/manuais/02-homologacao.md) |
| Produção local | https://127.0.0.1:4234 | Recusado por projeto | [03](docs/manuais/03-producao.md) |

| Tarefa | Comando (com `FORGEIA_ENV` definido) |
|---|---|
| Atualizar | `sh recovery38 backup`, `sh lab32 build`, `sh lab32 validate && sh lab32 up && sh lab32 health` |
| Copiar e testar a volta | `sh recovery38 backup`, `sh recovery38 test REF`, `sh recovery38 restore REF` |
| Parar sem perder dados | Ctrl+C no portal e `sh lab32 stop` |
| Testar uma área | `sh tests/suite.sh plan92 tela92.mjs` |
| Ensaio dos fluxos completos | `sh tests/suite.sh fluxoA117 fluxoB117 fluxoC117 fluxoD117` |
| Conferir os tutoriais pela tela | `node tests/tutoriais118.mjs` |
| Conferir links e referência | `python3 -B tests/docs118.py` |

Rode testes só na simulação. Eles criam registros fictícios.

## Etapas 87–118 · operação completa

| Capacidade | Situação | Limite | Guia |
|---|---|---|---|
| 100 personas com exercício e acesso separado | Real | Respostas por regras locais | [32](docs/manuais/32-especialistas.md) |
| Requisitos, quadro, sprint, cronograma e fluxograma | Real | Microsoft Project só por arquivo | [33](docs/manuais/33-produto-planejamento.md) |
| Integração contínua, pipeline visual e YAML, ambientes por PR | Real em contêiner local | Projetos Python de até sete arquivos | [34](docs/manuais/34-integracao-entrega.md) |
| Artefatos, infraestrutura e publicação gradual | Real local | Provedores externos por contrato | [34](docs/manuais/34-integracao-entrega.md) |
| Qualidade, segurança, fornecedores e apoio à LGPD | Controles reais | Não é certificação nem parecer | [35](docs/manuais/35-qualidade-seguranca.md) |
| N1 a N3, GLPI, SLA, CMDB, mudanças e portal | Real, com GLPI de teste | Nenhum GLPI real acessado | [36](docs/manuais/36-atendimento.md) |
| Traces, prompts, avaliações, modelos e custos | Controles reais | Motor local não é modelo de linguagem | [37](docs/manuais/37-ia-observada.md) |
| Memória com prova, grafo e impacto no ERP | Real | Nenhum ERP acessado | [38](docs/manuais/38-memoria-grafo-impacto.md) |
| Conversas, A2A, autonomia, parada de emergência e catálogo | Real | Agentes externos locais | [39](docs/manuais/39-colaboracao-governanca.md) |
| Métricas, relatórios e painéis animados | Real | Envio só dentro do portal | [40](docs/manuais/40-relatorios-paineis.md) |

O que cada integração faz está no [catálogo](docs/manuais/41-catalogo-integracoes.md).

---

## Ciclo 81–86 · conhecimento, especialistas e bibliotecas

| Capacidade | Situação | Limite |
|---|---|---|
| RAG local com vínculos por agente e citação | Real, em simulação | Compara termos; não reconhece sinônimos |
| Personalidades, competências e sete agentes DBA | Cadastro e regras reais | Respostas de provedor simulado |
| Editor Markdown com revisão e publicação | Real | Exporta até 8 documentos por pasta |
| Biblioteca SQL com leitura restrita | Real em PostgreSQL 17 e SQLite | Outros dialetos só com validação estática |
| OCR, XML, WSDL, OpenAPI e landing page | Real, sem rede | Até 200 KB por arquivo; SOAP não é chamado |
| Google Drive e Workspace | Testado com servidor simulado | Sem conta real; falta ligar o segredo do cliente |
| Transferência assinada entre projetos | Real, de Aurora para Boreal | Tudo chega em rascunho ou revisão |

Comece pelos [tutoriais](docs/tutoriais/README.md). Veja também os [manuais](docs/manuais/README.md#ciclo-8186--conhecimento-especialistas-e-bibliotecas), a [documentação técnica](docs/tecnica/README.md) e o [relatório](docs/ciclo-4-81-86/relatorio-final.md).

## Ciclo 4 · agência local e ensaio integrado

Comece pelo [índice por função](docs/manuais/README.md), consulte o [inventário de módulos](docs/manuais/30-inventario.md) e leia o [relatório do ciclo 4](docs/ciclo-4/relatorio-final.md) antes de avaliar um piloto. O perfil de simulação usa pessoas fictícias. O ensaio não autoriza produção.

| Capacidade | O que foi verificado | Limite |
|---|---|---|
| Personas, skills, kits e planos | Aprovações e vínculos persistidos, dez áreas e revisão separada | Propostas dos orquestradores simuladas |
| Centrais de APIs e MCP | HTTP local, OpenAPI, assinatura, descoberta e Builder | Destinos fictícios e ferramentas aprovadas |
| Gateway multimodal | Cota, reserva, retomada, proveniência e revisão | Provedores simulados, sem pesos de modelos |
| Texto, imagem, vídeo e áudio | Revisão por regras, peças e arquivos locais, FFmpeg e WAV tonal | Sem comprovação de IA comercial ou voz natural |
| Documentos e ferramentas técnicas | DOCX, XLSX, PPTX, PDF e análises em serviços isolados | Dockerfile e Compose somente analisados |
| Integração de kits | ZIP assinado, homologação isolada e execução de Marketing por REST, GraphQL e MCP | Sem publicação externa |

O portal encaminha requisições à API. PostgreSQL guarda o diário por organização. A API e o worker usam as imagens do laboratório. Na simulação, os serviços mcp60, office66 e tools67 atendem tarefas específicas. O portal é o único ponto de acesso do operador. Não monte o socket do motor em agentes.

### Retomar uma instalação provisionada

Na raiz `/Volumes/MyDisc/Projetos/forgeia-lab`, confira a VM exclusiva e as dependências do [guia de instalação](docs/manuais/01-instalacao-simulacao.md). Versões observadas nesta revisão em macOS arm64 foram Docker Engine 29.5.2 e Compose 5.8.1. Nos contêineres foram observados Python 3.12.16, Node 22.24.0 e PostgreSQL 17.12.

```sh
pwd -P
. ./engine.sh
docker info --format '{{.Name}}' # prossiga apenas com colima-forgeia-lab
export FORGEIA_ENV=simulation
sh lab32 validate
sh lab32 health
# Se os serviços estiverem parados
sh lab32 up
# Se o portal ainda não responder, em terminal separado com o mesmo perfil
sh lab32 portal
```

Acesse http://127.0.0.1:4232 e escolha o perfil local. Homologação usa https://127.0.0.1:4233 e acesso próprio. Para atualizar, faça backup, execute `sh lab32 build`, valide e suba novamente apenas o perfil escolhido. Para parar use `FORGEIA_ENV=simulation sh lab32 stop` e encerre a ponte no terminal correspondente. Preserve volumes.

O [ensaio 79](docs/ciclo-4/etapa-79.md) explica como executar regressão, campanha e recuperação. A [matriz de habilidades](docs/ciclo-4/matriz-habilidades.md) identifica as dependências de cada kit. Os números históricos dos ciclos anteriores têm escopo próprio.

## Sumário das seções históricas

As seções seguintes descrevem as etapas 11 a 86 e continuam válidas para elas. Para instalar e operar hoje, use a seção [Começar em cinco minutos](#começar-em-cinco-minutos).

1. [Finalidade](#finalidade)
2. [O que o projeto entrega](#o-que-o-projeto-entrega)
   - [Ciclo 3: três perfis e integrações (31–55)](#ciclo-3-três-perfis-e-integrações-3155)
   - [Início rápido em simulação (ciclo 3)](#início-rápido-em-simulação-ciclo-3)
3. [O que é real, simulado ou ausente](#o-que-é-real-simulado-ou-ausente)
4. [Ficha técnica](#ficha-técnica)
5. [Arquitetura](#arquitetura)
6. [Estrutura do repositório](#estrutura-do-repositório)
7. [Requisitos](#requisitos)
8. [Instalação e execução (macOS, caminho validado)](#instalação-e-execução-macos-caminho-validado)
9. [Clonar e executar em outro host](#clonar-e-executar-em-outro-host)
10. [Acessar o portal](#acessar-o-portal)
11. [Testes](#testes)
12. [Operação do dia a dia](#operação-do-dia-a-dia)
13. [Segurança e regras do laboratório](#segurança-e-regras-do-laboratório)
14. [Caminho até produção](#caminho-até-produção)
15. [Documentação](#documentação)
16. [Limitações conhecidas](#limitações-conhecidas)

---

## Finalidade

O ForgeIA Lab responde a uma pergunta prática: **dá para colocar agentes de IA para trabalhar em processos reais de uma empresa sem perder controle, rastreabilidade e separação de funções?**

O laboratório demonstra que sim, dentro de regras rígidas:

- **IA sugere, humano decide.** Nenhum texto gerado autoriza transição de negócio. Toda aprovação é registrada por pessoa, versão, motivo e data.
- **Separação de funções.** Quem escreve não aprova; QA é independente de autoria e revisão; implantação só na janela semanal e só da versão aprovada por QA.
- **Isolamento entre organizações.** Aurora e Boreal compartilham o mesmo banco e a mesma API, mas cada uma enxerga apenas os próprios dados (RLS forçada no PostgreSQL).
- **Auditoria imutável.** Decisões são eventos encadeados por SHA‑256; gatilhos impedem alteração e exclusão.
- **Portabilidade de negócio.** Um segundo tipo de empresa é cadastrado por configuração declarativa, sem alterar o código do núcleo.

Todos os dados, pessoas e empresas são **fictícios**.

## O que o projeto entrega

| Área | Funcionalidades |
|---|---|
| **Demandas e aprovações** | Fila por projeto, ficha versionada, autorização de Produto, viabilidade, plano, revisão de código por pessoa diferente, QA independente, fila semanal, implantação manual, suporte. Devolução invalida aprovações posteriores. |
| **Estrutura organizacional** | Fábricas com fuso próprio; escritórios, setores, áreas, equipes e projetos em hierarquia sem ciclos; férias com substituto e devolução automática; vários líderes e orquestradores por setor. |
| **Pessoas e acesso** | Perfis Leitor, Auditor, Operador, Gestor, Aprovador e Administrador; convites, bloqueio, regras por classificação (Interna/Restrita), revogação de sessões. |
| **Pessoas e agentes** | Cadastro de agentes lógicos com identidade Git, ativação, drenagem, inativação com transferência de trabalho. |
| **Biblioteca** | Catálogo de ferramentas, regras tipadas e integrações internas; rascunho → revisão → publicação; suspensão, revogação, rotação de chaves por organização. |
| **Skills** | Editor de instruções declarativas versionadas, experimento com dados sintéticos, revisão por Engenharia, ativação, bloqueio e restauração. Skill nunca autoriza ferramenta. |
| **IA · Conexões** | Cadastro de provedores (OpenAI, Anthropic, Gemini, DeepSeek, compatível com OpenAI) com cota, validade, rotação e revogação. Assinaturas pessoais (ChatGPT/Codex, Claude Code, Antigravity) registradas como uso interativo externo. |
| **IA · Local** | Diagnóstico de CPU/RAM/disco/GPU do contêiner, cadastro de modelos locais (Ollama, llama.cpp, vLLM) com origem, licença e revisão auditadas. |
| **IA · Modelos e perfis** | Perfis por especialidade (Análise, Programação…), bateria determinística de avaliação, comparação lado a lado. |
| **IA · Políticas de seleção** | Roteamento por sessão, atividade, evento, etapa, agente, processo, setor; orçamento com reserva e liquidação; bloqueio temporário após falhas; alternativa autorizada. |
| **Memórias** | Recuperação somente de fontes aprovadas (DNA do projeto, metamodelo MySQL simulado, exemplos); busca textual e híbrida sintética; reindexação lado a lado; expurgo lógico. |
| **Processos (Designer)** | Editor de grafos versionados (DAG) com etapas paralelas, junções, prazos em dias úteis, escalonamento, devolução motivada. Nenhum grafo executa implantação. |
| **Operação** | Eventos em tempo real (SSE), métricas, rastros, reconexão com sincronização. |
| **Execução durável** | Worker com reserva por `FOR UPDATE SKIP LOCKED`, tentativas com espera, efeito imutável como ponto de recuperação, reprocessamento manual. |
| **Coordenação** | Caixa de mensagens entre líderes e especialistas, delegação com limite de passos/profundidade/créditos, transferência, dúvida e retomada. |
| **Programação** | Programador autônomo em contêiner sem rede (UID sem privilégio, CPU/memória/tempo limitados), diff e relatório de QA. |
| **Fábrica de Software** | Pacote de domínio com seleção de versão, QA, release por digest, retorno local e suporte sem correção automática. |
| **Fábrica ao vivo** | Escritório com cada agente em sua mesa e o trabalho passando entre elas. Cada movimento vem de um fato gravado. Tem linha do tempo em texto, modo lista, movimento reduzido e reprodução. |
| **Novo escritório por modelo** | Assistente com modelos **Fábrica de Software** (11 etapas) e **Agência de Marketing** (5 etapas); exportar/importar configuração versionada, prévia, validação, reversão. |

## Ciclo 3: três perfis e integrações (31–55)

O ciclo 3 executou as etapas 31 a 55 sobre a mesma base. Matriz, evidências e SHAs: [docs/ciclo-3/progresso.md](docs/ciclo-3/progresso.md) e [relatório final](docs/ciclo-3/relatorio-final.md).

### Recursos por situação

| Recurso | Etapa | Situação |
|---|---|---|
| Três perfis isolados (simulação, homologação, produção) com mesma imagem | 32–33 | Real no laboratório: projetos Compose `forgeia33-*`, redes internas sem saída, portas só em loopback |
| Interface responsiva, modo TV, escritório em qualquer tela | 34–35 | Real no laboratório (Chromium 390 px) |
| Exportação seletiva em ZIP assinado, importação, comparação e promoção | 36–37 | Real entre perfis locais; transfer37 exige chave de aprovador não cadastrada |
| Backup cifrado, restauração e cópia higienizada | 38 | Real em volume novo local; não cobre perda do host |
| Central de integrações, API REST e GraphQL, webhooks, entrada de incidentes, MCP | 39–43 | Real em loopback; n8n só por intercâmbio de arquivo |
| E-mail, notificações, Trello/Ads/GLPI/Wiki/Git | 44–46 | Servidores temporários locais e contratos; serviços externos não verificados; Git local sem remoto |
| Editor Markdown e DNA, bancos e aliases | 47–48 | Real no laboratório (PostgreSQL de dados fictícios) |
| Design e UX, QA e evidências, suporte e logs, BI | 49–52 | Fluxos reais locais; Figma, Canva, Jira, Xray, TestRail, Qase, plataformas de BI só com contrato local |
| Runtimes isolados e formatos | 53 | Python, Node.js, TypeScript e SQL executados sem rede; Java, C, C++, Pascal e R bloqueados sem imagem |
| Ensaio geral e decisão de prontidão | 54 | Simulação **APTO PARA ENSAIO**, homologação **PENDENTE**, produção **BLOQUEADO** |

### Início rápido em simulação (ciclo 3)

Na raiz confirmada, com a VM exclusiva (`sh start-vm`) e as ferramentas da [instalação validada](#instalação-e-execução-macos-caminho-validado):

```sh
. ./engine.sh && docker context show        # deve mostrar colima-forgeia-lab
sh prepare43                                # só em cópia limpa: baixa e confere por hash as wheels de GraphQL e MCP (rede)
sh lab32 build                              # build offline das imagens api e web
export FORGEIA_ENV=simulation
sh lab32 prepare                            # só na primeira vez; recusa sobrescrever
sh lab32 validate && sh lab32 up && sh lab32 health
sh lab32 portal                             # em primeiro plano; Ctrl+C encerra a ponte
```

Abra http://127.0.0.1:4232. Guia completo: [01 · Instalação e simulação](docs/manuais/01-instalacao-simulacao.md).

| Perfil | URL | Primeiro acesso |
|---|---|---|
| simulation | http://127.0.0.1:4232 | Seletor **SIMULAÇÃO · PERFIL LOCAL**, sem senha, pessoas fictícias |
| staging | https://127.0.0.1:4233 | Convite temporário de uso único emitido dentro do contêiner da API; certificado local de 7 dias ([02 · Homologação](docs/manuais/02-homologacao.md)) |
| production | https://127.0.0.1:4234 | Login recusado por desenho: não há provedor de identidade oficial ([03 · Produção](docs/manuais/03-producao.md)) |

Primeiro login seguro: em homologação e produção não existem senhas padrão nem contas de demonstração; não copie chaves entre perfis e não preencha outras variáveis `FORGEIA_` além de `FORGEIA_ENV` (o script recusa configuração ambígua).

| Tarefa | Comando (com `FORGEIA_ENV` exportado) |
|---|---|
| Saúde | `sh lab32 health` · `curl -fsS http://127.0.0.1:4232/api/readiness` |
| Parar sem perder dados | Ctrl+C na ponte e `sh lab32 stop` |
| Atualizar | `git checkout <SHA aprovado>`, `sh lab32 build`, `sh lab32 validate && sh lab32 up && sh lab32 health` |
| Renovar TLS (staging/production) | `sh lab32 rotate-tls && sh lab32 up` |
| Backup e recuperação | `sh recovery38 backup` · `sh recovery38 test REF` · `sh recovery38 restore REF` (volume novo) |
| Ensaio geral | `sh tests/ensaio54.sh` (TSV em `.local/share/33/ensaio54/`) |
| Isolamento de runtimes | `sh lab53 check` |

Diferenças entre perfis: a simulação aceita perfis selecionáveis e dados de demonstração; homologação e produção usam HTTPS local, migrações sem carga fictícia em produção, chaves próprias por perfil e convites; produção recusa login e só foi ensaiada como instância descartável sem rede. Detalhes: [docs/ciclo-3/etapa-54.md](docs/ciclo-3/etapa-54.md).

## O que é real, simulado ou ausente

Classificação feita na etapa 30 ([relatório final](docs/refatoracao/relatorio-final.md)):

| Classe | Itens |
|---|---|
| **Testado de verdade (local)** | Docker Compose, PostgreSQL 17 com RLS, API, fila e worker, SSE, portal no Chromium, Git local sem remoto, contêiner isolado de QA, hashes, cópia física e restauração. |
| **Simulado** | Identidades dos decisores (perfis selecionáveis, sem login real), agentes, respostas dos provedores de IA, perfis de código, vetores sintéticos, metamodelo MySQL, PR, publicação por ponteiro, incidentes de suporte. |
| **Bloqueado por escopo/autorização** | Inferência real, modelos externos, contas comerciais, repositório remoto, publicação externa, sistemas empresariais. **Nenhuma chamada paga.** |
| **Ausente do ensaio ativo** | Servidor de modelos com pesos, MySQL conectado, pgvector ativo, Temporal, LangGraph, OpenHands, Grafana, Prometheus, identidade corporativa (os arquivos Compose opcionais existem, mas não comprovam serviço ativo). |

> ⚠️ **Nenhuma equivalência comercial é declarada.** Os tempos medidos são de chamadas HTTP automatizadas, não produtividade humana.

## Ficha técnica

| Camada | Tecnologia | Versão fixada |
|---|---|---|
| Banco | PostgreSQL (alpine) | 17.12, imagem por digest |
| API | Python · FastAPI · Uvicorn · Pydantic | Python 3.12‑slim · FastAPI 0.168.1 · Uvicorn 0.57.0 · Pydantic 2.14.4 |
| Migrações | Alembic · psycopg | Alembic 1.20.1 · psycopg 3.3.10 |
| Worker | Python (mesma imagem da API) | `python -m worker.main` |
| Portal | React · Vite · servidor Node | React 19.2.4 · Vite 7.3.2 · Node 22‑alpine por digest |
| Telemetria | OpenTelemetry API | 1.46.1 |
| Contêineres | Docker Engine · Compose | Docker 29.5.2 · Compose 5.4.0 (observados) |
| VM (macOS) | Colima, perfil exclusivo `forgeia-lab` | 0.10.x, arm64, 2 CPU / 4 GiB / 30 GiB |
| Testes de tela | Playwright + Chromium, jsdom | provisionados em `.local/` (fora do Git) |
| IA local opcional | Ollama · llama.cpp · vLLM · OLMo‑3‑7B (Transformers/Torch offline) | perfis Compose, `pull_policy: never` |

Dependências Python instaladas com `--require-hashes` a partir de [requirements.lock](apps/api/requirements.lock). Inventário completo de 89 entradas com licenças em [docs/refatoracao/inventario.md](docs/refatoracao/inventario.md).

## Arquitetura

```mermaid
flowchart LR
    U[Navegador<br/>Chromium] -->|127.0.0.1:4175| W[web<br/>React + Node]
    W -->|/api proxy<br/>sessão + CSRF| A[api<br/>FastAPI]
    A -->|RLS por organização| D[(PostgreSQL 17<br/>eventos imutáveis)]
    K[worker<br/>Python] -->|reserva SKIP LOCKED<br/>efeito imutável| D
    A -->|SSE| W
    A -.->|simulador loopback| P[Adaptadores de IA<br/>OpenAI · Anthropic · Gemini · DeepSeek]
    A -.->|rede interna, opcional| L[Ollama · llama.cpp · vLLM]
    K -.->|socket Unix, opcional| O[Analista OLMo<br/>sem rede]
    subgraph Rede interna Compose
      A
      D
      K
      L
      O
    end
```

**Princípios de desenho**

- **Fonte única de verdade:** `demand_events` (encadeados por hash) representa a situação de cada demanda; jobs do worker nunca fazem transições de negócio.
- **Toda configuração administrativa** é um evento no `admin_log` imutável por organização; as telas são projeções desse diário.
- **Comandos, não CRUD:** cada área recebe `POST /api/<área>/{projeto}` com operação, argumentos e **versão esperada** — conflito de versão retorna 409.
- **Rede:** só o `web` publica porta, e apenas em loopback. Banco, API e worker ficam em rede Compose `internal`.
- **Contêineres endurecidos:** usuário sem privilégio (10001/node), `read_only`, `cap_drop: ALL`, `no-new-privileges`, segredos via Docker secrets.

Detalhes e mapa por camada: [relatório final § Operação e arquitetura](docs/refatoracao/relatorio-final.md#operação-e-arquitetura).

## Estrutura do repositório

```text
forgeia-lab/
├── apps/
│   ├── api/                 # FastAPI: um módulo por área (backlog, designer, routing, units…)
│   │   ├── migrations/      # Alembic (expansivas, compatíveis)
│   │   ├── init.sql         # papéis e banco inicial
│   │   └── requirements.*   # dependências com hash
│   ├── worker/main.py       # agendador e executor durável
│   ├── web/                 # portal React (uma tela .jsx por área) + server.js
│   └── ia/                  # servidor opcional do analista local (offline)
├── compose.yaml             # pilha base (porta 4173)
├── compose.ciclo.yaml       # pilha completa do ciclo 11–30 (porta 4175)
├── compose.{ia,local,vector,metrics,temporal}.yaml  # perfis opcionais, desligados
├── compose.{12,test29}.yaml # sobreposições de ensaio
├── prepare · start-vm · env.sh · engine.sh          # preparo e motor exclusivo
├── lab · lab-ciclo · lab12  # lançadores
├── fixtures/                # dados sintéticos, repositórios Git locais de ensaio
├── tests/                   # testes de API (py), tela (mjs) e regressão (sh)
└── docs/                    # decisões, progresso, recuperação, manual, relatórios
```

## Requisitos

### Mínimo para testar (laboratório)

| Recurso | Mínimo | Observado no ensaio |
|---|---|---|
| CPU | 2 núcleos para a VM/motor | 2 vCPU arm64 |
| Memória | 4 GiB para a VM/motor | ~165 MiB somados nos 4 serviços em operação |
| Disco | 30 GiB de disco virtual; ~10 GiB livres | 14 volumes ≈ 763 MB; cada ensaio isolado cria volumes novos |
| GPU | Não necessária | — |
| Rede | Necessária só no primeiro build (imagens e pacotes) | depois o build roda com `--network none` |

### Software no host

| Ferramenta | macOS (validado) | Linux | Windows |
|---|---|---|---|
| Motor de contêiner | Colima + Docker CLI (Homebrew) | Docker Engine | Docker Desktop com WSL2, ou Docker Engine dentro do WSL2 |
| Compose | plugin `docker compose` 5.4.0 | plugin `docker compose` ≥ 2.24 (usa `!override`) | idem, no WSL2 |
| Shell | `sh`/zsh | `sh`/bash | **WSL2 (Ubuntu)** — os scripts são POSIX |
| Python | 3.12+ (scripts e testes de API) | 3.12+ | 3.12+ no WSL2 |
| Node.js | 22+ (testes de tela) | 22+ | 22+ no WSL2 |
| Playwright + Chromium | em `.local/browser` | idem | idem |
| Git | qualquer recente | idem | idem |

> Não é preciso instalar Python nem Node para **compilar** a aplicação: API e portal são compilados dentro das imagens Docker. No host eles servem só aos scripts e testes.

### Para produção

O laboratório **não está pronto para produção** e não deve ser promovido. Veja [Caminho até produção](#caminho-até-produção).

---

## Instalação e execução (macOS, caminho validado)

Este é o único caminho executado de ponta a ponta. Os scripts conferem a raiz `/Volumes/MyDisc/Projetos/forgeia-lab` e usam `HOME`, `DOCKER_CONFIG` e VM **exclusivos** do laboratório, sem tocar no contexto Docker global.

### 1. Ferramentas

```sh
brew install colima docker docker-compose python node git
```

### 2. Preparar diretórios e segredos locais

```sh
cd /Volumes/MyDisc/Projetos/forgeia-lab
sh prepare        # cria .local/ e .l/, gera segredos app/admin, copia init.sql
```

Os segredos ficam em `.local/share/` (ignorado pelo Git). **Não os apague**: o volume do banco depende deles. Veja [docs/recuperacao.md](docs/recuperacao.md).

### 3. Subir a VM exclusiva

```sh
sh start-vm       # Colima, perfil forgeia-lab, 2 CPU, 4 GiB, 30 GiB, sem ssh-agent
```

### 4. Build e execução

**Primeira vez no host** (baixa imagens base e pacotes e popula o cache de build):

```sh
./lab doctor      # confere Docker, Compose, socket exclusivo e Compose válido
./lab up          # build das imagens base e pilha simples em 127.0.0.1:4173
./lab test        # saúde, usuário não root, portas, RLS e fila
./lab stop
```

**Pilha completa** (todas as funcionalidades 11–30, porta 4175):

```sh
sh lab-ciclo build    # build offline + migrações + fixtures + backfill + serviços
sh lab-ciclo status
curl --noproxy '*' -fsS http://127.0.0.1:4175/api/health
# {"status":"ok"}
```

> `lab-ciclo build` compila com `--network none`. Em host novo rode `./lab up` antes, para que as camadas de `pip install` e `npm ci` já estejam no cache.

### 5. Parar e retomar sem migrar

```sh
sh lab-ciclo stop     # para sem remover dados
# retomar sem rodar migrações:
( set -eu; . ./engine.sh
  docker compose -p forgeia-ciclo-src --env-file /dev/null \
    -f compose.yaml -f compose.ciclo.yaml start --wait db api worker web )
```

## Clonar e executar em outro host

> ⚠️ Os scripts foram escritos para **uma máquina específica**: [env.sh](env.sh) exige a raiz `/Volumes/MyDisc/Projetos/forgeia-lab`, usa caminhos do Homebrew e [engine.sh](engine.sh) exige o socket do Colima. Em outro host há duas opções: (A) usar o mesmo caminho no macOS, ou (B) rodar o Compose diretamente. **A opção B foi derivada dos scripts e não foi executada nesta versão.**

### Clonar

```sh
git clone https://github.com/jsrgyn/forgeia-lab.git
cd forgeia-lab
```

### Opção A — macOS com o mesmo caminho

Clone em `/Volumes/MyDisc/Projetos/forgeia-lab` (ou ajuste a linha da raiz em `env.sh`) e siga a [instalação validada](#instalação-e-execução-macos-caminho-validado).

### Opção B — Linux ou Windows (WSL2) com Compose direto

No Windows, faça todos os passos dentro de um terminal **WSL2 Ubuntu**, com o repositório no sistema de arquivos Linux (`~/forgeia-lab`), não em `/mnt/c`.

```sh
# 1. Segredos e arquivos locais (equivalente a ./prepare e ao início de lab-ciclo build)
umask 077
mkdir -p .local/share/software28
python3 -c 'import secrets;print(secrets.token_hex(32),end="")' > .local/share/admin
python3 -c 'import secrets;print(secrets.token_hex(32),end="")' > .local/share/app
for p in Aurora Boreal; do python3 -c 'import secrets,sys;sys.stdout.buffer.write(secrets.token_bytes(32))' > .local/share/library_$p; done
cp apps/api/init.sql .local/share/init.sql
chmod 444 .local/share/admin .local/share/app .local/share/init.sql

# 2. Build (com rede na primeira vez)
docker build -f apps/api/Dockerfile -t forgeia-ciclo-python:local .
docker build -t forgeia-ciclo-web:local apps/web

# 3. Pilha completa
C="docker compose -p forgeia-ciclo-src --env-file /dev/null -f compose.yaml -f compose.ciclo.yaml"
$C up -d --wait db
$C run --rm --no-deps migrate
$C up -d --wait api web worker
curl -fsS http://127.0.0.1:4175/api/health
```

Cuidados:

- Confirme com `docker context show` que o motor é **local** antes de subir. Não aponte para um motor remoto ou compartilhado.
- A porta é publicada só em `127.0.0.1`. Para acessar de outra máquina, use túnel SSH, nunca `0.0.0.0`.
- Linux sem Docker Desktop: o usuário 10001 dos contêineres precisa ler os segredos; mantenha os arquivos com modo `444`.
- Os testes de tela importam Playwright de `.local/browser/node_modules` e jsdom de `.local/render/node_modules`. Provisione com `npm i --prefix .local/browser playwright && npx --prefix .local/browser playwright install chromium` e `npm i --prefix .local/render jsdom`.

## Acessar o portal

A pilha atual está na tabela de [ambientes](#começar-em-cinco-minutos). A tabela abaixo é das pilhas antigas.

| Pilha | URL | Uso |
|---|---|---|
| Completa (ciclo) | http://127.0.0.1:4175/ | todas as funcionalidades |
| Base | http://127.0.0.1:4173/ | saúde e catálogo inicial |

1. Abra o portal e, em **SIMULAÇÃO · PERFIL LOCAL**, selecione a pessoa (não há senha; perfis simulados).
2. **Ana** administra Aurora (Fábrica de Software); **Bia** administra Boreal (Agência de Marketing).
3. Use o menu lateral por categoria ou a busca do topo. Veja [Navegação](docs/manuais/navegacao.md).

| Organização | Autoria | Produto | Engenharia | QA | Operações |
|---|---|---|---|---|---|
| Aurora | Lia | Ana | Rui | Carla | Davi |
| Boreal | Eva | Bia | Bruno | Ivo | Teo |

O uso de cada tela está no [manual](docs/MANUAL.md).

## Testes

| Escopo | Comando | O que prova |
|---|---|---|
| Regressão integrada 11–30 | `sh tests/regressao30.sh` | 46 suítes: RLS, fila, jobs, estrutura, acesso, agentes, IA, memória, processos, eventos, durabilidade, coordenação e telas no Chromium |
| Pilha base | `./lab test` | saúde, não root, portas em loopback, RLS e fila |
| Suíte de API isolada | `sh lab-ciclo test <suite>` | ex.: `rls`, `backlog`, `jobs`, `access14`, `vault15`, `critical22` |
| Ciclo por etapa | `python3 -B tests/ciclo<NN>.py` | contrato HTTP positivo e negativo da etapa NN |
| Tela por etapa | `node tests/tela<NN>.mjs` | fluxo no Chromium, captura em `.local/ciclo/tela-NN.png` |
| Duas unidades do zero | `sh tests/unidades30.sh` | cadastro de Software + Marketing em pilha nova |
| Dois navegadores | `sh tests/office29.sh` | escritório ao vivo, reconexão, transferência |
| Restauração | `sh lab-ciclo restore` | cópia física a frio, contagens e hashes idênticos |
| Inventário/licenças | `sh tests/inventory30.sh` | inventário de dependências e imagens |

Estes testes são da pilha antiga. Os da atual estão no [relatório final](docs/evolucao-87-118/relatorio-final.md).

Último resultado da pilha antiga: **46/46 suítes aprovadas** em 17/12/2026, log em `.local/ciclo/regressao30.log`.

> `unidades30.sh` e `office29.sh` ocupam temporariamente a porta do portal com pilhas novas. `regressao30.sh` grava eventos sintéticos na pilha de origem.

## Operação do dia a dia

| Tarefa | Comando |
|---|---|
| Estado dos serviços | `sh lab-ciclo status` |
| Parar sem perder dados | `sh lab-ciclo stop` |
| Console SQL (papel `app`, sujeito a RLS) | `sh lab-ciclo sql` |
| Cópia e restauração verificadas | `sh lab-ciclo restore` |
| Desativar as novidades de uma organização | `FORGEIA_DISABLED_PROJECTS=Boreal sh lab-ciclo build` |
| Reativar | `FORGEIA_DISABLED_PROJECTS='' sh lab-ciclo build` |

Procedimentos completos: [manual de administração](docs/refatoracao/manual.md) e [recuperação](docs/recuperacao.md).

## Segurança e regras do laboratório

Regras permanentes em [AGENTS.md](AGENTS.md) e [docs/decisoes.md](docs/decisoes.md):

- Somente dados inventados e software aberto; nenhum serviço pago, credencial pessoal ou sistema da empresa.
- Nenhuma exclusão de dados ou volumes, nenhum envio automático ao servidor Git, nenhuma ação privilegiada.
- Motor de contêineres local e exclusivo; portas só em loopback.
- Suporte registra e encaminha incidentes, **não corrige automaticamente**.
- Texto gerado e conteúdo de dados **nunca** são tratados como instrução ou autorização.
- Segredos ficam fora do Git (`.local/`), são entregues como Docker secrets e não aparecem nos logs (verificado na etapa 15).

## Caminho até produção

Requisitos mínimos **antes de um piloto** (do [relatório final](docs/refatoracao/relatorio-final.md#decisões-antes-de-um-piloto)):

| Área | Pendência |
|---|---|
| Identidade | Autenticação corporativa (OIDC/SAML), identidade individual, MFA; hoje os perfis são selecionáveis |
| Segredos | Cofre gerenciado, rotação e recuperação de chaves, custódia |
| Dados | Backup lógico + físico fora do host, ensaio de perda total, retenção do diário |
| IA | Autorização formal de provedor, contrato de dados, orçamento, transporte HTTPS real nos adaptadores, avaliação com demandas pareadas |
| Infra | Capacidade medida (sugestão inicial: 4 vCPU, 8 GiB, 50 GiB SSD sem IA local; +16–20 GiB de RAM ou GPU para modelo 7B), TLS, proxy reverso, monitoramento |
| Qualidade | Acessibilidade certificada (teclado, contraste, leitor de tela), dispositivos reais, revisão de licenças transitivas |
| Governança | Responsáveis reais por setor, critérios de parada, suspensão diante de vazamento ou ação indevida |

## Documentação

| Documento | Conteúdo |
|---|---|
| [docs/tutoriais/README.md](docs/tutoriais/README.md) | Dezessete exercícios completos |
| [docs/tecnica/README.md](docs/tecnica/README.md) | Arquitetura, decisões, dados, estados, permissões, contratos, observabilidade e falhas |
| [docs/evolucao-87-118/relatorio-final.md](docs/evolucao-87-118/relatorio-final.md) | Evidências, cobertura, real × simulado e riscos das etapas 87–118 |
| [docs/manuais/README.md](docs/manuais/README.md) | **Manuais por função e tarefa** (01–41): instalação, homologação, produção, administração, equipe, IA, processos, conexões, comunicação, fábrica animada, API, MCP, webhooks, portabilidade, operação e inventário |
| [docs/ciclo-3/relatorio-final.md](docs/ciclo-3/relatorio-final.md) | Relatório final do ciclo 3: matriz 31–55, SHAs, decisões e pendências |
| [docs/ciclo-3/progresso.md](docs/ciclo-3/progresso.md) | Índice e log das etapas 31–55 |
| [docs/MANUAL.md](docs/MANUAL.md) | **Manual de uso e configuração**: funcionalidades, boas práticas, IA, skills, fluxos, setores |
| [docs/refatoracao/manual.md](docs/refatoracao/manual.md) | Procedimentos de administração e operação |
| [docs/refatoracao/relatorio-final.md](docs/refatoracao/relatorio-final.md) | Arquitetura, matriz requisito → tela → teste, riscos, custos, pendências |
| [docs/refatoracao/progresso.md](docs/refatoracao/progresso.md) | Matriz das etapas 11–30 e evidências |
| [docs/refatoracao/etapa-NN.md](docs/refatoracao/) | Registro detalhado de cada etapa |
| [docs/refatoracao/inventario.md](docs/refatoracao/inventario.md) | Dependências, versões e licenças |
| [docs/decisoes.md](docs/decisoes.md) | Papéis, aprovações, isolamento |
| [docs/transicoes.md](docs/transicoes.md) | Matriz de transições da fila |
| [docs/recuperacao.md](docs/recuperacao.md) | Inicialização e recuperação no macOS |
| [docs/progresso.md](docs/progresso.md) | Histórico completo do laboratório |

## Limitações conhecidas

- Scripts presos à raiz e ao Colima do host original (ver [Clonar e executar em outro host](#clonar-e-executar-em-outro-host)).
- Sem autenticação real; perfis selecionáveis com sessão em memória de 1 hora.
- Adaptadores de IA testados só contra simulador local; inferência real não executada.
- Avaliação da etapa 09 com rótulos ainda sem confirmação humana.
- Restauração cobre PostgreSQL no mesmo motor; não cobre perda da VM ou do host.
- O repositório ainda não define licença de distribuição.
- Cada organização grava uma mudança por vez: duas pessoas ao mesmo tempo podem receber 409 e precisar repetir.
- O diário só cresce. Defina arquivamento antes de uso contínuo.
- A conferência de prazos, alertas e envios é acionada por uma pessoa. Não há agendamento.
- Ciclo 3: produção BLOQUEADO e homologação PENDENTE (identidade oficial, chave de aprovador e integrações reais); a intermitência HTTP da etapa 54 foi corrigida na ponte do portal durante a 55; ver [etapa 54](docs/ciclo-3/etapa-54.md).

---

Laboratório local e fictício. Não promover à produção sem as decisões listadas acima.
