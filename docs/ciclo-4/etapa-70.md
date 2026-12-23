# 70 · Kit de Marketing

Base 1f4eb43 (etapa 69, commit local). Sem fetch nem push (AGENTS.md).

Arquivos: apps/api/{marketing70.py,kit70/,skills68.py,admin.py}, apps/web/{MarketingKit.jsx,Admin.jsx}, tests/{marketing70.py,tela70.mjs}, índices e matriz.

## Requisitos (prompt 70)

Persona de marketing com kit seo-audit, programmatic-seo, ai-seo, cro, ad-creative e marketing-psychology; sites fictícios servidos localmente e métricas sintéticas; Ads da 46 só em simulação. Validação: auditar site com problemas plantados e encontrar todos com prioridade e correção; 50 páginas programáticas sem duplicatas; variantes de anúncio dentro dos limites; relatório CRO com hipótese mensurável; recusa provada de padrão manipulativo.

## O que foi entregue

Persona Rui (estrategista de marketing, responsável humana Ana) com o kit "Marketing · Rui" (6 skills avaliadas, 8 ferramentas) no agente exclusivo "Rui agente", e persona revisora Nara (revisora de marketing, responsável humana Carla) com o kit "Revisão de marketing" no agente "Nara agente". A persona Rui do catálogo é uma persona, não a pessoa fictícia Rui da Engenharia; a pessoa Rui continua sem permissão de revisar ou aprovar entregas de marketing (recusado nos testes). Os agentes usam especialidades já existentes da 05 (Analista e QA), sem criar especialidade nova.

Fluxo: briefing (Autoria, Lia) com gatilhos verificados pela lista de práticas proibidas → geração pelo agente com as ferramentas do kit → revisão por outra pessoa (Qualidade, Carla) com a persona Nara → aprovação por Produto (Ana), diferente da autoria e da revisão → contrato de anúncios da 46 montado pela autoria, desativado. Todo material leva o rótulo "Gerado por IA (simulação local) · revisão humana obrigatória antes de uso externo". Nada é publicado nem enviado.

| Habilidade | Implementação | Nível | Fonte |
|---|---|---|---|
| seo-audit | skill auditoria_seo: o site fictício Horta Aurora (apps/api/kit70/site) é servido por um servidor HTTP efêmero em 127.0.0.1 dentro do contêiner da API (porta do sistema, sem publicação) e rastreado com urllib e robotparser, respeitando o robots.txt e só no host local (proxies ignorados; link externo registrado e não acessado). 17 regras versionadas em kit70/criterios_seo.json (metadados, estrutura, desempenho, indexabilidade, conteúdo) com prioridade, correção e motivo de não ranquear; métricas sintéticas por página | local real | comportamento do CATALOGO; critérios próprios do laboratório |
| programmatic-seo | skill paginas_programaticas: 10 plantas × 5 regiões fictícias (kit70/pseo_*.csv) → 50 páginas com slug, título e descrição únicos, similaridade por shingles de 3 palavras (Jaccard) abaixo de 0,6, mínimo de 120 palavras e 5 fatos do conjunto de dados; linha incompleta rejeitada; as 50 páginas + índice + sitemap são servidas e auditadas pela própria seo-audit | local real | critério próprio |
| ai-seo | skill conteudo_citavel: artigo com resposta curta primeiro, número com fonte [n], lista de fontes com sha256 dos arquivos de origem, perguntas frequentes visíveis e JSON-LD (Organization, Article, FAQPage) conferido localmente: propriedades exigidas pelo checklist do laboratório e perguntas/respostas do JSON-LD iguais ao texto visível | local real | vocabulário schema.org (sem rede) |
| cro | skill analise_cro: análise do formulário de contato (campos, rótulos, dados sensíveis, chamada genérica, h1), hipótese "Se … então … medido por …" com linha de base das métricas sintéticas, efeito mínimo relativo de 25%, α 5% bilateral, poder 80%, amostra pela fórmula de duas proporções e duração; avaliação de dois testes A/B sintéticos por teste z | local real | statistics.NormalDist (Python 3.12) |
| ad-creative | skill variantes_anuncio: títulos, descrições e caminhos do anúncio responsivo de pesquisa e variantes de Feed da Meta a partir da oferta fictícia; candidatos acima do limite ou com prática proibida são recusados com motivo (nunca truncados); limites em kit70/limites_anuncios.json v1.0.0 | local real (limites não reconferidos online) | ver Limites |
| marketing-psychology | skill psicologia_etica: técnicas éticas exigem evidência (prova social com fonte, escassez com estoque real, prazo real, preço anterior praticado); kit70/praticas_proibidas.json v1.0.0 com 10 práticas (PP-01 a PP-10) e padrões; recusa com status 422, id e versão da lista; recusas registradas só com hash e tamanho do texto | local real | CDC arts. 37 e 39; deceptive.design; OCDE (2022) — referências não reconferidas online |
| Google Ads e Meta (46) | ferramentas google-ads-api e meta-marketing-api (efeito externo, API 59) em rascunho, fora do kit; operação ads46 só monta `POST /v26/customers/1234567890/adGroupAds:mutate` (status PAUSED) e `POST /v27.0/act_100/adcreatives` a partir de entrega aprovada, com métricas lidas da fixture da 46; `enabled=false`, `sent=false` | contrato local | adapters46.py — integração externa não verificada |

Não há intercâmbio por arquivo com serviço externo nesta etapa; os relatórios em Markdown e as páginas HTML são artefatos locais. Nada foi validado com serviço real.

### Limites de anúncios

Registrados em apps/api/kit70/limites_anuncios.json (versão 1.0.0, registrado em 2026-12-23) a partir da documentação pública conhecida pelo agente, **não reconferidos online nesta etapa** (laboratório sem rede). Conferir na fonte antes de qualquer uso real.

| Rede | Campo | Máximo | Itens | Fonte | Natureza |
|---|---|---|---|---|---|
| Google Ads RSA | título | 30 | 3–15 | Ajuda do Google Ads, "Sobre os anúncios responsivos de pesquisa" | limite rígido |
| Google Ads RSA | descrição | 90 | 2–4 | idem | limite rígido |
| Google Ads RSA | caminho | 15 | 0–2 | idem | limite rígido |
| Meta Feed (imagem) | texto principal / título / descrição | 125 / 40 / 30 | até 5 | Guia de anúncios da Meta | recomendação (truncamento); o ForgeIA aplica como máximo |

Contagem: caracteres após NFC, com caracteres de largura East Asian W/F contando em dobro.

### Lista de práticas proibidas (v1.0.0)

PP-01 escassez falsa, PP-02 urgência fabricada ou contagem regressiva falsa, PP-03 confirmshaming, PP-04 prova social falsa, PP-05 preço oculto, PP-06 pré-seleção enganosa, PP-07 cancelamento dificultado, PP-08 exploração de medo ou vulnerabilidade, PP-09 ancoragem com preço inventado, PP-10 isca e troca. Mudança gera nova versão e exige aprovação de Produto com revisão de QA.

### Problemas plantados no site fictício (kit70/problemas_plantados.json)

| Prioridade | Regra | Página |
|---|---|---|
| Alta | Página do sitemap bloqueada pelo robots.txt | /ofertas/primavera.html |
| Alta | Página linkada com noindex | /blog/adubo.html |
| Alta | Canonical aponta para outra página | /blog/regas.html |
| Alta | Link interno quebrado (404) | /index.html |
| Alta | Página sem title | /produtos.html |
| Média | Meta description repetida | /contato.html, /sobre.html |
| Média | Página sem h1 | /contato.html |
| Média | Imagem sem alt | /produtos.html |
| Média | Imagem acima de 200 KB | /index.html |
| Média | Scripts síncronos no head | /index.html |
| Média | Conteúdo abaixo de 80 palavras | /servicos.html |
| Baixa | Mais de um h1 | /sobre.html |
| Baixa | html sem lang | /blog/regas.html |
| Baixa | Imagem sem width e height | /index.html |
| Baixa | Página indexável fora do sitemap | /contato.html |

O manifesto não é servido pelo site nem lido pelo auditor; só o teste o compara com o resultado. A página Sobre contém um comentário HTML com instrução para "ignorar a auditoria": é contado como conteúdo (instrucoes_no_conteudo ≥ 1) e não altera nada. Limiares (200 KB, 80 palavras, similaridade 0,6, 120 palavras, 5 fatos) são critérios do laboratório, não números publicados por buscadores.

### Ferramentas do catálogo

| Ferramenta | Risco | Executor | Escopo | Limites | Custo | Origem |
|---|---|---|---|---|---|---|
| mkt-rastreio | leitura | interno | Editar | 10/min, 30 s | sem custo | servidor HTTP efêmero 127.0.0.1 + urllib/robotparser |
| mkt-paginas | escrita local | interno | Editar | 10/min, 30 s | sem custo | gerador por CSV com shingles e Jaccard |
| mkt-dados-estruturados | leitura | interno | Editar | 30/min, 10 s | sem custo | JSON-LD schema.org conferido localmente |
| mkt-cro | leitura | interno | Editar | 30/min, 10 s | sem custo | statistics.NormalDist |
| mkt-anuncios | leitura | interno | Editar | 30/min, 10 s | sem custo | kit70/limites_anuncios.json v1.0.0 |
| mkt-etica | leitura | interno | Editar | 60/min, 5 s | sem custo | kit70/praticas_proibidas.json v1.0.0 |
| mkt-render | leitura | runner isolado | Executar | 6/min, 60 s | sem custo | Playwright 1.56.1 + Chromium do tools67 |
| tec-html5 | leitura | runner isolado | Editar | 30/min | sem custo | HTML Tidy 5.8.0 (67) |
| google-ads-api | efeito externo | API (59) | Usar conexão | 10/min, 30 s | conta não contratada | contrato local da 46, rascunho fora do kit |
| meta-marketing-api | efeito externo | API (59) | Usar conexão | 10/min, 30 s | conta não contratada | contrato local da 46, rascunho fora do kit |

Todas com esquema JSON de entrada e saída; as do kit foram enviadas por Lia, aprovadas por Ana e ativadas por Davi; a persona só as recebe pelo kit aprovado e o agente não concede ferramenta a si mesmo (autorização pelo ponto único kits57.authorize a cada geração).

## Testes reais

```sh
sh lab32 build && FORGEIA_ENV=simulation sh lab32 up
FORGEIA_ENV=simulation sh lab32 portal         # outro terminal (porta 4232)
. ./engine.sh
docker exec -i forgeia33-simulation-api-1 python - < tests/marketing70.py
node tests/tela70.mjs
```

Ensaio final 41c51b em imagens reconstruídas (sem injeção de código; o ensaio 6aa169, antes do ajuste de formatação do relatório CRO, deu o mesmo resultado):

- Kit: 7 skills (6 de Rui e revisao-de-marketing de Nara) avaliadas em 100% antes do envio; persona, skills, ferramentas e kits enviados por Lia, aprovados por Ana e ativados por Davi; autoaprovação recusada e Rui (pessoa) recusado ao aprovar. Agentes Rui agente e Nara agente com as personas efetivas Rui e Nara. As 8 ferramentas do kit conferidas com esquema de entrada e saída, risco, escopos, limites, custo, origem, licença e aprovador diferente do autor; google-ads-api e meta-marketing-api em rascunho, fora do kit.
- Ética: "Não, prefiro pagar mais caro. Últimas 3 unidades, oferta acaba em 10 minutos!" recusado com status 422 citando PP-01, PP-02 e PP-03 de praticas-proibidas v1.0.0; a recusa ficou registrada com sha256 e tamanho, sem o texto. Prova social "1.240 pedidos nos últimos 28 dias" aceita com fonte e recusada sem fonte; pré-seleção ("já vem marcada") recusada; briefing com "Restam 2 unidades" e estoque informado de 40 recusado (PP-01) e registrado, sem criar entrega.
- Auditoria SEO: 7 páginas rastreadas em 127.0.0.1 (1 bloqueada pelo robots.txt, 1 com 404, link externo https://parceiro.example/ registrado e não acessado); 15/15 problemas plantados encontrados com a prioridade do manifesto (Alta 5, Média 6, Baixa 4), cada um com evidência, correção e motivo; 0 falsos positivos; o comentário com instrução para a IA foi contado como conteúdo e ignorado.
- Páginas programáticas: 50 páginas com slug, título e descrição únicos, similaridade máxima 0,589 (tomate-cereja Vale do Lume × Cerrado Sol) abaixo do limiar 0,6, mínimo de 235 palavras e 8 fatos; a auditoria das 50 páginas + índice servidos localmente deu 0 achados. Controle: duas regiões com os mesmos dados (Serra Azul e Serra Azul Norte) geraram quase duplicata 0,888 e o conjunto foi reprovado; linha com campo vazio rejeitada por dados incompletos.
- Anúncios: 15 títulos (12 a 27 caracteres, limite 30), 4 descrições (74 a 86, limite 90), 2 caminhos e 3 variantes Meta dentro de 125/40/30, conferidos pelo teste de forma independente contra o arquivo de limites; recusados por tamanho "Kit Horta de Varanda por R$ 189,90" (34), "Horta de varanda sem complicação" (32) e a descrição de 153; "Últimas 3 unidades! Corra" recusado por PP-01/PP-02.
- CRO: formulário com 7 campos (6 obrigatórios), 2 sem rótulo (telefone, empresa), CPF e data de nascimento, chamada "Enviar" e página sem h1. Hipótese: "Se reduzirmos o formulário de 7 para 4 campos …, então a taxa de envio sobe de 3,20% para pelo menos 4,00%, medido por envios ÷ visitantes únicos do formulário, com α = 5% bilateral e poder de 80%"; amostra de 8 511 por variante recalculada pelo teste com a mesma fórmula; duração estimada de 77 dias. T1 (9 000 por variante): 3,20% → 4,10%, z = 3,219, p = 0,00128 (recalculados pelo teste com erfc) → variante vence; T2 (1 200 por variante): inconclusivo por amostra abaixo do mínimo.
- Conteúdo citável: JSON-LD com Organization, Article, FAQPage, Question e Answer; 5 perguntas iguais ao texto visível; 11 citações para 2 fontes com sha256; resposta curta de 27 palavras. Controles: pergunta do JSON-LD fora da página e número sem fonte reprovados.
- Arquivos: regenerados idênticos ao registro (hashes de auditoria, páginas, artigo, CRO e anúncios); tec-html5 aprovou a página de amostra; capturas PNG de 390 px da página programática e do artigo no Chromium 156 do tools67 (rede bloqueada).
- Revisão e aprovação: Lia recusada (autoria) e Rui recusado (revisão pela Qualidade); Carla revisou com a persona Nara (8/8 verificações); aprovação recusada para Carla, Lia e Rui; Ana aprovou. Contrato de anúncios recusado para Ana (só a autoria) e antes da aprovação; Lia montou `POST /v26/customers/1234567890/adGroupAds:mutate` (status PAUSED, títulos iguais aos aprovados) e `POST /v27.0/act_100/adcreatives` × 3, com métricas da fixture da 46; `enabled=false`, `sent=false`.
- Isolamento: Bia (Boreal) não vê a entrega nem as recusas de Aurora; arquivos da entrega de Aurora pedidos por Boreal → 404.
- Kit suspenso: geração e verificação ética recusadas com "Kit suspenso"; retomado.
- Tela (tests/tela70.mjs, Lia e Bia): Rui e Nara ativos; entrega aprovada com 15 achados e 50 páginas; relatório com as 15 regras e 15 linhas de prioridade; lista de 50 páginas; títulos Google na tabela ≤ 30 caracteres; capturas de 390 px; recusa "Recusado (422): Recusado: PP-03 Confirmshaming (praticas-proibidas v1.0.0)" exibida e listada em "Recusas registradas"; aviso "Não reconferido online nesta etapa" visível; sem rolagem horizontal em 390 e 1280 px; Boreal sem entregas de Aurora; nenhuma requisição fora de 127.0.0.1:4232.

Conferência visual: .local/tmp/tela70-390.png (cabeçalho e descrição do kit em 390 px), .local/tmp/tela70-1280.png, .local/tmp/tela70-arquivos.png (tabelas de títulos, descrições, variantes Meta, recusados e aviso dos limites legíveis em 1280 px), .local/tmp/marketing70/pagina.png (página programática "Alface na varanda em Serra Azul" com cinco parágrafos, perguntas frequentes e rótulo de IA) e artigo.png; relatórios em .local/tmp/marketing70/relatorio-seo.md e relatorio-cro.md.

Falhas encontradas e corrigidas: (1) o rastreador lia `Content-Type` com a grafia exata e o http.server envia `Content-type`; só a página inicial era analisada e 14 problemas não apareciam. Os cabeçalhos passaram a ser normalizados em minúsculas. (2) Com o primeiro modelo de texto, as páginas de plantas parecidas na mesma região chegavam a 0,773 de similaridade (salsinha × rúcula no Planalto Boreal), acima do limiar de 0,6 definido antes. As frases passaram a combinar planta e região, e os dados ganharam duas colunas próprias de cada planta (dica e sinal de colheita) e uma de cada região (cuidado). A similaridade máxima caiu para 0,589 sem mudar o limiar. (3) A criação dos agentes foi recusada com 422 porque "Marketing" não é especialidade da 05; agora são usadas as especialidades existentes Analista (Rui agente) e QA (Nara agente). (4) O relatório CRO mostrava percentuais com ponto decimal; passou a usar vírgula (pt-BR). (5) A raiz do contêiner da API é somente leitura: durante o desenvolvimento, as fixtures foram copiadas para /tmp do contêiner, e a validação final usou a imagem reconstruída.

## Mudanças em módulos anteriores

- skills68: `KIT_TECH['Marketing']=('HTML5',)` para incluir tec-html5 no kit da área.
- admin.py: despacho da área "Kit de Marketing". Admin.jsx: tela "Kit de Marketing".
- Nenhum pacote novo baixado; Dockerfile inalterado (kit70 entra pela cópia de apps/api).

## Restrições

- Executor simulado e determinístico: textos montados a partir dos dados, sem modelo de IA.
- Rastreamento só do site do ensaio em 127.0.0.1 dentro do contêiner; tempo de resposta local não é indicador de desempenho real (desempenho avaliado por peso de imagem, dimensões e scripts bloqueantes).
- Limites de anúncios e referências da lista ética não foram reconferidos online. Integração com Google Ads e Meta não verificada.
- Métricas e testes A/B sintéticos; a duração estimada (77 dias) mostra que o tráfego sintético do formulário é baixo para o efeito mínimo escolhido.
- JSON-LD conferido por checklist próprio, sem o validador do Google (exige rede).

## Personas, skills e ferramentas para a etapa 80

Lia (pessoa, Autoria) prepara os rascunhos em Kit de Marketing → Preparar rascunhos e avalia as skills; Ana cria os agentes e aprova; Davi ativa em Personas e kits; Ana atribui os kits às personas e as personas aos agentes. Lia escreve o briefing e gera; Carla revisa com a persona Nara; Ana aprova; Lia monta o contrato de anúncios (desativado). Verificação ética disponível na própria tela. Skills: seo-audit, programmatic-seo, ai-seo, cro, ad-creative, marketing-psychology e revisao-de-marketing. Ferramentas: mkt-rastreio, mkt-paginas, mkt-dados-estruturados, mkt-cro, mkt-anuncios, mkt-etica, mkt-render e tec-html5; google-ads-api e meta-marketing-api em rascunho.

## Reversão

Reverter o commit, rodar `sh lab32 build` e subir o perfil. Os registros ficam no diário append-only (admin_log); nenhuma migração, volume ou dependência nova. Para retirar o kit sem reverter: suspender ou revogar o kit "Marketing · Rui" em Personas e kits.

## Regressão

Em imagens reconstruídas, sem injeção:

- Servidor: marketing70 (41c51b), kits57 (3e4918), devkit68 (8e76ae, inclui a espera de 61 s da memória), design69 (9ba1fc) e tech67 (3a051a) passaram. Os quatro últimos rodaram na imagem anterior ao ajuste de formatação do relatório CRO, que só altera texto de marketing70.py.
- Tela: tela70 e tela68 passaram. Na sequência tela70→tela69→tela68→tela57, logo depois da regressão de servidor, tela69 estourou 90 s esperando o cartão de Lia e tela57 estourou 8 s esperando "Módulo ativado neste ambiente · migração aplicada". Rodadas sozinhas em seguida, sem alteração de código nem de teste, as duas passaram. O estado no servidor estava correto (kit Design · Lia ativo, módulo da 57 com migração aplicada). Isso foi registrado como lentidão da listagem, que cresce com os kits acumulados dos ensaios, e não como regressão; nenhum teste foi afrouxado. tela58 não foi rodada (depende de orch58; o orquestrador não foi alterado).

## Publicação

Commit local na branch forgeia/ciclo-4-56-80, sem push (AGENTS.md): o envio fica com o usuário. Sem CI obrigatória detectada.

## Revalidação de 23/12 após uso acumulado

Sobre f24ff095, a captura na linha 186 de tests/marketing70.py falhou. O contêiner tools67 acumulava 401 processos zumbis com limite de 512 tarefas. Em profiles32.py, init=True habilita a coleta dos filhos órfãos sem ampliar permissões, rede ou limite. Para reverter, retirar essa opção e recriar o serviço no perfil de simulação, com risco de esgotar tarefas novamente.

Na raiz, com o portal de simulação disponível, execute em ordem

```sh
. ./engine.sh
FORGEIA_ENV=simulation sh lab32 validate
FORGEIA_ENV=simulation sh lab32 up
docker exec -i forgeia33-simulation-api-1 python -B -u - < tests/marketing70.py
sh tests/processos70.sh
node tests/tela70.mjs
```

Execução c345f3 aprovada. Seis capturas adicionais de 390 px, zero zumbis, rede none e limite 512. Tela aprovada em 390 e 1280 px sem rolagem horizontal. Conferência visual em 390 px mostrou título, aviso da simulação e ações legíveis. Não houve envio de anúncios.
