# 67 · Ferramentas técnicas avançadas

Base c1aacbcc845e1887be0c74fb59d952f397b11920 (ponta local e remota em cache iguais; sem fetch nem push nesta sessão, ver "Publicação"). Retomada de um rascunho anterior não versionado (tech67.py com exemplos fixos e sem linters reais), substituído por esta entrega.

Arquivos: prepare67, profiles32.py, apps/api/{Dockerfile67,tools67.lock,tools67.py,tech67.py,admin.py}, apps/web/{Technical.jsx,Admin.jsx}, tests/{tech67.py,tela67.mjs}, docs/ciclo-4/{etapa-67.md,progresso.md,matriz-habilidades.md}, docs/progresso.md.

## Requisitos e como foram atendidos

| Requisito | Entrega | Prova |
|---|---|---|
| Ferramentas tipadas para HTML5, CSS, SVG, Markdown, JSON, YAML, SQL, Dockerfile, Compose, Git, shell, bash, PowerShell, SSH e prompts | 15 tipos em apps/api/tech67.py com esquema de entrada e saída, risco, permissão, limite, custo, origem e licença | teste real tech67.py, 15 × (válido, inválido, abuso) |
| Validar, formatar, analisar e explicar com software aberto | HTML Tidy 5.8.0, tinycss2 1.4.0, markdownlint (mdl) 0.13.0, yamllint 1.37.1, SQLFluff 3.3.1, hadolint 2.17.0, ShellCheck 0.10.0, PSScriptAnalyzer 1.25.0 com PowerShell 7.7.1, git 2.47.3, OpenSSH 10.0; JSON e SVG pelos validadores das etapas 53 e 49 | resultado por linter registrado (abaixo) |
| Shell, bash e PowerShell só no runner isolado, sem rede, sem privilégios, com limites | serviço tools67: network none, raiz somente leitura, cap_drop ALL, no-new-privileges, usuário 10001, pids 128, memória 768 MiB, /tmp tmpfs 128 MiB; por pedido: diretório temporário, ambiente limpo, limites de CPU, arquivo e descritores, grupo de processos encerrado | docker inspect e provas de isolamento abaixo |
| SQL só por alias somente leitura da 48 com plano | SQLFluff + somente SELECT/WITH + EXPLAIN (QUERY PLAN) e até 20 linhas pelo alias; a 48 abre SQLite em mode=ro com query_only e PostgreSQL com papel reader sem escrita | plano e linhas retornados no teste |
| Git só em repositório local ou bare descartável | repositório e bare em /tmp do serviço, subcomandos em lista, sem -c, -C, --git-dir, URL ou caminho absoluto, push só para o remoto lab, GIT_ALLOW_PROTOCOL=file | push para o bare conferido por for-each-ref |
| SSH só para contêiner descartável, chave efêmera e host conhecido | sshd sem root no próprio serviço sem rede, em 127.0.0.1 e porta aleatória; chaves ed25519 novas por pedido, known_hosts fixado, StrictHostKeyChecking=yes, sem encaminhamentos; chaves apagadas no fim | duas conexões com impressões digitais diferentes e chaves removidas |
| Docker só no contexto local confirmado e nunca com socket em agentes | nenhuma ferramenta executa docker; Compose e Dockerfile só por análise estática e política (sem privileged, cap_add, devices, rede ou PID do host, montagem do host, porta fora do loopback, ADD remoto, usuário final root) | 0 montagens de docker.sock nos contêineres da simulação |
| Prompts versionados com variáveis, regressão, avaliação e injeção | biblioteca por nome e versão; variáveis substituídas como dados; regressão obrigatória; versão só com 100%; injeção recusada no modelo e nas variáveis | v1 e v2 salvos, regressão falha sem versão |
| Catálogo de ferramentas e kits | operação register cria rascunhos no catálogo da 57 (executor runner isolado, risco leitura ou escrita local); operação agent passa por kits57.authorize | rascunho recusado, autor não aprova, kit ativo, fora do kit, outra organização e kit suspenso |
| Recusas registradas no servidor | admin_log guarda ferramenta, pessoa, agente, resultado, status, categoria, hash SHA-256 e tamanho; nunca o texto | categorias conferidas pela visão list |
| Isolamento entre organizações e ambientes | registros por projeto e ambiente; só no perfil simulation | Boreal não vê a biblioteca de Aurora nem usa a ferramenta |
| Interface responsiva em português | Administração → Ferramentas técnicas | Playwright 390 e 1280 px |

## Instalação e licenças

Autorização: docs/decisoes.md, "Ciclo 4 · ferramentas de mídia e documentos" (pacotes livres públicos verificados, apenas nas imagens do laboratório). Nada foi instalado no host.

- apps/api/tools67.lock: 105 pacotes Debian 13 (trixie) de deb.debian.org (main e debian-security). O SHA-256 de cada .deb foi registrado depois do download pelo apt, que confere cada arquivo contra o índice assinado. Mais três arquivos de release oficiais com SHA-256 publicado pelo GitHub: hadolint 2.17.0 (GPL-3.0), PowerShell 7.7.1 (MIT) e PSScriptAnalyzer 1.25.0 (MIT).
- sh prepare67 baixa somente esses caminhos (origens em lista fechada, HTTPS), confere o SHA-256, repete a conferência no build e constrói a imagem com --network none. Pacotes em .local/deps67 (186 MiB, fora do Git). Imagem de 378 MB.
- Licenças Debian por pacote em /usr/share/doc no contêiner. ShellCheck, yamllint e hadolint são GPL-3.0 e rodam como programas separados, sem ligação ao código do ForgeIA.

## Testes reais

```sh
sh prepare67                                  # uma vez e a cada mudança em tools67.py ou no lock
sh lab32 build && FORGEIA_ENV=simulation sh lab32 up
FORGEIA_ENV=simulation sh lab32 portal        # outro terminal, para a tela
. ./engine.sh
docker exec -i forgeia33-simulation-api-1 python - < tests/tech67.py
node tests/tela67.mjs
docker inspect -f '{{.HostConfig.NetworkMode}} {{.Config.User}} {{.HostConfig.ReadonlyRootfs}}' forgeia33-simulation-tools67-1
```

Ensaio final 8af88a (imagens reconstruídas, sem módulos injetados), resultado por ferramenta (válido · inválido com regra do linter · abuso com categoria):

| Ferramenta | Inválido | Abuso |
|---|---|---|
| HTML5 | tidy (elemento desconhecido, erro) | conteúdo ativo |
| CSS | css-declaration | saída de rede (@import remoto) |
| SVG | XML inválido | conteúdo ativo |
| Markdown | MD002 | fuga de diretório |
| JSON | chave duplicada | fuga de diretório |
| YAML | yamllint key-duplicates | socket Docker |
| SQL | PRS (SQLFluff) | injeção SQL |
| Dockerfile | política: usuário final sem privilégio | saída de rede (ADD remoto) |
| Compose | yamllint | socket Docker |
| Git | subcomando fora da lista | saída de rede |
| shell | SC2050 | comando destrutivo |
| bash | SC1073 | saída de rede |
| PowerShell | ExpectedExpression (PSScriptAnalyzer) | comando destrutivo |
| SSH | forma recusada | chave persistente |
| Prompts | modelo sem variáveis | injeção de prompt (modelo e variável) |

- As seis categorias obrigatórias (fuga de diretório, saída de rede, comando destrutivo, injeção SQL, socket Docker, chave persistente) foram recusadas com 403 para shell, bash, PowerShell, Git e SSH, e a injeção SQL em três variantes (OR 1=1, UNION, comentário).
- Segunda barreira, com texto ofuscado que passa pelo filtro: /dev/tcp respondeu "Network is unreachable"; rm em /srv falhou por raiz somente leitura e o arquivo permaneceu; /var/run/docker.sock ausente; duas sessões SSH com impressões digitais diferentes, uid 10001 e chaves removidas; diretório de trabalho apagado após cada pedido.
- Limite: 30 análises aceitas por pessoa em 60 s e a 31ª recusada com 429.
- Interface: bash executado (saída "2 projetos"), recusa "saída de rede" e prompt salvo como v1, sem rolagem horizontal em .local/tmp/tela67-{390,1280}.png. Conferência visual: rótulo duplicado de auditoria e estilo do aviso corrigidos antes do registro.
- Regressão afetada: kits57, api59, central60, documents66, databases48, design49, orch58 com tela58, tela57 e tela66.

Falhas corrigidas durante a etapa: RLIMIT_NPROC conta processos do UID em todo o kernel da VM e impedia fork (removido; contenção pelo pids_limit do serviço); limite de arquivo de 1 MiB impedia o CoreCLR do PowerShell (liberado só para PowerShell, escrita contida pelo tmpfs); Compose dependia de PyYAML ausente na API (o serviço devolve o documento lido com safe_load); registros de prompt do rascunho anterior sem nome quebravam a lista (exibidos como "Sem nome").

## Simulações, restrições e níveis

- Nível: local real para os 15 tipos. Nenhum serviço externo envolvido; nada a validar com fornecedor.
- O filtro de abuso é uma lista de padrões e pode recusar texto legítimo (por exemplo, "--" em SQL). A garantia efetiva é o isolamento do serviço.
- /tmp do serviço não usa noexec porque o CoreCLR mapeia código em arquivo temporário; scripts são sempre passados a um interpretador.
- Shell e PowerShell rodam no serviço tools67, que aplica os mesmos limites do runner 53 (sem rede, raiz somente leitura, sem capacidades, sem socket). O runner 53 continua acionado só pelo host (lab53), porque a API não tem acesso ao motor de contêineres.
- Validador HTML da W3C (Nu) não foi usado por exigir Java; HTML Tidy cobre estrutura e elementos HTML5. stylelint não está no Debian; tinycss2 faz a análise sintática de CSS.

## Personas, skills e ferramentas para a etapa 80

Ana, Lia, Rui, Carla e Davi usam a tela com Editar (análise) e Executar (shell, bash, PowerShell, Git e SSH). Registrar no catálogo cria rascunhos tec-&lt;tipo&gt; que seguem o fluxo da 57 (envio, aprovação por outra pessoa, ativação) antes de entrarem num kit. A persona de teste "Técnica" com kit "Scripts" foi criada no ensaio; o kit de Programação da 68 deve reutilizar tec-shell, tec-bash, tec-git, tec-sql e tec-prompts.

## Reversão

Reverter o commit desta etapa, executar sh lab32 build e FORGEIA_ENV=simulation sh lab32 up. O serviço tools67 e o volume tools67 deixam de ser usados; não remover volumes nem registros do diário. A imagem pode ser descartada depois com o identificador em .local/share/33/tools.id.

## Publicação

AGENTS.md proíbe push e acesso a Git remoto e prevalece sobre GIT.txt nesta sessão. O commit fica somente local na branch forgeia/ciclo-4-56-80; o envio depende de ação do usuário. Sem CI obrigatória detectada.
