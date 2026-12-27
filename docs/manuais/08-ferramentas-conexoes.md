# 08 · Ferramentas e conexões

Manual para quem nunca usou o ForgeIA Lab. Explica como habilitar conectores, validar contas lógicas, mapear aliases e escopos de bancos, e consultar o que cada integração realmente faz neste laboratório. Comunicação (e-mail e notificações) fica em [09 · Comunicação](09-comunicacao.md). O escritório dos agentes fica em [10 · Fábrica ao vivo](10-fabrica-animada.md).

> **Importante.** Nenhuma integração deste manual foi validada com um serviço externo real. Tudo roda em contêineres locais, com dados fictícios. Não informe tokens, senhas, chaves nem endereços de contas reais em nenhum campo.

## Situação

| Situação | O que se enquadra |
|---|---|
| Real e testado no laboratório | SQLite 3.46.1 e PostgreSQL 17.12 locais ([48](../ciclo-3/etapa-48.md)); Git com commit e push para repositório bare local `file` ([46](../ciclo-3/etapa-46.md)); Playwright, runner isolado de QA ([50](../ciclo-3/etapa-50.md)); Python isolado do BI ([52](../ciclo-3/etapa-52.md)); runtimes Python, Node.js, TypeScript, SQL PostgreSQL e SQL SQLite ([53](../ciclo-3/etapa-53.md)); HTTP em loopback do modelo OpenAPI ([39](../ciclo-3/etapa-39.md)) |
| Simulado / contrato local | Figma, Canva, Jira, Xray, Zephyr Scale, TestRail, Qase, Jenkins, Trello, GLPI, MediaWiki, Google Ads, Meta Ads, GitHub, Forgejo, Loki, OpenSearch, Elasticsearch, OpenTelemetry (importação), Power BI, Tableau, Looker, Qlik, MySQL, MariaDB, Oracle, SQL Server |
| Dependente de plano ou licença | Figma (variáveis locais só no plano Enterprise), Canva (revisão da Canva para integração pública), Power BI (Pro, PPU ou capacidade), Tableau (Cloud ou Server), Google Ads (developer token), Meta Ads (`ads_read`) |
| Ausente / não suportado | Zephyr Squad, Grafana, GLPI API V2, outras APIs de Wiki, plugins executáveis, Java, C, C++, Free Pascal, R, projetos Delphi com VCL/FireMonkey |
| Não testado | Qualquer conta real; endpoints marcados “a confirmar” no BI; k6, JMeter, Cypress, Newman, Insomnia CLI e Jenkins (não instalados) |

Decisão de prontidão da [etapa 54](../ciclo-3/etapa-54.md): simulação **apta para ensaio**, homologação **pendente**, produção **bloqueada**.

### Legenda das classificações

- **adaptador implementado com contrato local (integração externa não verificada)** — o código monta ou lê requisições no formato oficial, contra respostas sintéticas. Nada é enviado.
- **validado com serviço real** — o software real foi executado no laboratório. Aqui significa sempre *serviço local do laboratório*, nunca conta ou instalação da empresa.
- **intercâmbio por arquivo** — você exporta um arquivo na ferramenta de origem e importa no portal.
- **não suportado** — recusado pelo código, bloqueado ou inexistente.

## Pré-requisitos comuns

1. Pilha de simulação ativa conforme a [etapa 54 · Guia de operação](../ciclo-3/etapa-54.md#guia-de-operação) (`. ./engine.sh`, `FORGEIA_ENV=simulation sh lab32 up`, `FORGEIA_ENV=simulation sh lab32 portal`).
2. Abrir http://127.0.0.1:4232 e escolher um perfil no seletor **SIMULAÇÃO · PERFIL LOCAL**.
3. Abrir o módulo pelo menu lateral ou pela busca do topo. Módulo fechado no ambiente aparece como **indisponível** e a tela diz o que falta.
4. Perfis fictícios: Aurora — Ana (Produto), Lia (Autoria), Rui (Engenharia), Carla (QA), Davi (Operações); Boreal — Bia, Eva, Bruno, Ivo, Teo. Permissões em [MANUAL §2](../MANUAL.md#2-perfis-papéis-e-permissões).

**Comuns a todos os módulos:** botão **Atualizar módulo** recarrega os dados; mensagens de erro aparecem em destaque (alerta) e de sucesso como “Registro salvo.”; ao pé de cada módulo, **Auditoria** lista as últimas 30 alterações (data · pessoa · ação), gravadas no diário administrativo com RLS.

### Erros comuns (todos os módulos)

| Mensagem ou código | Causa | Correção |
|---|---|---|
| `409` / “Versão alterada” | Outra pessoa alterou o módulo | **Atualizar módulo** e refazer |
| `403` | Perfil sem a permissão exigida ou setor diferente | Trocar de perfil ou pedir a permissão a um administrador, em [Usuários](usuarios.md) |
| `422` / “Verifique os dados da solicitação” | Campo fora do formato | Conferir o padrão indicado na ficha |
| `429` | Cota da instância ou limite de logins/POST | Aguardar; não elevar limites sem Operações |
| Módulo ausente no menu | Projeto desativado ou perfil production | Ver [MANUAL §18](../MANUAL.md#18-solução-de-problemas) |

---

## 1. Central de integrações (conectores declarativos)

Fonte: [etapa 39](../ciclo-3/etapa-39.md), `apps/api/connectors.py`, `apps/web/Integrations.jsx`.

- **Perfil e permissão:** instalar, testar, publicar, rotacionar e revogar exigem **Autorizar ferramenta**. **Consultar por alias** exige **Usar conexão** e que o perfil pertença ao setor autorizado da instância. Exemplo testado: Ana (Aurora).
- **Caminho:** Integrações → Sistemas e APIs → aba Conectores.
- **Campos:**

| Campo | Significado | Regra |
|---|---|---|
| Alias da instância | Nome lógico pelo qual agentes chamam o conector | minúsculas, começa por letra, `[a-z][a-z0-9-]`, até 33 caracteres |
| Conta lógica | Rótulo da conta (não é usuário real) | minúsculas e hífen |
| Setor autorizado | Setor que pode consultar | Implantação, QA, Requisitos ou Técnico |
| Cota por versão | Chamadas permitidas (teste e consulta) | 1 a 1000, padrão 30 |
| Definição sem credenciais | Manifesto JSON (nome, versão, protocolo, autenticação, descrição) | Protocolos OpenAPI 3.1.1, GraphQL ou AsyncAPI 3.0; nenhum segredo |

- **Exemplo:** Modelo OpenAPI · alias `projetos-local` · conta `equipe-local` · setor Requisitos · cota 30.

**Passo a passo**

1. Expanda **Regras da definição** para ver o formato aceito.
2. Clique em **Modelo OpenAPI** (ou **Modelo GraphQL** / **Modelo AsyncAPI**) para carregar o exemplo.
3. Preencha os campos e clique em **Instalar desativada**. O destino é definido pelo servidor (`local:simulation` ou `local:staging`).
4. Na operação `listProjects`, clique em **Testar conexão**. O estado passa a *Testada* e a saúde mostra “OK local”.
5. Clique em **Publicar leitura** (só habilitado após o teste).
6. Clique em **Consultar por alias**. A resposta deve conter `"projects":` com Aurora.

- **Verificar:** linha `alias · setor · conta · usados/cota`; cada operação mostra estado e saúde (“Sem verificação atual” quando não testada). `addProject` (POST) fica *Bloqueada* — escrita não é publicável.
- **Logs/auditoria:** **Auditoria** do módulo (install, test, publish, call, rotate, revoke).
- **Desativar/desfazer:** **Rotacionar e suspender** troca a referência interna e exige novo teste; **Revogar** remove a referência ativa (estado *Revogada*). Atualização de manifesto só com versão maior compatível (mesmo nome, protocolo, autenticação e operações); senão `409 Atualização incompatível`.

| Erro | Causa | Correção |
|---|---|---|
| “JSON inválido” | Texto do manifesto malformado | Recarregar o modelo e editar com cuidado |
| `422` ao instalar | Campos extras no manifesto, POST tentando publicar, alias fora do padrão | Usar o subconjunto do exemplo |
| `403` ao instalar | Destino ou setor alheio | Não alterar o destino; escolher setor da lista |
| Consulta recusada | Perfil de outro setor ou operação não publicada | Testar, publicar e consultar com perfil do setor |
| `429` | Cota esgotada | Instalar nova versão ou nova instância |

### Fichas

#### OpenAPI
**Classificação:** adaptador implementado com contrato local (integração externa não verificada). HTTP real somente em loopback, chave fictícia. Fonte: OpenAPI 3.1.1.

#### GraphQL
**Classificação:** adaptador implementado com contrato local (integração externa não verificada). Consulta nomeada `projects`, OAuth 2.0 client credentials simulado.

#### AsyncAPI
**Classificação:** adaptador implementado com contrato local (integração externa não verificada). Canal e `receive` em memória, sem broker.

#### Plugins
**Classificação:** não suportado. Plugins executáveis não são carregados; só descrições declarativas. Não há instalação arbitrária de código nem URL fornecida pelo usuário.

#### n8n
**Classificação:** intercâmbio por arquivo. Arquivo `docs/ciclo-3/n8n41.json` importável numa instância de teste isolada e inativa ([etapa 41](../ciclo-3/etapa-41.md)). Não há tela no portal.

---

## 2. Bancos de dados (aliases e escopos)

Fonte: [etapa 48](../ciclo-3/etapa-48.md), `apps/api/databases48.py`, `apps/web/Databases.jsx`.

- **Pré-requisito:** o `lab32 up` cria as fontes fictícias (SQLite somente leitura e PostgreSQL descartável `data48` sem porta publicada). Não insira dados de trabalho.
- **Perfil e permissão:** ver e testar exigem **Usar conexão**; **Registrar perfil** exige também **Autorizar ferramenta**. O setor é o do perfil logado (mostrado em “Setor …”).
- **Caminho:** Engenharia → Dados e SQL → aba Conexões de leitura.
- **Campos:**

| Campo | Significado |
|---|---|
| Motor | SQLite, PostgreSQL, MySQL 5.7, MySQL 8, MariaDB, Oracle, SQL Server. Parâmetros (host, porta, banco) são fixos e exibidos abaixo |
| Alias lógico | Nome que agentes usam; o segredo nunca é entregue ao agente |
| Prazo em segundos | 1 a 3 |
| Padrão do setor | Um padrão por setor, ambiente e organização |
| Permitir a *agente* | Autoriza individualmente agentes ativos do perfil |

- **Exemplo:** Motor PostgreSQL · alias `amostra` · prazo 2 · Padrão do setor marcado · Permitir ao agente desejado.

**Passo a passo**

1. Escolha o **Motor** e confira a linha `driver · licença · Conexão local` ou `Contrato isolado`.
2. Preencha **Alias lógico** e **Prazo em segundos**; marque padrão e agentes.
3. Clique em **Registrar perfil**.
4. No cartão do alias, clique em **Testar conexão** (confere destino, login, TLS, versão, `SELECT 1` e privilégios; não mostra linhas). Resultado esperado contém “Somente leitura”.
5. (SQLite/PostgreSQL) **Ver metadados** mostra tabela e colunas.
6. (SQLite/PostgreSQL) **Consultar amostra** com **Depois do registro número** e **Linhas** (1 a 20). Valores aparecem mascarados (ex.: `A***`).

- **Logs/auditoria:** **Auditoria** do módulo (filtrada pelo próprio perfil).
- **Desativar/desfazer:** **Revogar *alias*** encerra a resolução imediatamente.

| Erro | Causa | Correção |
|---|---|---|
| `409 Alias ausente ou ambíguo` | Nome repetido ou dois padrões | Revogar o anterior ou usar outro nome |
| `409 Contrato sem driver instalado` | Teste em MySQL, MariaDB, Oracle, SQL Server | Esperado; só contrato de configuração |
| `502 Verifique certificado, conta e disponibilidade local` | Certificado de 30 dias expirado ou serviço parado | Refazer `lab32 up`; não reduzir verificação TLS |
| `403 Escrita desativada` | Tentativa de operação além de leitura | Não há ferramenta de escrita |
| `422 Perfil fora do contrato local` | Parâmetros alterados | Usar os parâmetros fixos |
| `429` | Já há uma consulta em curso (uma conexão concorrente) | Aguardar |

### Fichas

#### SQLite
**Classificação:** validado com serviço real (arquivo local do laboratório, `mode=ro`, `query_only`). sqlite3 3.46.1, domínio público.

#### PostgreSQL
**Classificação:** validado com serviço real (contêiner local descartável). psycopg 3.3.10, `verify-full`, leitor restrito, tempo de instrução 1 s.

#### MySQL 5.7 e MySQL 8
**Classificação:** adaptador implementado com contrato local (integração externa não verificada). Connector/J 8.0.33 e 9.3.0, destino `.invalid`, não distribuídos.

#### MariaDB
**Classificação:** adaptador implementado com contrato local (integração externa não verificada). MariaDB Connector/J 3.5.3.

#### Oracle
**Classificação:** adaptador implementado com contrato local (integração externa não verificada). python-oracledb 3.1.0 Thin, Oracle 12.1+.

#### SQL Server
**Classificação:** adaptador implementado com contrato local (integração externa não verificada). mssql-jdbc 12.10.0.

Para ativar qualquer contrato: aprovar distribuição, licença, versão do servidor, TLS e permissões antes de instalar ([48](../ciclo-3/etapa-48.md#matriz-de-compatibilidade)).

---

## 3. Serviços e Git (GLPI, Trello, Wiki, Ads, GitHub, Forgejo, Git)

Fonte: [etapa 46](../ciclo-3/etapa-46.md), `apps/api/adapters46.py`, `git46.py`, `apps/web/Services.jsx`.

- **Perfil e permissão:** consultar exige **Usar conexão**. **Sincronizar**, **Buscar revisão 2**, **Registrar retorno** e **Manter local/externo** só para o papel Autoria (Lia, Eva) com **Editar**. **Propor PR local** exige **Editar**. Artigo privado da Wiki exige **Acesso** em classificação Restrita (Ana vê; Lia não).
- **Caminho:** Integrações → Sistemas e APIs → aba Serviços e Git.
- **Campos:** **Serviço** (Trello, GLPI, Google Ads, Meta Ads, Wiki, GitHub, Forgejo); **Fonte** (Wiki: `manual` ou `operacao`); **Busca** (até 60 caracteres); para GitHub/Forgejo: **Demanda** e **Identificador do código testado (SHA)** (40 hexadecimais).

**Passo a passo — chamados e cartões (Lia)**

1. Selecione **GLPI** ou **Trello** e clique em **Consultar** (duas linhas por página; **Próxima página** avança).
2. Clique em **Sincronizar *ID*** — cria uma demanda (código D8xxxxx) na fila.
3. Clique em **Registrar retorno** (comentário apenas no contrato local).
4. Clique em **Buscar revisão 2**. Se a ficha local mudou, aparecem **Manter local** e **Manter externo**; a escolha não sobrescreve a ficha.

**Passo a passo — Git local e PR (terminal + portal)**

1. Na raiz: `python3 -B git46.py D01`. Cria commit e faz **git push** somente para um bare novo em `.local/bare46` (destino `file`, ramo `tarefa/D01`, main protegida, prazo 120 s). Anote o SHA impresso.
2. No portal, escolha **GitHub** ou **Forgejo**, informe **Demanda** `D01` e **Identificador do código testado (SHA)**, clique em **Propor PR local**. Status esperado: “Proposta de PR local”. Nenhuma PR é aberta.

- **Verificar:** Wiki mostra `Artigo privado · local:manual?curid=2` só para quem tem acesso; Ads mostram “Cliques”.
- **Logs/auditoria:** **Auditoria** do módulo (próprio perfil); demandas criadas aparecem na fila.
- **Desfazer:** registros permanecem; revisar manualmente tarefas abertas. Voltar às imagens da etapa 45 para retirar o módulo.

| Erro | Causa | Correção |
|---|---|---|
| Botão Sincronizar ausente | Perfil não é Autoria | Entrar como Lia ou Eva |
| `404` ao buscar revisão | ID inexistente no contrato | Sincronizar primeiro |
| Recusa em Propor PR | Ramo `main`, SHA inválido ou demanda inexistente | Usar `tarefa/<código>` e SHA de 40 caracteres |
| Artigo privado não aparece | Sem Acesso Restrita | Comportamento esperado |

### Fichas

#### GLPI
**Classificação:** adaptador implementado com contrato local (integração externa não verificada). GLPI 10 API V1, Ticket e ITILFollowup. **GLPI V2: não suportado.**

#### Trello
**Classificação:** adaptador implementado com contrato local (integração externa não verificada). REST 1, cartões e comentário local.

#### Wiki (MediaWiki)
**Classificação:** adaptador implementado com contrato local (integração externa não verificada). Action API `query.search`, fontes predefinidas. **Outras Wikis: não suportado** (exigem adaptador).

#### Google Ads
**Classificação:** adaptador implementado com contrato local (integração externa não verificada). v26, GAQL de campanha e cliques, sem orçamento. Uso real exigiria OAuth e developer token.

#### Meta Ads
**Classificação:** adaptador implementado com contrato local (integração externa não verificada). v27.0, insights por campanha. Exigiria `ads_read`.

#### GitHub
**Classificação:** adaptador implementado com contrato local (integração externa não verificada). REST 2022-11-28, leitura de ramos e proteção; proposta de PR apenas local.

#### Forgejo
**Classificação:** adaptador implementado com contrato local (integração externa não verificada). API v1.

#### Git
**Classificação:** validado com serviço real (Git 2.54.0 no processo isolado, push só para bare local `file`). Destinos de rede e force push indisponíveis.

---

## 4. Design e UX (etapa 49)

Fonte: [etapa 49](../ciclo-3/etapa-49.md), `apps/api/design49.py`, `apps/web/Design.jsx`.

- **Perfis:** Autoria (Lia/Eva) cria briefing e edita etapas; QA (Carla/Ivo) registra teste com pessoas; Produto (Ana/Bia) aprova (diferente da autoria); Engenharia (Rui/Bruno) recebe a entrega. Ver exige **Ler**; alterar exige **Editar**.
- **Caminho:** Produção por área → Texto, imagem, áudio, vídeo e documentos → aba Protótipos → **Ferramentas e limites** (fichas) e **Novo briefing**.
- **Campos do ativo:** **Ativo SVG ou PNG**, **Ferramenta de origem** (Figma, Canva, Sketch, Framer, Lunacy, Mockups), **Origem ou link**, **Licença** (Própria, Licenciada, Domínio público), **Texto alternativo**.
- **Exemplo:** briefing “Cadastro Aurora”, ativo `logo.svg` de origem Sketch, origem “exportação local”, licença Própria, texto alternativo “Logotipo Aurora”.

**Passo a passo:** (1) Lia: **Novo briefing** → **Criar briefing**; (2) **Editar etapas**: **Salvar jornada** (≥ 3 passos), **Salvar wireframe** (principal, vazio, erro), **Importar tokens** (JSON W3C), **Importar ativo**, **Salvar especificação** (320, 390, 768, 1024, 1280 px), **Gerar protótipo local**, **Executar revisão automática**; (3) Carla: **Registrar teste com pessoas**; (4) Ana: **Aprovar design**; (5) Rui: **Receber entrega para desenvolvimento**. Para conferir um contrato, em Ferramentas e limites clique **Validar contrato Figma** ou **Validar contrato Canva**.

- **Verificar:** linha “Entrega recebida por … · pacote … · Nenhuma publicação externa”.
- **Erros:** `422 Origem ou licença não autorizada`; `422 Pontos de quebra fora do catálogo`; DTD em SVG recusado; `403` quando a pessoa errada aprova.
- **Desfazer:** importar nova versão do ativo ou tokens invalida aprovação, revisão e teste e volta a Protótipo.

### Fichas

#### Figma
**Classificação:** adaptador implementado com contrato local (integração externa não verificada). Projeção de `GET /v1/files` e montagem de `GET /v1/images`. Dependente de plano: variáveis locais só Enterprise. Exigiria OAuth ou token de leitura.

#### Canva
**Classificação:** adaptador implementado com contrato local (integração externa não verificada). `GET /rest/v1/designs`, `POST /rest/v1/exports`. Exigiria integração registrada, OAuth com PKCE e revisão da Canva.

#### Sketch
**Classificação:** intercâmbio por arquivo (SVG, PNG, tokens JSON). Arquivo `.sketch` não processado.

#### Lunacy
**Classificação:** intercâmbio por arquivo. Sem API pública identificada.

#### Framer
**Classificação:** intercâmbio por arquivo (o código o rotula “Link ou plugin oficial”: registrar link e importar exportações). API de servidor não verificada.

#### Mockups (geradores de mockup)
**Classificação:** intercâmbio por arquivo, com licença declarada.

---

## 5. QA e evidências (etapa 50)

Fonte: [etapa 50](../ciclo-3/etapa-50.md), `apps/api/qa50.py`, `apps/web/QA.jsx`.

- **Perfis:** casos, importações, retestes e **Aprovar como QA humano** só QA (Carla/Ivo); **Marcar corrigido** por Autoria ou Engenharia; **Ferramentas por agente** por Produto (Autorizar ferramenta).
- **Caminho:** Qualidade → Qualidade e evidências → aba Casos e provas → **Ferramentas, edições e limites**.
- **Campos de importação:** **Arquivo**, **Formato** (Runner isolado (JSON), JUnit XML, k6 resumo JSON, JMeter JTL CSV, Jenkins testReport JSON, Coleção Postman ou Insomnia), **Ferramenta**, **SHA**, **Artefato**, **Ambiente**, **Versão dos testes**, **Pipeline** (Externo, qa50-api, qa50-perf, tela50, runtimes53), **Resultado sintético**.
- **Passo a passo:** terminal `sh qa50 api v1` → Carla **Salvar caso** → **Importar resultado** (abre defeito) → Lia **Marcar corrigido** com SHA → Carla **Registrar reteste** → **Liberação por versão** → **Aprovar como QA humano**. Para ferramentas externas, marque **Resultado sintético**. Para ver o contrato, **Montar requisição *edição***.
- **Desfazer:** execuções não são removidas; desativar o caso salvando-o de novo pela Qualidade.

### Fichas

#### Jira (Cloud REST v3 e Data Center REST v2)
**Classificação:** adaptador implementado com contrato local (integração externa não verificada).

#### Xray (Cloud REST v2 e Server/DC raven 1.0)
**Classificação:** adaptador implementado com contrato local (integração externa não verificada). Importação JUnit.

#### Zephyr Scale Cloud
**Classificação:** adaptador implementado com contrato local (integração externa não verificada).

#### Zephyr Squad
**Classificação:** não suportado (API própria não verificada; recusada pelo código).

#### TestRail
**Classificação:** adaptador implementado com contrato local (integração externa não verificada). API v2 `add_results_for_cases`.

#### Qase
**Classificação:** adaptador implementado com contrato local (integração externa não verificada). API v1 bulk.

#### Jenkins
**Classificação:** adaptador implementado com contrato local (integração externa não verificada). testReport JSON; `buildWithParameters` só descrito. Não instalado.

#### Cypress, Postman, Insomnia, JMeter, k6
**Classificação:** intercâmbio por arquivo, não instalados. JUnit (Cypress, Newman), coleção v2.1 / exportação v4 (viram casos “indisponível”), JTL CSV, `--summary-export` JSON.

#### Playwright, Runner isolado, Runtimes isolados
**Classificação:** validado com serviço real (execução local). Runner em contêiner sem rede, 20 s, alvo só no loopback.

---

## 6. Suporte e logs (etapa 51)

Fonte: [etapa 51](../ciclo-3/etapa-51.md), `apps/api/support51.py`, `apps/web/Support.jsx`.

- **Perfis:** exige **Usar conexão**. Operações (Davi) vê todos os setores; os demais, o próprio setor e Suporte. **Injetar falha sintética** para Autoria e Operações. **Autorizar execução humana** só Operações.
- **Caminho:** Atendimento → Chamados → aba Registros técnicos → **Integrações** (fichas) e **Consultas equivalentes em outras ferramentas**.
- **Campos de busca:** Últimas horas (1–24), Setor, Nível (INFO, WARN, ERROR), Erro, Demanda, Trace ID, Versão, Agente, Texto → **Buscar registros**.
- **Logs:** cada consulta grava hash dos filtros no diário (sem conteúdo). Segredos são mascarados antes de indexar.
- **Desfazer:** o expurgo é por Operações; **não há botão de expurgo na tela** (operação `purge` da API). Reiniciar a API limpa o buffer.

### Fichas

#### OpenTelemetry
**Classificação:** adaptador implementado com contrato local (integração externa não verificada). Importa OTLP/JSON; spans via `opentelemetry-api`. SDK e coletor não instalados.

#### Grafana Loki
**Classificação:** adaptador implementado com contrato local (integração externa não verificada). Push e `query_range` LogQL montados.

#### Grafana
**Classificação:** não suportado nesta etapa.

#### OpenSearch e Elasticsearch
**Classificação:** adaptador implementado com contrato local (integração externa não verificada). `_bulk` e `_search` bool/filter.

---

## 7. Analistas e BI (etapa 52)

Fonte: [etapa 52](../ciclo-3/etapa-52.md), `apps/api/bi52.py`, `apps/web/BI.jsx`.

- **Pré-requisito:** alias PostgreSQL registrado em Bancos de dados (seção 2) pelo mesmo setor.
- **Perfis:** ler exige **Usar conexão**; atualizar **Executar** + consentimento; publicar **Autorizar ferramenta** + consentimento + revisão aprovada. Relatório por Produto, Operações, Autoria ou Engenharia; revisão por QA (nunca o autor); consentimento só Produto.
- **Caminho:** Acompanhar → Relatórios → aba Análise de base.
- **Campos:** **Banco do setor (PostgreSQL)**, **Início**, **Fim, sem contar este dia** (até 92 dias), **Setores** → **Calcular**.
- **Exemplo:** alias `amostra`, 2026-11-01 a 2026-12-01, Técnico e QA. Esperado: Técnico 0,6667 e 12 h; QA 0,5 e 15 h.
- **Passo a passo:** **Calcular** → **Gerar relatório reprodutível** → **Baixar relatório Markdown** → Carla **Aprovar relatório** → Ana **Consentir publicação no Power BI** → **Montar publicação Power BI** (nada é enviado). **Enviar somente agregados ao modelo**: modelo externo desativado.
- **Erros:** `403` setor fora da restrição de linha; `409` alias de outro setor ou projeto; período > 92 dias recusado.
- **Desfazer:** revogar o alias na seção 2.

### Fichas

#### Power BI · Tableau · Looker · Qlik
**Classificação:** adaptador implementado com contrato local (integração externa não verificada). Dependente de edição/licença (ver **Matriz de capacidades** na tela). Endpoints “a confirmar” não conferidos.

#### Python (cálculo independente)
**Classificação:** validado com serviço real (contêiner local sem rede, `sh tests/bi52.sh`).

#### R
**Classificação:** não suportado (nenhuma imagem instalada).

---

## 8. Runtimes e formatos (etapa 53)

Fonte: [etapa 53](../ciclo-3/etapa-53.md), `apps/api/registry53.py`, `apps/web/Runtimes.jsx`.

- **Perfis:** ver exige **Ler**; **Declarar runtime** só Engenharia (Rui/Bruno); **Importar relatório** Engenharia ou QA.
- **Caminho:** Engenharia → Código e tecnologias → aba Formatos.
- **Passo a passo:** terminal `sh lab53 check` (12 condições) e `sh lab53 run` → no portal **Importar relatório** (`.local/share/53/report-*.json`) → **Encaminhar relatório** ao agente → **Declarar runtime do projeto** (Runtime, Versão, SHA-256 do lock, comandos build/lint/test/run) → **Declarar runtime**. **Validar formato** aceita arquivo até 64 KiB (XML, TXT, CSV, JSON, YAML; utf-8, latin-1, utf-16).
- **Erros:** relatório sem isolamento confirmado recusado; comando fora de build/lint/test/run recusado; lock alterado bloqueia.
- **Desfazer:** editar a declaração pela Engenharia; relatórios permanecem no diário.

### Fichas

#### Python 3.12, JavaScript (Node.js 22), TypeScript, SQL PostgreSQL, SQL SQLite
**Classificação:** validado com serviço real (contêiner local fixado por digest arm64, sem rede). TypeScript sem verificação de tipos.

#### Java, C, C++, Pascal (Free Pascal), R
**Classificação:** não suportado (sem imagem: bloqueado). Habilitação exige aprovar imagem e fixar digest. Delphi com VCL/FireMonkey: não suportado.

---

## Pontos não confirmados neste manual

- Qual perfil fictício além de Lia tem **Editar** para **Propor PR local** não foi verificado na tela.
- O expurgo de logs não tem botão; só operação de API.
- n8n não tem tela no portal; ficha baseada em [etapa 41](../ciclo-3/etapa-41.md) e [54](../ciclo-3/etapa-54.md).
