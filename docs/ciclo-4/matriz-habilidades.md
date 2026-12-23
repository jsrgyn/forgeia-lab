# Matriz de habilidades do ciclo 4

Uma linha por habilidade do CATALOGO.txt. Atualizada a cada etapa. Nada aqui contém segredos ou dados pessoais. Personas e pessoas são fictícias.

**Situação na etapa 56 (diagnóstico):** pronta, parcial, ausente, dependente de fornecedor ou não suportada.

**Nível alcançado:** contrato local, local real, validado com serviço real, intercâmbio por arquivo ou não suportado. Use "—" enquanto não houver entrega.

Base do diagnóstico: d83e341. Evidência "sem evidência" significa que nada no código comprova a habilidade.

## Sete áreas obrigatórias (42 habilidades)

| # | Área | Persona | Habilidade | Kit | Ferramentas previstas | Etapa | Situação 56 | Nível | Evidência | Condição de ativação |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Programação | Téo | superpowers (planejar e testar) | Programação | plano, TDD, depuração, revisão; runner 53, QA 50 | 68 | parcial | — | apps/api/designer.py (plano e revisão por pessoa distinta), apps/api/qa50.py (QA por SHA), apps/api/code_agent.py (contêiner sem rede); sem ciclo TDD como skill | Kit aprovado por pessoa distinta |
| 2 | Programação | Téo | context7 (documentação por versão) | Programação | índice local por pacote e versão; adaptador MCP oficial opcional | 68 | ausente | — | sem evidência (editor47 versiona documentos internos, não bibliotecas) | Índice local; MCP oficial só com chave gratuita registrada |
| 3 | Programação | Téo | mcp-builder | Programação | gerador de servidor MCP com SDK oficial | 60, 68 | ausente | local real | [Builder interno](etapa-60.md), ensaio 269d9e | Revisão distinta e kit da 68 pendente |
| 4 | Programação | Téo | skill-creator | Programação | criar, avaliar, medir e versionar skills | 57, 68 | parcial | contrato local (57: criar, versionar, testar contra exemplos; medição na 68) | apps/api/kits57.py (skill versionada com entradas, saídas, exemplos e testes; envio só com testes aprovados; aprovador distinto), tests/kits57.py | Aprovação distinta |
| 5 | Programação | Téo | webapp-testing | Programação | Playwright em navegador isolado | 68 | parcial | — | tests/tela*.mjs usam Playwright no host; não há ferramenta de agente nem navegador isolado em contêiner | Navegador em contêiner sem rede |
| 6 | Programação | Téo | memoria-entre-conversas | Programação | resumos aprovados, busca, expiração, esquecimento | 68 | parcial | — | apps/api/memories.py (fontes aprovadas, expurgo lógico); sem resumo de sessão nem expiração | Isolamento por projeto |
| 7 | Design | Lia | frontend-design | Design | direção visual com justificativa; tokens 49 | 69 | parcial | — | apps/api/design49.py (tokens DTCG, revisão WCAG automática) | Revisão por outra persona |
| 8 | Design | Lia | web-artifacts-builder | Design | HTML único autocontido | 69 | ausente | — | sem evidência | Sem publicação externa |
| 9 | Design | Lia | canvas-design | Design | pôster PNG e PDF | 63, 66, 69 | ausente | local real | [Composição e exportação 63](etapa-63.md) | Kit da 69 pendente |
| 10 | Design | Lia | algorithmic-art | Design | arte por código com semente (SVG, Canvas) | 69 | ausente | — | sem evidência (sanitizador SVG da 49 reutilizável) | — |
| 11 | Design | Lia | ui-ux-guia-de-estilos | Design | catálogo próprio com contagem verificada | 69 | ausente | — | sem evidência | Catálogo próprio; não copiar o ui-ux-pro-max (MIT, apenas referência) |
| 12 | Design | Lia | theme-factory | Design | 10 ou mais temas com contraste WCAG 2.2 | 69 | ausente | — | sem evidência (portal tem um tema) | Fontes de licença livre |
| 13 | Marketing | Rui | seo-audit | Marketing | rastreamento local de site fictício | 70 | ausente | — | sem evidência | Sites fictícios locais |
| 14 | Marketing | Rui | programmatic-seo | Marketing | páginas em escala sem duplicação | 70 | ausente | — | sem evidência | — |
| 15 | Marketing | Rui | ai-seo | Marketing | dados estruturados, fontes, perguntas frequentes | 70 | ausente | — | sem evidência | — |
| 16 | Marketing | Rui | cro | Marketing | hipóteses e testes A/B sintéticos | 70 | ausente | — | sem evidência | Métricas sintéticas |
| 17 | Marketing | Rui | ad-creative | Marketing | variantes dentro dos limites por rede; Ads 46 em simulação | 70 | dependente de fornecedor | — | apps/api/adapters46.py (Google Ads e Meta Ads só por contrato local); sem geração de variantes | Credencial autorizada para uso real |
| 18 | Marketing | Rui | marketing-psychology | Marketing | lista versionada de práticas proibidas | 70 | ausente | — | sem evidência | — |
| 19 | Social & Conteúdo | Bia | social | Social & Conteúdo | posts, carrosséis, roteiros por rede | 71 | ausente | — | sem evidência; rastreio 56 mostra etapa Conteúdo só como decisão humana | Agendamento simulado |
| 20 | Social & Conteúdo | Bia | copywriting | Social & Conteúdo | texto pelo gateway e revisão 62 | 62, 71 | ausente | local real | [Revisão 62](etapa-62.md) e gateway simulado | Kit e persona da 71 pendentes |
| 21 | Social & Conteúdo | Bia | content-strategy | Social & Conteúdo | pilares, funil e calendário | 71 | ausente | — | sem evidência | — |
| 22 | Social & Conteúdo | Bia | video | Social & Conteúdo | roteiro e briefing para a 64 | 64, 71 | ausente | local real | [Montagem 64](etapa-64.md) | Kit da 71 pendente |
| 23 | Social & Conteúdo | Bia | lead-magnets | Social & Conteúdo | checklists, guias e e-books em PDF | 66, 71 | ausente | local real | [Motor de formatos 66](etapa-66.md), atribuição ao kit ainda pendente | Motor de documentos 66 |
| 24 | Social & Conteúdo | Bia | emails | Social & Conteúdo | sequências com consentimento e descadastro, sem envio | 71 | parcial | — | apps/api/mail44.py (contas, rotas, modelos, entrega controlada), apps/api/notify45.py (consentimento); sem sequências nem descadastro | Sem envio real |
| 25 | Finanças | Otávio | financial-statements | Finanças | DRE, balanço e fluxo em XLSX | 66, 74 | ausente | local real | [Motor de formatos 66](etapa-66.md), atribuição ao kit ainda pendente | Motor de documentos 66 |
| 26 | Finanças | Otávio | variance-analysis | Finanças | orçado × realizado | 74 | ausente | — | sem evidência | — |
| 27 | Finanças | Otávio | reconciliation | Finanças | conciliação com OFX ou CSV fictício | 74 | ausente | — | sem evidência | — |
| 28 | Finanças | Otávio | cash-flow-snapshot | Finanças | caixa 30/60/90 dias | 74 | ausente | — | sem evidência | — |
| 29 | Finanças | Otávio | invoice-chase | Finanças | régua de cobrança sem envio | 74 | ausente | — | sem evidência | Sem envio real |
| 30 | Finanças | Otávio | pricing | Finanças | cenários de preço e margem | 74 | ausente | — | sem evidência | — |
| 31 | Operações | Nina | process-doc | Operações | POPs | 75 | parcial | — | apps/api/editor47.py (tipo Procedimento, versões e revisão) | — |
| 32 | Operações | Nina | incident-response | Operações | triagem até pós-mortem | 75 | parcial | — | apps/api/inbox42.py (triagem), apps/api/support51.py (investigação por trace, sem correção automática); sem pós-mortem | Suporte sem correção automática |
| 33 | Operações | Nina | runbook | Operações | passo a passo com verificação e retorno | 75 | parcial | — | docs/ciclo-3/etapa-54.md (guia e contingência manuais); sem execução simulada por persona | — |
| 34 | Operações | Nina | status-report | Operações | indicadores, riscos e decisões | 75 | parcial | — | apps/api/live.py, apps/api/bi52.py e Visão geral; sem relatório de status | — |
| 35 | Operações | Nina | internal-comms | Operações | comunicados e perguntas frequentes | 62, 75 | ausente | — | sem evidência (modelos de e-mail da 44 reutilizáveis) | Revisão 62 |
| 36 | Operações | Nina | xlsx | Operações | planilhas com fórmulas | 66, 75 | ausente | local real | [Motor de formatos 66](etapa-66.md), atribuição ao kit ainda pendente | Motor de documentos 66 |
| 37 | Jurídico | Dora | review-contract | Jurídico | análise por cláusula em DOCX rastreado | 66, 76 | ausente | local real | [Motor de formatos 66](etapa-66.md), atribuição ao kit ainda pendente | Aprovação humana designada |
| 38 | Jurídico | Dora | triage-nda | Jurídico | verde, amarelo, vermelho | 76 | ausente | — | sem evidência | — |
| 39 | Jurídico | Dora | legal-risk-assessment | Jurídico | matriz probabilidade × impacto | 76 | ausente | — | sem evidência | — |
| 40 | Jurídico | Dora | compliance-check | Jurídico | LGPD, publicidade, acessibilidade | 76 | ausente | — | sem evidência (revisão WCAG da 49 reutilizável) | Bloqueio de lançamento |
| 41 | Jurídico | Dora | docx | Jurídico | Word com controle de alterações | 66, 76 | ausente | local real | [Motor de formatos 66](etapa-66.md), atribuição ao kit ainda pendente | Motor de documentos 66 |
| 42 | Jurídico | Dora | pdf | Jurídico | ler, mesclar e preencher | 66, 76 | ausente | local real | [Motor de formatos 66](etapa-66.md), atribuição ao kit ainda pendente | Motor de documentos 66 |

## Áreas extras

| Área | Persona | Escopo | Etapa | Situação 56 | Nível | Evidência | Condição |
|---|---|---|---|---|---|---|---|
| Conteúdo | Bia | coberto por Social & Conteúdo e kits multimodais | 62–65, 71 | ausente | contrato local | [Texto](etapa-62.md), [imagem](etapa-63.md), [vídeo](etapa-64.md) e [áudio](etapa-65.md) | Kit da 71 pendente |
| Vendas | Caio | CRM fictício, prospecção, qualificação, proposta, objeções, follow-up, previsão, funil | 72 | ausente | — | sem evidência | CRMs de terceiros só por 59 e 60, desativados |
| Dados | Vera | dados sintéticos, perfil, consulta por alias, estatística, anomalias, visualização | 73 | parcial | — | apps/api/bi52.py, apps/api/databases48.py, data52.py (métricas por alias com conferência independente) | Alias somente leitura |
| Direção (CEO) | Helena | OKRs, cenários, riscos, painel somente leitura, relatório | 77 | ausente | — | Visão geral e Fábrica ao vivo mostram indicadores, sem OKR nem cenários | Decisão humana |
| Financeiro | Otávio | coberto por Finanças | 74 | ausente | — | sem evidência | — |

## Atualização da etapa 57

Base comum entregue em contrato local (apps/api/kits57.py). Cada habilidade da tabela passa a ser cadastrável como skill ou ferramenta, agrupada em kit da área e concedida à persona da coluna "Persona". As 10 personas (Téo, Lia, Rui, Bia, Caio, Vera, Otávio, Nina, Dora e Helena) existem em rascunho após a migração `c4-57`. A condição de ativação comum a todas as linhas é: kit aprovado e ativado por pessoa diferente do autor e atribuído à persona; sem isso, a recusa acontece no servidor. Só a linha 4 (skill-creator) mudou de nível; as demais continuam com o nível "—" até a etapa da sua área.

## Atualização da etapa 58

Orquestrador geral e orquestradores por área (apps/api/orch58.py) transformam pedidos em planos com persona, kit, critérios e testes previstos. Nada executa sem aprovação humana, e cada entrega é revisada por outra persona e pelo verificador declarado no kit. Isso cobre a parte "planejar e revisar" da linha 1 (superpowers) em contrato local; TDD e depuração ficam para a 68. Nenhuma outra linha mudou de nível. A condição de ativação comum passa a incluir: kit com verificador declarado e persona atribuída a agente ativo.

## Atualização da etapa 67

Base técnica em nível local real (apps/api/tech67.py e serviço tools67): HTML5, CSS, SVG, Markdown, JSON, YAML, SQL, Dockerfile, Compose, Git, shell, bash, PowerShell, SSH e prompts, com linters abertos e execução sem rede. Cada tipo é registrável como ferramenta tec-&lt;tipo&gt; no catálogo da 57 e só chega a uma persona por kit aprovado. Habilidades apoiadas: superpowers e webapp-testing (68), mcp-builder (Compose e Dockerfile), dados (SQL por alias, 73). Condição: perfil simulation; produção apenas em destino descartável. [Evidência](etapa-67.md).

## Resumo da etapa 56

| Situação | Quantidade (42 obrigatórias) |
|---|---|
| Pronta | 0 |
| Parcial | 10 |
| Ausente | 31 |
| Dependente de fornecedor | 1 |
| Não suportada | 0 |
