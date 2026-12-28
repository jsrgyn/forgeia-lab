# 68 · Kit de Programação

Base f00549e023af2ea724f50de73723ef23be7bc2f6 (etapa 67, commit local). Sem fetch nem push (AGENTS.md).

Arquivos: apps/api/{skills68.py,devkit68.py,kit68/*,webtest68.mjs,tools67.py,tools67.lock,Dockerfile67,kits57.py,qa50.py,admin.py,migrations/versions/memory68.py}, prepare67, profiles32.py, apps/web/{DevKit.jsx,Admin.jsx}, tests/{devkit68.py,tela68.mjs,migracao68.sh}, índices e matriz.

## O que foi entregue

Base reutilizável pelas etapas 69–77 em apps/api/skills68.py: skill executável (handler local determinístico com parâmetros e testes), avaliação gravada por versão na área "Avaliação de skills", portão no envio da 57 (skill com handler só vai para revisão com avaliação aprovada da mesma versão), preparo de persona, skills, ferramentas e kit como rascunhos do autor, e agente fictício exclusivo por área criado pela etapa de Pessoas e agentes.

Persona Téo (engenheiro de software, responsável humano Rui) com o kit "Programação · Téo" (7 skills, 12 ferramentas) e persona revisora Ada com o kit "Revisão de código", atribuídas aos agentes exclusivos "Téo agente" e "Ada agente".

| Habilidade | Implementação | Nível | Fonte e licença |
|---|---|---|---|
| superpowers (planejar e testar) | skill plano_tdd; demanda com plano aprovado por Engenharia, teste vermelho, depuração com hipótese, verde, revisão por outra persona e QA da 50 | local real | obra/superpowers, MIT; comportamento reimplementado |
| context7 (documentação por versão) | índice local por pacote e versão (apps/api/kit68/docs.json, texto próprio) e versão lida do lock; versão sem índice é recusada, nunca trocada | local real; adaptador MCP oficial em contrato local, desativado | upstash/context7, MIT; ferramentas oficiais resolve-library-id e query-docs; integração externa não verificada |
| mcp-builder | skill mcp_manifesto valida o manifesto antes do Builder da 60 | local real | anthropics/skills (licença por skill); Builder da 60 |
| skill-creator | criar, avaliar (pontuação, tempo, testes), medir e versionar; envio bloqueado se reprovada | local real | anthropics/skills; comportamento reimplementado |
| webapp-testing | Playwright 1.56.1 controlando Chromium 156 do Debian no serviço tools67 sem rede, passos JSON restritos (preencher por rótulo, clicar por papel, esperar texto, captura) | local real | Playwright Apache-2.0; Chromium BSD-3-Clause |
| memoria-entre-conversas | resumo proposto, aprovado por outra pessoa, busca em nova sessão, validade, esquecimento com exclusão real e isolamento por projeto | local real | thedotmack/claude-mem, Apache-2.0 (GitHub); comportamento reimplementado |

Executor simulado: o código da demanda vem de apps/api/kit68 (teste, esboço, primeira versão com defeito e correção), sem modelo de IA. Commit, testes, navegador, revisão, QA e memória são execuções reais.

## Testes reais

```sh
sh prepare67                                   # imagem tools67 com Chromium, Node e playwright-core verificados
sh lab32 build && FORGEIA_ENV=simulation sh lab32 up   # aplica a migração 0012
FORGEIA_ENV=simulation sh lab32 portal         # outro terminal
. ./engine.sh
docker exec -i forgeia33-simulation-api-1 python - < tests/devkit68.py
node tests/tela68.mjs
sh tests/migracao68.sh
```

Ensaio 6d9c2d:

- Skill Creator: mensagem-de-commit com limite 40 avaliada em 0% (assunto cortado), envio recusado com "Skill reprovada na avaliação"; nova versão com limite 72 aprovada em 100% e enviada.
- Kit: 7 skills avaliadas em 100%, persona, ferramentas e kits enviados pelo autor (Lia), aprovados por outra pessoa (Ana) e ativados por uma terceira (Davi); autoaprovação recusada. Agentes exclusivos com personas Téo e Ada efetivas.
- Documentação: lock aurora-sdk==1.4.0 devolve cliente.buscar(codigo) e nenhuma entrada da 2.0; lock 2.0.0 devolve clientes.obter(id); 3.1.0 sem índice recusada (404); pacote sem versão fixada recusado. Contrato Context7 gera as chamadas tools/call e não envia.
- Demanda: plano aprovado por Rui (Lia recusada); teste vermelho com os 4 casos declarados falhando; primeira versão em depuração com test_recusa_espacos e test_recusa_minuscula e hipótese registrada; correção verde com SHA real de commit; revisão recusada para Lia e Carla e aprovada por Rui com a persona Ada; QA recusado para Rui; Carla criou casos, importou JUnit pelo pipeline devkit68 e assinou: "Liberável para a janela semanal".
- Navegador: Chromium 156.0.8078.159, 4 passos, PNG 390 × 640 com "Código válido" (.local/tmp/webtest68.png); valor minúsculo falha a expectativa errada e passa a correta; requisições externas bloqueadas.
- Memória: resumo com e-mail recusado; invisível antes da aprovação; aprovação pela própria autora recusada; recuperada por outra pessoa em nova sessão; Boreal não encontra; esquecida com 1 linha apagada em memory68; memória com validade de 1 minuto sumiu após 61 s.
- Kit suspenso: TDD e navegador do agente recusados com "Kit suspenso"; retomado.
- Migração 0012 em cópia descartável: 0012 → 0011 → 0012, simulação intacta.
- Tela: Téo e Ada ativos, documentação 1.4.0 e captura exibida, sem rolagem horizontal em .local/tmp/tela68-{390,1280}.png.

Falhas encontradas e corrigidas: o pids_limit 128 do tools67 conta threads e travava o Chromium (elevado para 512, memória 1 GiB); a saída de 8 000 caracteres cortava a captura em base64 (limite próprio para o navegador); python -I remove o diretório do repositório do sys.path e a falha de importação foi aceita como teste vermelho; agora o teste vermelho e o verde exigem exatamente os casos declarados no arquivo de teste, e o unittest roda com -E -s.

Regressão afetada (kits57, tech67, api59, central60, orch58, qa50, tela50, tela57, tela58, tela67): duas regressões introduzidas e corrigidas. (1) Casos obrigatórios das demandas DEV- entravam no portão global por SHA e bloqueavam o QA da 50; agora só contam no portão da própria demanda. (2) tests/kits57.py exigia as 10 personas do catálogo em rascunho; a 68 ativa Téo pelo fluxo normal, então o teste passou a exigir as 10 personas criadas pela migração e nenhuma revogada. Depois: todas passaram.

## Mudanças em módulos anteriores

- kits57: skill aceita handler e params; envio de skill com handler exige avaliação aprovada da mesma versão. Skills sem handler mantêm a regra anterior.
- qa50: pipeline devkit68; caso pode referir demanda do kit; portão e assinatura aceitam requisito opcional (sem ele o comportamento é o anterior).
- tools67: ferramentas tdd e webtest; imagem passa a 898 MB (pacotes 398 MiB em .local/deps67, fora do Git; lock com 265 pacotes Debian e 4 arquivos de release).
- Migração 0012: tabela memory68 com RLS por organização, única tabela onde a exclusão é permitida; o diário guarda só hash e metadados.

## Restrições

- Context7 oficial exige rede e chave: adaptador só em contrato local, ferramenta context7-mcp em rascunho fora do kit.
- Excluir uma linha no PostgreSQL não reescreve imediatamente as páginas do disco (MVCC); a remoção física completa depende de VACUUM.
- O Chromium roda com --no-sandbox dentro do contêiner sem rede, sem capacidades e somente leitura; a sandbox interna do navegador fica desligada porque exige namespaces de usuário.

## Personas, skills e ferramentas para a etapa 80

Lia prepara os rascunhos (Kit de Programação → Preparar rascunhos), Ana cria os agentes e aprova, Davi ativa em Personas e kits; Ana atribui os kits às personas e as personas aos agentes. Rui aprova plano e revisão, Lia executa teste e implementação, Carla faz o QA. Skills: superpowers-plano-tdd, context7-docs-por-versao, mcp-builder, skill-creator, webapp-testing, memoria-entre-conversas, mensagem-de-commit. Ferramentas: dev-tdd, dev-webtest, dev-docs, dev-memoria e tec-* da 67; context7-mcp em rascunho.

## Reversão

Reverter o commit, reconstruir (sh prepare67, sh lab32 build) e subir o perfil. Para remover a tabela, executar alembic downgrade 0011 somente depois de exportar o que precisar ser mantido; sem remover volumes nem o diário.

## Publicação

Commit local na branch forgeia/ciclo-4-56-80, sem push (AGENTS.md). Sem CI obrigatória detectada.
