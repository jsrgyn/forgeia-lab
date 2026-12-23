# Matriz de habilidades do ciclo 4

Uma linha por habilidade do CATALOGO.txt. Atualizada a cada etapa. Nada aqui contém segredos ou dados pessoais. Personas e pessoas são fictícias.

**Situação na etapa 56 (diagnóstico):** pronta, parcial, ausente, dependente de fornecedor ou não suportada.

**Nível alcançado:** contrato local, local real, validado com serviço real, intercâmbio por arquivo ou não suportado. Use "—" enquanto não houver entrega.

Base do diagnóstico: d83e341. Evidência "sem evidência" significa que nada no código comprova a habilidade.

## Sete áreas obrigatórias (42 habilidades)

| # | Área | Persona | Habilidade | Kit | Ferramentas previstas | Etapa | Situação 56 | Nível | Evidência | Condição de ativação |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Programação | Téo | superpowers (planejar e testar) | Programação | plano, TDD, depuração, revisão; runner 53, QA 50 | 68 | parcial | local real | [68](etapa-68.md): plano aprovado, vermelho, depuração, verde, revisão Ada e QA 50; skill superpowers-plano-tdd | Kit Programação · Téo ativo; agente Téo agente |
| 2 | Programação | Téo | context7 (documentação por versão) | Programação | índice local por pacote e versão; adaptador MCP oficial opcional | 68 | ausente | local real (índice); contrato local (MCP oficial) | [68](etapa-68.md): versão do lock, 1.4.0 × 2.0.0, versão sem índice recusada | Context7 MCP exige rede e chave; context7-mcp em rascunho |
| 3 | Programação | Téo | mcp-builder | Programação | gerador de servidor MCP com SDK oficial | 60, 68 | ausente | local real | [60](etapa-60.md) Builder e [68](etapa-68.md) skill mcp-builder no kit | Kit Programação · Téo ativo |
| 4 | Programação | Téo | skill-creator | Programação | criar, avaliar, medir e versionar skills | 57, 68 | parcial | local real | [68](etapa-68.md): reprovada 0% e envio recusado, nova versão 100% | Avaliação aprovada da versão antes do envio |
| 5 | Programação | Téo | webapp-testing | Programação | Playwright em navegador isolado | 68 | parcial | local real | [68](etapa-68.md): Playwright 1.56.1 + Chromium 156 no tools67 sem rede, captura PNG | Perfil simulation |
| 6 | Programação | Téo | memoria-entre-conversas | Programação | resumos aprovados, busca, expiração, esquecimento | 68 | parcial | local real | [68](etapa-68.md): aprovação por outra pessoa, nova sessão, Boreal isolado, esquecida e expirada | Tabela memory68 (migração 0012) |
| 7 | Design | Lia | frontend-design | Design | direção visual com justificativa; tokens 49 | 69 | parcial | local real | [69](etapa-69.md): skill frontend-design escolhe direção do guia pelos termos do briefing, justifica com contraste aferido e gera tokens DTCG aceitos pela 49 | Kit Design · Lia ativo; agente Lia agente; revisão Mila |
| 8 | Design | Lia | web-artifacts-builder | Design | HTML único autocontido | 69 | ausente | local real | [69](etapa-69.md): app em um único HTML com CSP default-src 'none', sem http(s) nem //, renderizado no Chromium isolado (4 passos, 0 requisições) | Sem publicação externa; revisão humana antes de uso externo |
| 9 | Design | Lia | canvas-design | Design | pôster PNG e PDF | 63, 66, 69 | ausente | local real | [69](etapa-69.md): pôster A4 1240×1754 PNG e PDF de 1 página conferidos (xref, MediaBox, imagem igual ao PNG), ilustração aprovada da 63 | Fontes DejaVu na imagem (sh prepare69) |
| 10 | Design | Lia | algorithmic-art | Design | arte por código com semente (SVG, Canvas) | 69 | ausente | local real | [69](etapa-69.md): mulberry32 em Python e JavaScript, mesma semente gera SVG e captura Canvas idênticos, outra semente difere; SVG sem remoções no sanitizador da 49 | Kit Design · Lia ativo |
| 11 | Design | Lia | ui-ux-guia-de-estilos | Design | catálogo próprio com contagem verificada | 69 | ausente | local real | [69](etapa-69.md): apps/api/kit69/guia.json com 40 entradas (8 categorias × 5), contagem conferida no servidor e na tela contra este registro | Catálogo próprio; ui-ux-pro-max (MIT) só como referência de formato |
| 12 | Design | Lia | theme-factory | Design | 10 ou mais temas com contraste WCAG 2.2 | 69 | ausente | local real | [69](etapa-69.md): 12 temas, 13 pares cada recalculados de forma independente, fontes DejaVu e Liberation com licença registrada; tema aplicado ao portal e restaurado | Aplicação por Produto; fontes de licença livre |
| 13 | Marketing | Rui | seo-audit | Marketing | rastreamento local de site fictício | 70 | ausente | local real | [70](etapa-70.md): site Horta Aurora servido em 127.0.0.1 no contêiner, robots respeitado, 15/15 problemas plantados com prioridade e correção, 0 falsos positivos; motivos de não ranquear com métricas sintéticas | Kit Marketing · Rui ativo; agente Rui agente; revisão Nara |
| 14 | Marketing | Rui | programmatic-seo | Marketing | páginas em escala sem duplicação | 70 | ausente | local real | [70](etapa-70.md): 50 páginas de CSV com slug, título e descrição únicos, Jaccard máximo 0,589 < 0,6, ≥ 120 palavras e 5 fatos; quase duplicata de controle (0,888) recusada; auditoria das 50 sem achados | Critérios do laboratório; sem publicação |
| 15 | Marketing | Rui | ai-seo | Marketing | dados estruturados, fontes, perguntas frequentes | 70 | ausente | local real | [70](etapa-70.md): artigo com resposta curta, fontes com sha256, JSON-LD Organization/Article/FAQPage igual ao texto visível; adulterações reprovadas | Sem validador externo (rede) |
| 16 | Marketing | Rui | cro | Marketing | hipóteses e testes A/B sintéticos | 70 | ausente | local real | [70](etapa-70.md): formulário analisado, hipótese Se/então/medido por com amostra de duas proporções (8 511 por variante) e teste z conferidos de forma independente; teste com amostra insuficiente inconclusivo | Métricas sintéticas |
| 17 | Marketing | Rui | ad-creative | Marketing | variantes dentro dos limites por rede; Ads 46 em simulação | 70 | dependente de fornecedor | local real (variantes); contrato local (Google Ads e Meta) | [70](etapa-70.md): 15 títulos ≤ 30, 4 descrições ≤ 90, 3 variantes Meta; acima do limite ou com prática proibida recusados; limites v1.0.0 não reconferidos online; contrato da 46 com enabled=false, sent=false | Conta de anunciante e credencial autorizadas para uso real |
| 18 | Marketing | Rui | marketing-psychology | Marketing | lista versionada de práticas proibidas | 70 | ausente | local real | [70](etapa-70.md): praticas-proibidas v1.0.0 (10 práticas), técnicas éticas exigem evidência, recusa 422 com id e versão registrada só com hash e tamanho | Mudança da lista por Produto com revisão de QA |
| 19 | Social & Conteúdo | Bia | social | Social & Conteúdo | posts, carrosséis, roteiros por rede | 71 | ausente | local real | [71](etapa-71.md) e997d1, calendário, carrossel, vídeo, PDF e sequência local | Kit ativo, revisão Tereza, aprovação humana e agendamento simulado |
| 20 | Social & Conteúdo | Bia | copywriting | Social & Conteúdo | texto pelo gateway e revisão 62 | 62, 71 | ausente | local real | [71](etapa-71.md) e997d1, calendário, carrossel, vídeo, PDF e sequência local | Kit ativo, revisão Tereza, aprovação humana e agendamento simulado |
| 21 | Social & Conteúdo | Bia | content-strategy | Social & Conteúdo | pilares, funil e calendário | 71 | ausente | local real | [71](etapa-71.md) e997d1, calendário, carrossel, vídeo, PDF e sequência local | Kit ativo, revisão Tereza, aprovação humana e agendamento simulado |
| 22 | Social & Conteúdo | Bia | video | Social & Conteúdo | roteiro e briefing para a 64 | 64, 71 | ausente | local real | [71](etapa-71.md) e997d1, calendário, carrossel, vídeo, PDF e sequência local | Kit ativo, revisão Tereza, aprovação humana e agendamento simulado |
| 23 | Social & Conteúdo | Bia | lead-magnets | Social & Conteúdo | checklists, guias e e-books em PDF | 66, 71 | ausente | local real | [71](etapa-71.md) e997d1, calendário, carrossel, vídeo, PDF e sequência local | Kit ativo, revisão Tereza, aprovação humana e agendamento simulado |
| 24 | Social & Conteúdo | Bia | emails | Social & Conteúdo | sequências com consentimento e descadastro, sem envio | 71 | parcial | local real | [71](etapa-71.md) e997d1, calendário, carrossel, vídeo, PDF e sequência local | Kit ativo, revisão Tereza, aprovação humana e agendamento simulado |
| 25 | Finanças | Otávio | financial-statements | Finanças | DRE, balanço e fluxo em XLSX | 66, 74 | ausente | local real | [74](etapa-74.md) duas execuções e 12 fórmulas | Kit de Otávio ativo, sem envio |
| 26 | Finanças | Otávio | variance-analysis | Finanças | orçado × realizado | 74 | ausente | local real | [74](etapa-74.md) duas execuções e 12 fórmulas | Kit de Otávio ativo, sem envio |
| 27 | Finanças | Otávio | reconciliation | Finanças | conciliação com OFX ou CSV fictício | 74 | ausente | local real | [74](etapa-74.md) duas execuções e 12 fórmulas | Kit de Otávio ativo, sem envio |
| 28 | Finanças | Otávio | cash-flow-snapshot | Finanças | caixa 30/60/90 dias | 74 | ausente | local real | [74](etapa-74.md) duas execuções e 12 fórmulas | Kit de Otávio ativo, sem envio |
| 29 | Finanças | Otávio | invoice-chase | Finanças | régua de cobrança sem envio | 74 | ausente | local real | [74](etapa-74.md) duas execuções e 12 fórmulas | Kit de Otávio ativo, sem envio |
| 30 | Finanças | Otávio | pricing | Finanças | cenários de preço e margem | 74 | ausente | local real | [74](etapa-74.md) duas execuções e 12 fórmulas | Kit de Otávio ativo, sem envio |
| 31 | Operações | Nina | process-doc | Operações | POPs | 75 | parcial | local real | [75](etapa-75.md) exercício de incidente | Nina e Ivo ativos, sem correção automática |
| 32 | Operações | Nina | incident-response | Operações | triagem até pós-mortem | 75 | parcial | local real | [75](etapa-75.md) exercício de incidente | Nina e Ivo ativos, sem correção automática |
| 33 | Operações | Nina | runbook | Operações | passo a passo com verificação e retorno | 75 | parcial | local real | [75](etapa-75.md) exercício de incidente | Nina e Ivo ativos, sem correção automática |
| 34 | Operações | Nina | status-report | Operações | indicadores, riscos e decisões | 75 | parcial | local real | [75](etapa-75.md) exercício de incidente | Nina e Ivo ativos, sem correção automática |
| 35 | Operações | Nina | internal-comms | Operações | comunicados e perguntas frequentes | 62, 75 | ausente | local real | [75](etapa-75.md) exercício de incidente | Nina e Ivo ativos, sem correção automática |
| 36 | Operações | Nina | xlsx | Operações | planilhas com fórmulas | 66, 75 | ausente | local real | [75](etapa-75.md) exercício de incidente | Nina e Ivo ativos, sem correção automática |
| 37 | Jurídico | Dora | review-contract | Jurídico | análise por cláusula em DOCX rastreado | 66, 76 | ausente | local real | [76](etapa-76.md) 10267664bc10 | Dora ativa, conferência de Carla e aprovação de Ana |
| 38 | Jurídico | Dora | triage-nda | Jurídico | verde, amarelo, vermelho | 76 | ausente | local real | [76](etapa-76.md) 10267664bc10 | Dora ativa, conferência de Carla e aprovação de Ana |
| 39 | Jurídico | Dora | legal-risk-assessment | Jurídico | matriz probabilidade × impacto | 76 | ausente | local real | [76](etapa-76.md) 10267664bc10 | Dora ativa, conferência de Carla e aprovação de Ana |
| 40 | Jurídico | Dora | compliance-check | Jurídico | LGPD, publicidade, acessibilidade | 76 | ausente | local real | [76](etapa-76.md) 10267664bc10 | Dora ativa, conferência de Carla e aprovação de Ana |
| 41 | Jurídico | Dora | docx | Jurídico | Word com controle de alterações | 66, 76 | ausente | local real | [76](etapa-76.md) 10267664bc10 | Dora ativa, conferência de Carla e aprovação de Ana |
| 42 | Jurídico | Dora | pdf | Jurídico | ler, mesclar e preencher | 66, 76 | ausente | local real | [76](etapa-76.md) 10267664bc10 | Dora ativa, conferência de Carla e aprovação de Ana |

## Áreas extras

| Área | Persona | Escopo | Etapa | Situação 56 | Nível | Evidência | Condição |
|---|---|---|---|---|---|---|---|
| Conteúdo | Bia | coberto por Social & Conteúdo e kits multimodais | 62–65, 71 | ausente | local real | [71](etapa-71.md) | Kit de Social ativo e aprovação humana |
| Vendas | Caio | CRM fictício, prospecção, qualificação, proposta, objeções, follow-up, previsão, funil | 72 | ausente | local real | [72](etapa-72.md) proposta e previsão conferidas | CRMs de terceiros só por 59 e 60, desativados |
| Dados | Vera | dados sintéticos, perfil, consulta por alias, estatística, anomalias, visualização | 73 | parcial | local real | [73](etapa-73.md) | Alias somente leitura |
| Direção (CEO) | Helena | OKRs, cenários, riscos, painel somente leitura, relatório | 77 | ausente | — | Visão geral e Fábrica ao vivo mostram indicadores, sem OKR nem cenários | Decisão humana |
| Financeiro | Otávio | coberto por Finanças | 74 | ausente | local real | [74](etapa-74.md) | Kit ativo |

## Atualização da etapa 57

Base comum entregue em contrato local (apps/api/kits57.py). Cada habilidade da tabela passa a ser cadastrável como skill ou ferramenta, agrupada em kit da área e concedida à persona da coluna "Persona". As 10 personas (Téo, Lia, Rui, Bia, Caio, Vera, Otávio, Nina, Dora e Helena) existem em rascunho após a migração `c4-57`. A condição de ativação comum a todas as linhas é: kit aprovado e ativado por pessoa diferente do autor e atribuído à persona; sem isso, a recusa acontece no servidor. Só a linha 4 (skill-creator) mudou de nível; as demais continuam com o nível "—" até a etapa da sua área.

## Atualização da etapa 58

Orquestrador geral e orquestradores por área (apps/api/orch58.py) transformam pedidos em planos com persona, kit, critérios e testes previstos. Nada executa sem aprovação humana, e cada entrega é revisada por outra persona e pelo verificador declarado no kit. Isso cobre a parte "planejar e revisar" da linha 1 (superpowers) em contrato local; TDD e depuração ficam para a 68. Nenhuma outra linha mudou de nível. A condição de ativação comum passa a incluir: kit com verificador declarado e persona atribuída a agente ativo.

## Atualização da etapa 67

Base técnica em nível local real (apps/api/tech67.py e serviço tools67): HTML5, CSS, SVG, Markdown, JSON, YAML, SQL, Dockerfile, Compose, Git, shell, bash, PowerShell, SSH e prompts, com linters abertos e execução sem rede. Cada tipo é registrável como ferramenta tec-&lt;tipo&gt; no catálogo da 57 e só chega a uma persona por kit aprovado. Habilidades apoiadas: superpowers e webapp-testing (68), mcp-builder (Compose e Dockerfile), dados (SQL por alias, 73). Condição: perfil simulation; produção apenas em destino descartável. [Evidência](etapa-67.md).

## Atualização da etapa 69

Linhas 7–12 (Design) em nível local real: persona Lia com o kit "Design · Lia" (6 skills avaliadas, 8 ferramentas) no agente Lia agente e revisora Mila (kit "Revisão de design") no agente Mila agente. Canva continua como adaptador desativado (ferramenta canva-connect em rascunho, fora do kit). [Evidência](etapa-69.md).

## Atualização da etapa 70

Linhas 13–18 (Marketing) em nível local real: persona Rui (estrategista de marketing; não é a pessoa Rui da Engenharia) com o kit "Marketing · Rui" (6 skills avaliadas, 8 ferramentas) no agente Rui agente e revisora Nara (kit "Revisão de marketing") no agente Nara agente. Google Ads e Meta continuam como contrato local desativado (google-ads-api e meta-marketing-api em rascunho, fora do kit). [Evidência](etapa-70.md).

## Resumo da etapa 56

| Situação | Quantidade (42 obrigatórias) |
|---|---|
| Pronta | 0 |
| Parcial | 10 |
| Ausente | 31 |
| Dependente de fornecedor | 1 |
| Não suportada | 0 |
