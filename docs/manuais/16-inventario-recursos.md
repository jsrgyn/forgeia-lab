# 16 · Inventário de recursos

Este manual cruza o que existe de fato no código (rotas, menus, módulos, comandos, variáveis e conectores) com o manual que ensina a usar cada item. Este catálogo descreve a base do ciclo 3. Levantamento feito a partir de `apps/web/telas.json` (menu e telas), `apps/web/Modulo.jsx` (linha `const modules=`), dos decoradores `@router` em `apps/api/*.py`, de `apps/web/server.js` e dos scripts da raiz.

Para as etapas 85 a 116, use a [referência 31](31-referencia-operacoes.md), gerada a partir das telas, e o [catálogo de integrações](41-catalogo-integracoes.md).

## Situação

| Classe | Significado neste inventário |
|---|---|
| Real no laboratório | Executado e testado localmente no ensaio da [etapa 54](../ciclo-3/etapa-54.md) |
| Contrato local | Adaptador implementado e validado contra contrato local; integração externa não verificada |
| Intercâmbio por arquivo | Importa ou exporta arquivo; sem chamada ao produto externo |
| Simulado | Comportamento reproduzido por simulador local |
| Ausente | Não existe no código; o manual indicado explica a alternativa |

## Menus principais do portal

| Menu | O que faz | Manual |
|---|---|---|
| Visão geral | Indicadores por setor e período, filtros de prioridade e responsável | [04](04-primeira-administracao.md), [15](15-operacao-continua.md) |
| Demandas | Cadastro e consulta de demandas | [07](07-processos-aprovacoes.md) |
| Minhas atividades | Decisões que esperam a pessoa e o andamento de demandas, execuções, planos e delegações | [Atividades](atividades.md) |
| Arquivos produzidos | Documentos, planilhas, imagens, áudios e vídeos com versão, decisão e trilha | [Arquivos](arquivos.md) |
| Agentes | Equipe virtual e estados | [05](05-equipe-virtual.md), [10](10-fabrica-animada.md) |
| Monitor de agentes | Situação, passo a passo, erros, qualidade e registros de cada agente | [Monitor](monitor-agentes.md) |
| Conhecimento | Memórias, DNA e fontes aprovadas | [06](06-ia-conhecimento.md) |
| Versões | Versões, pacote semanal e retorno simulado | [07](07-processos-aprovacoes.md) |
| Suporte | Incidentes registrados e encaminhados, sem correção automática | [13](13-webhooks-n8n.md) |
| Processos | Designer de processos | [07](07-processos-aprovacoes.md) |
| Operação | Fábrica ao vivo, eventos e modo TV | [10](10-fabrica-animada.md), [15](15-operacao-continua.md) |
| Demais telas | Módulos abaixo | tabela seguinte |

O menu mostra só o que o perfil da pessoa abre. A lista de telas, categorias e endereços fica em `apps/web/telas.json`.

## Módulos

| Módulo | Manual | Situação |
|---|---|---|
| Usuários | [Usuários](usuarios.md) | Real |
| Pessoas e acesso | [Regras adicionais](04-primeira-administracao.md) | Real |
| Trilha de registros | [Perfis](perfis.md#exportar-a-trilha) | Real |
| Estrutura | [04](04-primeira-administracao.md) | Real |
| Biblioteca | [06](06-ia-conhecimento.md) | Real |
| Agentes, organograma e profissões | [05](05-equipe-virtual.md) | Real |
| IA · Conexões | [06](06-ia-conhecimento.md) | Simulado (sem chamada paga) |
| IA · Local | [06](06-ia-conhecimento.md) | Cadastro real; inferência não executada |
| IA · Modelos e perfis | [06](06-ia-conhecimento.md) | Simulado |
| IA · Políticas de seleção | [06](06-ia-conhecimento.md) | Simulado |
| Execução durável | [esta página](#execução-durável) | Real |
| Coordenação | [05](05-equipe-virtual.md), [07](07-processos-aprovacoes.md) | Real |
| Programação | [07](07-processos-aprovacoes.md) | Real em contêiner sem rede |
| Fábrica de Software | [07](07-processos-aprovacoes.md) | Real (somente Aurora) |
| Novo escritório por modelo (inclui Agência de Marketing) | [07](07-processos-aprovacoes.md#função-7--agência-de-marketing-segundo-negócio) | Real; revalidado na etapa 54 |
| Portabilidade | [14](14-portabilidade-recuperacao.md) | Real |
| Recuperação | [14](14-portabilidade-recuperacao.md) | Real em volume local |
| Central de integrações | [08](08-ferramentas-conexoes.md) | Contrato local |
| Clientes da API | [11](11-api-rest-graphql.md), [12](12-mcp.md) | Real em loopback |
| Webhooks de saída | [13](13-webhooks-n8n.md) | Real com destino local |
| Entrada de incidentes | [13](13-webhooks-n8n.md) | Real em loopback (visível para Lia e Eva) |
| E-mail | [09](09-comunicacao.md) | Servidor temporário local; Gmail simulado (visível para Ana e Bia) |
| Notificações | [09](09-comunicacao.md) | Simulado; Web Push ausente |
| Serviços e Git | [08](08-ferramentas-conexoes.md) | Contrato local; Git real com repositório bare local |
| Bancos de dados | [08](08-ferramentas-conexoes.md) | Real com PostgreSQL e SQLite locais |
| Design e UX | [08](08-ferramentas-conexoes.md) | Contrato local e intercâmbio por arquivo |
| QA e evidências | [08](08-ferramentas-conexoes.md), [07](07-processos-aprovacoes.md) | Runner isolado real; ferramentas externas por contrato |
| Suporte e logs | [08](08-ferramentas-conexoes.md), [13](13-webhooks-n8n.md) | Real em memória mascarada |
| Analistas e BI | [08](08-ferramentas-conexoes.md) | Cálculo real local; plataformas de BI por contrato |
| Runtimes e formatos | [08](08-ferramentas-conexoes.md) | Python, Node.js, TypeScript e SQL reais; Java, C, C++, Pascal e R bloqueados |
| Habilidades, Memória, Processos e Documentos | [06](06-ia-conhecimento.md), [07](07-processos-aprovacoes.md) | Real |

## Execução durável

Módulo sem manual próprio na lista 01–15. Fica documentado aqui.

- **Pré-requisitos:** perfil com a ação **Aprovar entrega** e função Operações (em Aurora, Davi).
- **Caminho:** Processos e projetos → Execuções.
- **Campos:** **Motor** (`fila` ou `durável`) e **Motivo** (obrigatório, texto livre).
- **Exemplo fictício:** Motor `durável`; Motivo `Ensaio de retomada após falha do worker`.

1. Escolha Davi em **SIMULAÇÃO · PERFIL LOCAL**.
2. Abra Processos e projetos → Execuções. A frase "Novas tarefas usam …" mostra o motor atual.
3. Em **Alterar para novas tarefas**, escolha o Motor e preencha o Motivo.
4. Confirme a janela "Alterar para novas tarefas · Confirmar no laboratório?".
5. **Verificar:** a frase passa a citar o novo motor. Em **Tarefas por situação** aparecem as contagens por motor e estado. Tarefas anteriores terminam no motor original.
6. **Auditoria:** cada troca fica registrada no diário administrativo com pessoa, motor e motivo.

| Erro | Causa | Correção |
|---|---|---|
| 403 | Pessoa sem Aprovar entrega | Use quem tem a função Operações |
| 409 | Outra pessoa alterou antes | Atualize a tela e repita |
| 422 | Motivo vazio ou motor inválido | Preencha o Motivo |

**Desfazer:** repita a operação escolhendo o motor anterior. Para falhas de job, abra a demanda e consulte as execuções. O reprocessamento está em [15](15-operacao-continua.md#falhas-reprocessamento-e-recuperação-do-worker).

## Rotas HTTP

Todas passam pelo portal do perfil (`http://127.0.0.1:4232`, `https://127.0.0.1:4233`, `https://127.0.0.1:4234`), salvo indicação.

| Rota | Uso | Manual |
|---|---|---|
| `GET /api/health`, `/api/liveness`, `/api/readiness` | Saúde, sem detalhe. O detalhe fica em `/status` | [Navegação](navegacao.md), [15](15-operacao-continua.md) |
| `POST /api/session/{pessoa}` | Seletor de pessoas de exemplo, só na simulação |
| `POST /api/account/{operação}` | Primeiro acesso, entrar, sair, trocar de fábrica, senha, sessões, recuperação e propriedade. Senha errada repetida recebe 429 com Retry-After | [01](01-instalacao-simulacao.md), [02](02-homologacao.md) |
| `POST /api/admin/{projeto}` | Todos os módulos (corpo até 8 KiB) | módulos acima |
| `POST /api/backlog/{projeto}`, `/api/catalog/{projeto}`, `/api/defects/{projeto}`, `/api/jobs/{projeto}` | Demandas, catálogo, defeitos e execuções | [07](07-processos-aprovacoes.md) |
| `POST /api/live/{projeto}` | Eventos ao vivo (SSE) | [10](10-fabrica-animada.md) |
| `POST /api/cena/{projeto}` | Escritório ao vivo: quadro, fatos novos (SSE), agente e reprodução. Só leitura | [10](10-fabrica-animada.md) |
| `POST /api/display/{projeto}` | Modo TV privado, somente leitura | [10](10-fabrica-animada.md) |
| `POST /api/editor/{projeto}` | Biblioteca editorial (até 260 KB) | [06](06-ia-conhecimento.md) |
| `POST /api/promotion/{projeto}` | Comparação e promoção de pacotes (até 3 MB) | [14](14-portabilidade-recuperacao.md) |
| `POST /api/runtimes/{projeto}` | Relatórios de runtimes (até 64 KiB) | [08](08-ferramentas-conexoes.md) |
| `GET /api/v1/openapi.json`, `/api/v1/{projeto}/capabilities`, `/resources/{tipo}`; `POST /graphql`, `/changes` | API externa com token | [11](11-api-rest-graphql.md) |
| `POST /mcp/` | Servidor MCP (Streamable HTTP) | [12](12-mcp.md) |
| `POST /api/inbox/v1/{origem}/events` e `/status` | Entrada de incidentes assinada | [13](13-webhooks-n8n.md) |
| `GET /internal/metrics` | Contadores; só dentro da rede do perfil, não passa pelo portal | [15](15-operacao-continua.md) |

## Comandos

| Comando | Para quê | Manual |
|---|---|---|
| `sh prepare`, `sh start-vm`, `sh prepare40`, `sh prepare43` | Preparar segredos locais, VM exclusiva e wheels fixadas | [01](01-instalacao-simulacao.md) |
| `./lab up`, `./lab stop`, `./lab doctor`, `./lab test` | Pilha base e primeiro build com rede | [01](01-instalacao-simulacao.md) |
| `sh lab32 build` | Build offline das imagens dos perfis | [01](01-instalacao-simulacao.md) |
| `sh lab32 prepare`, `validate`, `up`, `health`, `portal`, `stop`, `rotate-tls` (com `FORGEIA_ENV`) | Ciclo de vida de cada perfil | [01](01-instalacao-simulacao.md), [02](02-homologacao.md), [03](03-producao.md) |
| `sh recovery38 init`, `backup`, `test REF`, `restore REF`, `sanitize REF`, `list`, `schedule` | Backup e recuperação | [14](14-portabilidade-recuperacao.md) |
| `sh transfer37` | Transferência desconectada staging ↔ production (exige `approver.pub`, não cadastrada) | [14](14-portabilidade-recuperacao.md) |
| `sh lab53 check`, `sh lab53 run [Runtime]` | Isolamento e execução de runtimes | [08](08-ferramentas-conexoes.md) |
| `sh qa50 api v1/v2`, `sh qa50 perf v2 [s] [c]` | Runner de QA isolado | [08](08-ferramentas-conexoes.md) |
| `python3 docs/ciclo-3/cliente40.py` | Cliente de exemplo da API | [11](11-api-rest-graphql.md) |
| `sh tests/ensaio54.sh [grupos]` | Ensaio geral e regressão | [15](15-operacao-continua.md) |
| `sh lab-ciclo …` | Pilha das etapas 11–30 (porta 4175) | [../MANUAL.md](../MANUAL.md), [README](../../README.md#operação-do-dia-a-dia) |

## Variáveis e configurações

| Nome | Onde vale | Manual |
|---|---|---|
| `FORGEIA_ENV` | Única variável aceita por `lab32` (`simulation`, `staging`, `production`); outras `FORGEIA_*` são recusadas | [01](01-instalacao-simulacao.md) |
| `FORGEIA_TARGET`, `FORGEIA_PORT`, `FORGEIA_NETWORK`, `FORGEIA_SIMULATION`, `FORGEIA_ENSAIO`, `FORGEIA_VERSION` | Definidas pelos scripts dentro dos contêineres; não editar à mão | [02](02-homologacao.md), [03](03-producao.md) |
| `FORGEIA_DISABLED_PROJECTS` | Desativa novidades por organização só na pilha `lab-ciclo`; não funciona com `lab32` | [15](15-operacao-continua.md) |
| Segredos em `/run/secrets/*` (admin, app, reader, export_key, trust_*, approver, tls_*, library_*) | Arquivos em `.local/share/33/<perfil>/`, fora do Git | [02](02-homologacao.md), [03](03-producao.md) |

## Conectores e integrações

A lista completa, com a classificação de cada produto (Figma, Canva, Jira, Xray, TestRail, Qase, k6, JMeter, Grafana, Loki, Power BI, Tableau, GLPI, Trello, Wiki, Ads, GitHub, Forgejo, motores de banco, runtimes e outros), está nas fichas do [manual 08](08-ferramentas-conexoes.md). Nas fichas, "validado com serviço real" sempre significa software local no laboratório, nunca conta externa. Canais de comunicação: [manual 09](09-comunicacao.md). n8n: [manual 13](13-webhooks-n8n.md#n8n).

## Lacunas encontradas no cruzamento

| Lacuna | Tratamento |
|---|---|
| Execução durável sem manual na lista 01–15 | Documentada nesta página |
| Grupos | Ausentes; ver [04](04-primeira-administracao.md) |
| Renovação de token da API | Ausente; emitir novo e revogar o antigo ([11](11-api-rest-graphql.md)) |
| Web Push no navegador | Ausente ([09](09-comunicacao.md)) |
| Login em produção | Recusado por desenho, sem provedor oficial ([03](03-producao.md)) |
| Testes das etapas 13–30 | Rodam na pilha `lab-ciclo` (4175) e não foram repetidos no ensaio 54 em 4232 |

## Complemento do ciclo 4

As rotas, os controles de ativação e os kits das etapas 56 a 80 estão no [inventário 30](30-inventario.md). Consulte os dois inventários em conjunto.
