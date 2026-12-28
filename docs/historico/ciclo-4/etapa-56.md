# 56 — Auditoria do ciclo 4 e linha de base

Base d83e3415f91c25d5f0a0a3aa78ee30ed0c0287bc (ponta de forgeia/ciclo-3-31-55). Branch forgeia/ciclo-4-56-80. Somente diagnóstico e documentação. Única adição de código: o teste não destrutivo `tests/trace56.py`, que roda em transação desfeita.

## Pré-requisito do ciclo 3

| Item | Resultado |
|---|---|
| Commit com ForgeIA-Step: 55 no servidor | d83e3415f91c25d5f0a0a3aa78ee30ed0c0287bc em origin/forgeia/ciclo-3-31-55 (`git ls-remote` e `git log`) |
| docs/ciclo-3/relatorio-final.md, README.md, docs/manuais/README.md | Presentes na base |
| Roteiro | 25 arquivos numerados 56–80, sem lacuna nem duplicata, mais CATALOGO, CORRECAO, FONTES, GIT, INICIAR, LEIA-ME e MESTRE. Hashes no índice |
| CI | Sem workflows nem hooks ativos: sem CI obrigatória detectada |

## Inventário do que existe

| Família | Módulos existentes (apps/api) | Telas (apps/web) | Observação |
|---|---|---|---|
| Agentes e especialidades | agents.py (15 especialidades), roster.py, delegation.py, office.py | Roster.jsx, Coordination.jsx, Office/Live | Agente tem especialidade e ferramentas avulsas (QA 50); não há Persona nem Kit |
| Skills | skills.py (Rascunho → Aprovada → Ativa → Inativa/Bloqueada, aprovador distinto, escopos Organização…Agente) | Skills.jsx | Base para Skill versionada da 57 |
| Biblioteca de ferramentas | library.py (abas Ferramentas, Integrações, Regras, Documentos, Capacidades; Rascunho → Validado → Revisado → Publicado → Suspenso/Depreciado) | Library.jsx | Sem esquema tipado de entrada e saída nem classe de risco |
| IA | connections.py (OpenAI, Anthropic, Gemini Developer, DeepSeek, Compatível, sempre simulador), local_ai.py, model_profiles.py, routing.py (Fixo, Preferência ordenada, Automático limitado) | Connections, LocalAI, Models, Routing | Só texto; sem imagem, vídeo, áudio, embeddings unificados nem proveniência |
| Conectores e APIs | connectors.py (39), service40.py (REST, GraphQL, OpenAPI), webhooks41, inbox42 | Integrations, Clients, Webhooks, Inbox | API v1 própria existe; não há cliente genérico de APIs de terceiros nem proteção SSRF dedicada |
| MCP | assistant43.py (servidor Streamable HTTP, SDK oficial mcp 2.4.0) | Clients | Sem cliente MCP de terceiros nem MCP Builder |
| Comunicação | mail44.py, notify45.py | Mail, Notify | Sem envio real; Web Push ausente |
| Serviços | adapters46.py (Trello, GLPI, Wiki, Google Ads, Meta Ads, GitHub, Forgejo), git46.py | Services | Contratos locais |
| Conhecimento | editor47.py (11 tipos, inclusive Skill, Procedimento, Contrato), memories.py | Editorial, Memories | Reaproveitável para skills e POPs |
| Dados | databases48.py, data48.py, data52.py, bi52.py | Databases, BI | Base da área Dados |
| Design, QA, suporte | design49.py, qa50.py, support51.py | Design, QA, Support | Tokens, WCAG, QA por SHA, logs mascarados |
| Execução isolada | runtimes53.py, registry53.py, formats53.py, qa50runner.py, code_agent.py | Runtimes, CodeAgent | Runner sem rede reutilizável por 62–67 |
| Processos | designer.py, units.py (Fábrica de Software 11 etapas, Agência de Marketing 5 etapas), software.py | Designer, Units | Orquestração humana por etapa |

Totais na base: 56 módulos Python em apps/api, 38 telas JSX, 11 migrações Alembic. Estado administrativo em admin_log por snapshots, sem tabela nova por módulo desde a etapa 32. Rotas: ver [manual 16](../manuais-anteriores/16-inventario-recursos.md).

**Imagem da API:** tem `mcp` e `jsonschema`. Não tem python-docx, openpyxl, python-pptx, pypdf, Pillow, reportlab, PyYAML nem httpx.

**Motor:** não há imagem local de LibreOffice, LanguageTool nem FFmpeg. O FFmpeg e o Java existem só no host macOS, que está fora do isolamento exigido.

**Flags:** só `FORGEIA_DISABLED_PROJECTS`, por organização e só na pilha lab-ciclo; o `lab32` recusa outras variáveis `FORGEIA_`.

## Matriz requisito → módulo → lacuna → etapa → risco → retorno

| Requisito | Módulo existente | Lacuna | Etapa | Risco | Retorno |
|---|---|---|---|---|---|
| Persona, Skill, Ferramenta e Kit separados; herança e aprovação distinta | agents.py, skills.py, library.py, roster.py | Entidades Persona e Kit, esquema tipado e classe de risco, permissões efetivas | 57 | Quebrar contratos da 40 e 43 que leem agentes | Novo módulo em admin_log sem migração destrutiva; flag do módulo; `git revert` |
| Orquestrador por área e geral, plano aprovado, revisão por outra persona | designer.py, delegation.py, durable.py | Plano estruturado, limites por orquestrador, detecção de laços, árvore no escritório | 58 | Autoaprovação, laço de delegação | Plano em simulação; desligar flag volta ao Designer |
| Central de APIs de terceiros com OpenAPI, SSRF e cofre | connectors.py, service40.py, cofre de bibliotecas | Cliente genérico, lista permitida, Problem Details, limite de taxa, idempotência | 59 | SSRF, vazamento de segredo | Servidor fictício local; revogação; flag |
| Cliente MCP de terceiros e MCP Builder | assistant43.py | Cliente stdio/HTTP, hash da definição, envenenamento de ferramenta | 60 | Ferramenta maliciosa, repasse de token | Servidores locais de teste; revogação |
| Gateway multimodal com jobs, orçamento e proveniência | connections.py, routing.py, durable.py | Modalidades além de texto, ativos com hash, rótulo de IA | 61 | Chamada paga indevida | Modo simulado determinístico por padrão |
| Texto e revisão linguística | — | Corretor aberto local, tons, diffs por sugestão | 62 | Depende de LanguageTool (Java, LGPL) em contêiner: imagem ausente | Decisão de download registrada antes; senão corretor próprio por regras |
| Imagem, Canva, Nano Banana | design49.py (SVG, PNG) | Geração simulada, composição local (Pillow ausente), adaptadores desativados | 63 | Direitos de imagem, custo | Adaptadores desativados sem credencial |
| Vídeo | — | Montagem FFmpeg em contêiner sem rede | 64 | FFmpeg só no host | Decisão de imagem FFmpeg fixada por digest |
| Áudio | — | Síntese simulada, normalização FFmpeg | 65 | Clonagem de voz | Bloqueio por consentimento |
| Documentos DOCX, XLSX, PPTX, PDF | editor47.py (Markdown) | Bibliotecas abertas e LibreOffice em contêiner | 66 | Macros e arquivos malformados | Wheels com hash e imagem fixada sob decisão |
| Ferramentas técnicas | runtimes53.py, formats53.py, databases48.py, git46.py | Linters (stylelint, markdownlint, sqlfluff, hadolint, shellcheck, PSScriptAnalyzer) ausentes | 67 | Fuga do runner, socket Docker | Runner 53; linters indisponíveis marcados |
| Kits por área (Programação … Direção) | conforme matriz de habilidades | Ver [matriz-habilidades.md](matriz-habilidades.md) | 68–77 | Reimplementar a base | Kits sobre 57–67 apenas |
| Interoperabilidade de kits | portable.py, promotion.py, service40, webhooks41, assistant43 | Pacote de kits, AsyncAPI, SDK de exemplo | 78 | Importar kit sem aprovação | Pacote assinado e aprovação |
| Ensaio e documentação | tests/ensaio54.sh, manuais 01–16 | Ampliar para dez áreas; manuais 17–30 | 79, 80 | — | — |

## Habilidades do catálogo

Uma linha por habilidade em [matriz-habilidades.md](matriz-habilidades.md). Das 42 obrigatórias: 0 prontas, 10 parciais, 31 ausentes e 1 dependente de fornecedor (ad-creative em uso real). Áreas extras: Dados parcial; Vendas, Direção, Conteúdo e Financeiro ausentes. Ausência de evidência foi registrada como ausência, nunca como sucesso.

## Projetos e produtos de terceiros

Consultados nas páginas oficiais em 2026-12-22. Nada foi instalado, contratado ou baixado. Conteúdo das páginas tratado como dado.

| Item | Fonte oficial | Licença | Integração suportada | Custo e restrições | Decisão proposta |
|---|---|---|---|---|---|
| Skills da Anthropic (frontend-design, web-artifacts-builder, canvas-design, algorithmic-art, theme-factory, mcp-builder, skill-creator, webapp-testing, docx, xlsx, pdf, internal-comms) | github.com/anthropics/skills | O README declara Apache 2.0 para muitas skills e para docx, pdf, pptx e xlsx; licença por pasta não conferida item a item | Pastas SKILL.md, plugin do Claude Code | Uso em Claude.ai exige plano pago; repositório "para demonstração e ensino" | Reimplementar comportamento no ForgeIA, citando a fonte; conferir LICENSE de cada pasta antes de reaproveitar texto |
| Superpowers | github.com/obra/superpowers | MIT | Plugin de skills | Telemetria opcional desligável | Reimplementar fluxo planejar → testar → revisar como skill própria |
| Context7 | github.com/upstash/context7 | MIT (servidor MCP); backend e crawler privados | Servidor MCP remoto, CLI, API REST | Chave gratuita recomendada; serviço externo | Índice local por pacote e versão; adaptador MCP oficial desativado |
| Claude-Mem | github.com/thedotmack/claude-mem | Apache 2.0 (versão 17.18.1) | Plugin do Claude Code, serviço MCP local | Telemetria e atualização automática ligadas por padrão; Cloud Sync pago (US$ 12/mês) | Reimplementar memória com resumos aprovados sobre memories.py |
| ui-ux-pro-max | github.com/nextlevelbuilder/ui-ux-pro-max-skill | MIT | Skill/plugin, CLI npm | README declara 80 estilos (51 ativos), 194 paletas, 74 pares de fontes; versão Premium comercial | Catálogo próprio com contagem verificada; não copiar dados |
| Nano Banana | aistudio.google.com/docs/image-generation (redirecionado de ai.google.dev) | Termos do Gemini API | API Gemini; legado gemini-2.5-flash-image, atuais listados incluem gemini-3.1-flash-image e gemini-3-pro-image | Sem camada gratuita para imagem; marca d'água SynthID em todas as imagens | Adaptador com contrato local, desativado sem credencial e aceite de custo |
| Canva | canva.dev/docs/connect e canva.dev/docs/apps | Termos do Canva Developers | Connect API (REST, OpenAPI publicado), Apps SDK | Exigências de plano por recurso não confirmadas na página lida; APIs em preview podem mudar | Contrato local a partir do OpenAPI publicado, desativado |
| LanguageTool | dev.languagetool.org/http-server | Não informada na página lida (projeto aberto; conferir LICENSE do repositório antes da 62) | Servidor HTTP local em Java (`/v2/check`) | Regras de IA só na nuvem; local aceita só conexões locais | Imagem em contêiner sem rede, sujeita a decisão de download |
| C2PA | spec.c2pa.org | Conteúdo CC BY 4.0 | Manifesto de proveniência | Página lista 2.5 e downloads 2.3 | Registrar proveniência compatível com o modelo C2PA; sem assinatura real |
| FFmpeg, LibreOffice, Playwright | ffmpeg.org, libreoffice.org, playwright.dev | LGPL/GPL conforme build; MPL-2.0; Apache-2.0 (licenças conhecidas, a reconferir na etapa de uso) | Binários em contêiner | Imagens ausentes localmente | Fixar por digest após decisão registrada |

## Linha de base (simulação, 2026-12-22)

| Medida | Valor |
|---|---|
| `/api/health` (20 chamadas) | mediana 52,0 ms, p95 66,1 ms |
| Administração · Pessoas e agentes (10) | mediana 137 ms, p95 236 ms |
| Administração · Biblioteca (10) | mediana 254 ms, p95 523 ms |
| Administração · IA · Conexões (10) | mediana 109 ms, p95 126 ms |
| Administração · Central de integrações (10) | mediana 106 ms, p95 217 ms |
| backlog Consultar (10) | mediana 106 ms, p95 186 ms |
| Fila `jobs` | nenhuma linha visível |
| Banco | 12 MB, 1478 eventos em admin_log, 104 em demand_events |
| Memória | api 100,7 MiB, worker 38,2 MiB, web 29,9 MiB, db 25,9 MiB, data48 65,7 MiB (limites 384/192 MiB) |
| Disco | VM 19 GB, 7% usado; volumes 2,2 GB; imagens 1,24 GB |
| Regressão de referência | ensaio 54 com 57/57 OK em 20261222T014152.tsv |

## Rastreio de pedido de conteúdo

`docker exec -i forgeia33-simulation-api-1 python - < tests/trace56.py`. Executa em transação desfeita ao final, sem efeito persistente.

| Etapa | Quem | Ação |
|---|---|---|
| Importar Agência de Marketing, publicar e ativar o processo | Bia | Prévia, importação, publicação e ativação |
| Briefing | Bia | distribute |
| Conteúdo | Eva | approve |
| Design | Bruno | distribute |
| Revisão | Ivo | approve |
| Aprovação final | Bia | approve (Eva recusada com 403) |

Resultado observado: fluxo concluído em 0,229 s até a aprovação humana final.

**Primeira lacuna:** a etapa Conteúdo é só uma decisão humana. Não existe geração por IA, revisão linguística, imagem, persona nem kit, e nenhuma ferramenta é conferida contra um kit.

## Ordem de migração, flags e retorno

1. **Ordem:** 57 (modelo Persona, Skill, Ferramenta, Kit) → 58 (orquestração) → 59 e 60 (centrais de API e MCP) → 61 (gateway) → 62–66 (modalidades e documentos) → 67 (ferramentas técnicas) → 68–77 (kits por área) → 78 (interoperabilidade) → 79 (ensaio) → 80 (documentação).
2. **Flags:** um interruptor por módulo novo do ciclo 4, registrado no diário administrativo de cada organização e ambiente. Proposta: ligado em simulation; desligado por padrão em staging e production até aprovação. Desligar oculta a tela e recusa operações no servidor, sem apagar dados.
3. **Retorno:** estado em admin_log por snapshots, sem migração destrutiva. Qualquer migração nova será testada em banco descartável com restauração pelo recovery38. Reversão por `git revert` do commit da etapa, `sh lab32 build` e `sh lab32 up` por perfil.

## Riscos e decisões necessárias

- **62, 64, 65 e 66** precisam de software aberto que não existe localmente: LanguageTool (Java), FFmpeg em contêiner, LibreOffice e bibliotecas Python de documentos e imagem. O download de imagens e wheels fixados por hash precisa de decisão registrada em docs/decisoes.md. Sem ela, essas etapas usarão alternativa local declarada ou serão marcadas BLOQUEADA, conforme o critério obrigatório de cada uma.
- **Integrações comerciais** (Canva, Nano Banana, vídeo, áudio, CRMs) ficam desativadas até haver credencial autorizada e aceite de custo registrados.
- **Pesos de modelos** não serão baixados sem autorização registrada.

## Validação desta etapa

| Critério | Esperado | Observado | Evidência |
|---|---|---|---|
| Ciclo 3 concluído | ForgeIA-Step: 55 no servidor | Confirmado | d83e341 |
| Matriz com 42 habilidades e áreas extras | Uma linha por item | 42 linhas mais 5 áreas extras | matriz-habilidades.md |
| Terceiros com fonte, licença, integração, custo | Todos os citados | 10 linhas | tabela acima |
| Rastreio de pedido | Até a aprovação humana ou primeira lacuna | Ambos | tests/trace56.py (real, transação desfeita) |
| Linha de base | Tempos, filas, memória, disco | Medidos | tabela acima |
| Não destrutivo | Nenhum dado alterado | Transação desfeita; só leituras | — |

## Desfazer

`git revert` do commit da 56 remove docs/ciclo-4 e tests/trace56.py. Não há efeito em dados.

## Para a etapa 80

Comandos usados: `docker exec -i forgeia33-simulation-api-1 python - < tests/trace56.py`. Personas, skills e ferramentas afetadas: nenhuma alterada; o diagnóstico cobre todas as 42 habilidades.
