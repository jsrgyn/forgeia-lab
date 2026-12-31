# Etapa 01 | 15/12/2026

Diagnóstico e regras registrados. Ambiente de execução pendente. A raiz estava vazia, inclusive sem arquivos ocultos, AGENTS.md ou decisões anteriores. Foram criados AGENTS.md, docs/decisoes.md e este registro. Nenhuma instalação, VM, conta ou conexão externa. O plano usa apenas recursos locais do laboratório e dados fictícios.

## Evidências e reprodução no terminal zsh do VS Code

```zsh
pwd -P
ls -la
sw_vers
uname -m
sysctl hw.memsize hw.logicalcpu
df -h .
git --version
command -v docker
colima version | head -1
(
  unset DOCKER_HOST DOCKER_CONTEXT
  export DOCKER_CONFIG="$PWD/.docker-lab"
  export PATH="/opt/homebrew/opt/docker/bin:$PATH"
  docker --version
  docker context show
  docker context inspect --format '{{.Endpoints.docker.Host}}'
  test -S /var/run/docker.sock || echo "sem socket padrão"
  docker-compose version
  docker compose version
)
lsof -nP -iTCP -sTCP:LISTEN | awk 'NR>1 {sub(/^.*:/,"",$9);print $9}' | sort -nu
```

- macOS 27.2.1 arm64, 10 CPUs lógicas, 16 GiB de memória. MyDisc com 466 GiB totais e 351 GiB disponíveis. Git 2.55.0.
- Portas TCP 18080, 15432 e 16379 sem ouvintes visíveis no momento da consulta. 5000 e 7000 ocupadas. A consulta sem privilégios não garante disponibilidade futura.
- Colima 0.10.3. Docker CLI 29.7.2 presente em /opt/homebrew/opt/docker/bin, fora do PATH original. Não é necessário reinstalar a CLI.
- DOCKER_HOST, DOCKER_CONTEXT e DOCKER_CONFIG ausentes na sessão de diagnóstico. Com configuração isolada, default aponta para unix:///var/run/docker.sock, endereço local sem socket disponível. Não foi consultada a configuração pessoal nem contatado um daemon. Localidade do endereço confirmada, exclusividade e funcionamento do motor ainda sem validação.
- docker-compose version retornou 5.4.0. docker compose version falhou com subcomando desconhecido. O plugin instalado pelo Homebrew está fora da busca da CLI isolada. Não há versão 2 no Cellar de docker-compose.

## Preparação proposta antes da próxima etapa, sem execução

Usar a CLI e o Colima existentes. Para cumprir v2 literalmente, obter previamente um binário livre oficial Docker Compose v2 para darwin-aarch64, com integridade verificada, em .insumos/docker-compose dentro do laboratório. Não usar credenciais nem baixar via serviços corporativos. O comando install abaixo copia somente esse arquivo local. Se for aceita a interface moderna com versão 5, usar o binário existente /opt/homebrew/bin/docker-compose como origem em seu lugar. Não executar sobre configuração preexistente.

```zsh
# Executar futuramente na raiz vazia de configurações do laboratório
preparar_forgeia() {
  [[ "$PWD" == /Volumes/MyDisc/Projetos/forgeia-lab && ! -e .docker-lab && ! -e .colima-lab ]] || return 1
  unset DOCKER_HOST DOCKER_CONTEXT
  export PATH="/opt/homebrew/opt/docker/bin:$PATH"
  export DOCKER_CONFIG="$PWD/.docker-lab" COLIMA_HOME="$PWD/.colima-lab"
  mkdir -p "$DOCKER_CONFIG/cli-plugins" &&
  install -m 755 .insumos/docker-compose "$DOCKER_CONFIG/cli-plugins/docker-compose" &&
  docker compose version || return 1
  colima start --profile forgeia-lab --runtime docker --cpu 2 --memory 4 --disk 30 --activate=false || return 1
  docker context inspect colima-forgeia-lab --format '{{.Endpoints.docker.Host}}'
}
preparar_forgeia
```

O Colima precisa provisionar uma VM com Docker Engine local. A primeira inicialização pode exigir imagens livres ainda ausentes. Só iniciar com recursos permitidos disponíveis. Não instalar Docker Desktop. Conferir se o endpoint retornado é exatamente unix://$COLIMA_HOME/forgeia-lab/docker.sock e se o socket existe. Se divergir, parar. Só então testar `docker --context colima-forgeia-lab version` e conferir Client e Server. Usar sempre o contexto explícito e as variáveis isoladas nas sessões futuras.

## Conferência visual

No Explorador, abrir os três arquivos. Em docs/decisoes.md usar Shift+Command+V e conferir cinco setores e as setas de retorno no bloco Mermaid. Sem suporte Mermaid, conferir o código fonte. Não havia mmdc no PATH para validar a renderização. Conferir no terminal a saída de contexto, socket e versões acima. O teste de isolamento Aurora/Boreal fica para etapa futura.

Verificação estática feita com awk e grep após ajustar a contagem para excluir apenas o cabeçalho entre as linhas iniciadas por barra vertical e espaço. Foram encontrados cinco setores e 20 transições, incluindo as duas aprovações, revisão, QA e janela humana. Os blocos de comandos passaram em zsh -n. A revisão do plano não encontrou dependência de contas, serviços ou dados empresariais.

## Atualização das regras

AGENTS.md passou a exigir a leitura de AGENTS.md, docs/decisoes.md e docs/progresso.md antes de cada solicitação e de cada etapa.

# Etapa 02 | 15/12/2026

Monorepo Git local inicializado sem remoto. Criados apps/api (FastAPI, psycopg, Alembic e lock com hashes), apps/worker (heartbeat Python), apps/web (React, Vite, lock npm e proxy Node), compose.yaml, .dockerignore, .gitignore, prepare, start-vm, env.sh, engine.sh, lab e docs/recuperacao.md. Decisões atualizadas. Os diretórios .l e .local são ignorados pelo Git, inclusive os segredos gerados. Os índices oficiais postgres:17-alpine, python:3.12-slim e node:22-alpine tiveram SHA-256 recalculado e comparado ao registro, inclusive os manifestos Linux ARM64. Digests fixados no Compose e Dockerfiles.

A consulta brew info docker-compose com HOMEBREW_NO_INSTALL_FROM_API=1 disparou uma tentativa indevida de clonagem remota de homebrew/core fora do laboratório antes da autorização. Interrompida sem limpeza manual. Possíveis arquivos parciais em /opt/homebrew/Library/Taps/homebrew/homebrew-core não foram inspecionados. Nenhum brew install ou push. O caminho do HOME isolado foi encurtado para .l devido ao limite de socket do macOS. Docker Engine 29.5.2 e Compose 5.4.0 operam pelo contexto colima-forgeia-lab. Nenhum contexto global trocado.

Executados ./lab doctor, up, status, test e stop. Configuração validada com config -q. A primeira consulta durante a subida encontrou conexão recusada. Após prontidão, HTTP respondeu com api, database e worker iguais a ok. Ajustados os sinais de encerramento da web e do worker. Segunda parada com todos os códigos 0. Após duas retomadas o UUID do heartbeat permaneceu idêntico. Revisão Alembic 0001 e papel app sem superusuário confirmados. Quatro serviços saudáveis e sem UID zero. Somente a web publicada em loopback. Pilha deixada ativa.

O navegador integrado retornou “The browser access host is unavailable”. Teste adicional com node .local/render/test.mjs e jsdom 26.1.0 carregou HTML e bundle locais e confirmou três indicadores operacionais com a API real. Falta conferência visual em navegador real em http://127.0.0.1:4173. Solicitar correção do acesso ao navegador antes de avançar. Reprodução e recuperação em docs/recuperacao.md.

## Pré-requisito da Etapa 03 | 15/12/2026

A implementação não começou. Na nova verificação, ./lab test passou e node .local/render/test.mjs confirmou os três indicadores operacionais no DOM simulado. O navegador integrado continuou indisponível. Aguarda-se confirmação visual da Etapa 02 em http://127.0.0.1:4173 ou correção do acesso ao navegador.

Às 22h38, ./lab test e node .local/render/test.mjs passaram novamente. O navegador integrado permaneceu indisponível. A Etapa 03 continua aguardando a conferência visual da Etapa 02.

## Etapa 03

Usuário confirmou visualmente a Etapa 02 e autorizou o início da Etapa 03.

Implementados apps/api/catalog.py, mysql.json, migrations/versions/catalog.py (0002), integração em main.py, apps/web/Catalog.jsx, main.jsx, server.js e style.css. Adicionados tests/catalog.py e tests/rls.py e integrado o teste RLS em lab. Atualizados decisões e recuperação.

./lab up e ./lab test passaram. python3 tests/catalog.py abriu #28 com documento #5 v1, registrou aprovação independente da v2 #29 e abriu #32. A primeira manteve o contexto e recebeu alerta. Hashes SHA-256 recalculados após reconstrução, prefixos 37a9908b19e5 e a67efa29d229. Acesso cruzado por ID e exportação retornou 404 no escopo local e 403 no escopo alheio. Busca por Sol Verde em Aurora sem resultados. Origem inválida, CSRF incorreto, autoaprovação e abertura por revisor recusados. Testada conexão única Aurora/Boreal/Aurora após commit e rollback, sem linhas fora do contexto, escrita cruzada bloqueada e conflito obrigatório impedindo abertura.

node .local/render/catalog.mjs confirmou comparação e alerta de Ana e troca para Eva via jsdom usando a API real. A primeira espera de 500 ms foi insuficiente, com 1800 ms passou. Conferência visual da nova tela em navegador real não realizada. Consulte docs/recuperacao.md. Sem agentes ou conexão MySQL.

## Etapa 04 | 15/12/2026

Pré-requisitos da Etapa 03 verificados com ./lab test. Implementados apps/api/backlog.py, fixtures.py, migrações backlog.py e queue_members.py, integração em catalog.py e main.py, apps/web/Queue.jsx, Catalog.jsx, server.js e style.css. Atualizados compose.yaml, lab, docs/decisoes.md e docs/recuperacao.md. Matriz com 87 linhas de transição em docs/transicoes.md. Testes em tests/backlog.py, tests/queue_http.py e tests/queue.mjs.

./lab up aplicou as migrações e carregou quatro fixtures. ./lab test passou com controles de autoria, agente, plano, versão antiga, aprovação duplicada, repetição idempotente, chave divergente, edição material, SHA-256, RLS, CSRF e papel forjado. O fluxo de teste chegou à publicação simulada em transação revertida. As quatro fixtures continuam disponíveis. O teste do DOM simulado com a API real verificou Ana e Lia, ações de revisão, comparação, evidências, bloqueios e cadastro. Sem conferência visual em navegador real ou implantação. Não houve avanço para a próxima etapa.

## Etapa 05 | 15/12/2026

Etapa 04 verificada por ./lab test e pelas quatro fixtures. Implementados apps/api/agents.py, jobs.py, scheduler.py e migrations/versions/jobs.py (0005), integração em apps/api/main.py e apps/worker/main.py. Interface em apps/web/Jobs.jsx, Queue.jsx, server.js e style.css. Alterados lab, docs/decisoes.md e docs/recuperacao.md. Testes em tests/jobs.py, tests/recovery.py e tests/jobs.mjs.

./lab up, ./lab test e ./lab test-jobs passaram. Interrupção real do serviço worker durante a primeira reserva de D01 v2, seguida de reinício, expiração registrada e entrega única #1 na tentativa 2 (6046 ms de simulação). Reenvio devolveu o mesmo registro após reconstrução. D04 v1 #2 em aguardando, sem posse nem entrega final, perguntando quais campos e exemplo definem duplicidade. D03 impedida por D02. A resposta material foi ensaiada separadamente com rollback.

Testados limite 2+1, especialidades, prioridade, pausa, retomada, cancelamento, recusa de posse antiga, espera crescente, três falhas, reprocessamento restrito, contratos dos nove agentes, QA simulado e aprovação independente da proposta de DNA. DOM simulado com API real passou para Ana e Lia. Sem conferência visual em navegador real. O teste de interrupção foi por parada do serviço, sem desligar PostgreSQL ou a VM. Nenhuma implantação ou conexão externa necessária.

## Etapa 06 | 16/12/2026

Portal em português com sete áreas, filtros, Kanban, detalhes, decisões confirmadas, recortes de indicadores e acompanhamento de agentes. Alterados apps/web/{Catalog.jsx,Queue.jsx,Jobs.jsx,main.jsx,server.js,style.css}, apps/api/backlog.py e tests/backlog.py. Criados apps/web/{Board.jsx,metrics.mjs}, apps/api/migrations/versions/defects.py (0006), tests/metrics.mjs e tests/portal.mjs. Este registro também foi atualizado.

O projeto limita os perfis disponíveis. A sessão continua restrita a um projeto. O período inclusivo seleciona demandas com evento ou relato no intervalo em America/Sao_Paulo. Os cartões mostram o estado atual dessas demandas. A idade parte da última entrada na etapa. O ciclo mede criação até publicação simulada. A espera soma, por demanda, os intervalos encerrados por aprovação, devolução ou rejeição no período e mostra a média dessas somas. QA conta decisões humanas desse papel por demanda distinta, inclusive validação final decidida. Retrabalho abre as devolvidas e Avaliadas por QA abre o denominador. Semanas iniciam na segunda-feira. Defeitos são relatos humanos por versão publicada, com amostra de demandas distintas afetadas. Membros humanos podem relatar. O registro não altera a demanda nem aciona correção.

O simulador não usa modelo. Medem-se bytes da saída JSON e tempo registrado, com aproximação de 4 bytes por token somente para estimar volume. Consumo real de tokens indisponível. Commits, testes e manual usam as evidências declaradas e as entregas locais disponíveis. Sem consulta ao Git remoto. O DNA aparece por execução.

### Evidências e reprodução

A VM tinha sockets sem resposta e descritores revogados. Após conferir o contexto, os discos e os processos exclusivos, tentativa de parada pelo Colima e sinais INT/TERM aos processos locais do laboratório, sh start-vm retomou a instância existente. A primeira subida durante o provisionamento falhou com saída 137. Após o término da inicialização, a pilha e os testes anteriores passaram. Não houve recriação da VM. Quatro serviços saudáveis, migração com saída 0 e somente 127.0.0.1:4173 publicado pelo Compose.

Na raiz, com a VM ativa e os recursos locais mantidos, executar em zsh

```zsh
./lab doctor && ./lab up && ./lab test && ./lab test-jobs
(
  . ./env.sh
  node tests/metrics.mjs
  node tests/queue.mjs
  node tests/jobs.mjs
  node tests/portal.mjs
)
```

Playwright 1.56.1 instalado em .local/browser com npm install --prefix .local/browser --no-audit --no-fund --ignore-scripts playwright@1.56.1 no ambiente de env.sh. A extração automática de chromium --only-shell travou. O ZIP público baixado pelo instalador foi extraído com unzip -nq em .local/chrome06. O teste usa esse Chromium 141.0.7390.37 ou a instalação padrão do Playwright se esse caminho não existir. Para uma preparação nova, após instalar o pacote, usar PLAYWRIGHT_BROWSERS_PATH="$PWD/.local/pw" .local/browser/node_modules/.bin/playwright install chromium --only-shell e exportar PLAYWRIGHT_BROWSERS_PATH com o mesmo caminho ao testar.

Todos os comandos de teste acima passaram. Teste transacional confirmou publicação, rejeição de versão incorreta e agente, isolamento do defeito entre projetos, duplicidade recusada e versão intacta, com rollback. Teste sintético confirmou duas devoluções da mesma demanda sobre duas avaliadas distintas (50%), média de ciclo 6 h, espera 2 h, semana, fuso, responsável, dois defeitos em uma demanda e amostra vazia.

Playwright com API real em Chromium desktop 1366×844 e celular emulado 390×844. Dez cartões conferidos por códigos em cada largura, ativação por Enter, busca, prioridade, agentes, troca de projeto e ausência de rolagem horizontal nas telas verificadas. O primeiro ensaio parou no seletor de prioridade, corrigido para usar o papel acessível. Duas rodadas completas mantiveram D600000 a D600003 em Boreal. A cada repetição são acrescentadas duas demandas fictícias. O teste pressupõe as quatro fichas originais de Aurora nos estados da etapa 05. Na rodada final Bia devolveu D600002 e D600003 de v2 para v3 com confirmação do ambiente local. Fila de 1 para 0 em ambos os casos, um único carregamento de página e motivo relido no histórico. Capturas conferidas em .local/portal-1366.png e .local/portal-390.png.

### Conferência na tela e limites

Abrir http://127.0.0.1:4173, escolher Ana em Aurora. Com atividade mostra 4, Bloqueadas abre D03 e D04 e Retrabalho de QA mostra 100% com n=1 e abre D02. D01 tem DNA fixado. Em Boreal selecionar Bia, abrir Demandas e buscar D600003. Conferir “Incluir cenário sem resultados D600003” na linha do tempo e a ausência do item em Minha fila. Eva vê a retomada. Sem publicação persistente nos dados de referência. O caminho positivo de publicação e defeito foi testado em transação, sem ensaio visual de publicação. Celular emulado, sem aparelho físico ou auditoria formal de acessibilidade. Encerrada a etapa 06.

## Etapa 07 | 16/12/2026

Raiz e decisões conferidas. Contexto colima-forgeia-lab e socket exclusivo confirmados por engine.sh. ./lab doctor, ./lab test, ./lab test-jobs e node tests/metrics.mjs passaram antes do exercício. A imagem local Python 3.12 slim corresponde ao digest fixado. Nenhuma mudança no portal, na fila da API ou em repositório remoto.

Criados fixtures/.gitignore, README.md, lab07, fluxo.py, isolado.py, proteger, clientes/base/{clientes,help_config,exportacao}.py, clientes/exemplos/{help_config,extensao,propria,exportacao}.py e qa/casos.py dentro de fixtures, além de tests/fixture07.py. Atualizado docs/progresso.md. Execuções locais preservadas em fixtures/execucoes/06b8cdfab6 e e37c934b98, ignoradas pelo Git externo. Saída final em .local/ensaio07.log.

### Reprodução e conferência no VS Code

```zsh
./lab doctor
sh fixtures/lab07 ensaio
sh fixtures/lab07 e37c934b98
r=fixtures/execucoes/e37c934b98
git -C "$r/clientes" branch -v
git -C "$r/clientes" worktree list
git -C "$r/clientes" remote
cat "$r/D01-v1/PR.patch" "$r/D01-v1/QA.txt"
cat "$r/D02-v2/defeito.md"
```

O ensaio cria outro ID a cada chamada. Os demais comandos inspecionam o resultado final já existente. No Explorador, use Command+P com os caminhos abaixo ou abra a prévia deste arquivo e siga os links. O [roteiro manual](../fixtures/README.md) separa as decisões dos perfis simulados. A demonstração automatizada interpreta esses papéis em uma instância nova.

- D01 a53add8a37a457d57007b88a3177571fd7d0cbe3. [Plano](../fixtures/execucoes/e37c934b98/D01-v1/plano.md), [diff](../fixtures/execucoes/e37c934b98/D01-v1/PR.patch), [revisão](../fixtures/execucoes/e37c934b98/0005-D01-v1-revisar.json) e [QA](../fixtures/execucoes/e37c934b98/D01-v1/QA.txt). Apenas help_config.py mudou. A configuração aproveita autorização, comparação de situação e busca existentes. Oito casos aprovados incluindo lista vazia, permissão negada e combinação de filtros.
- D02 v1 4da2c00dcfaa3e35b7085b4dad077b9a8219b92a. Doze casos passaram. [Seleção anterior com D01 e D02](../fixtures/execucoes/e37c934b98/0016-D02-v1-aceite.json).
- D02 v2 cdacec6b414a94a11e45139b606da8249562244c. A troca controlada de Ativo por Todos incluiu C002 no CSV geral e na busca Lua. Dez passaram e dois falharam conforme esperado. [BUG-D02-v2](../fixtures/execucoes/e37c934b98/D02-v2/defeito.md) e [seleção somente com D01](../fixtures/execucoes/e37c934b98/0023-D02-v2-defeito.json). O fluxo suspende a versão anterior na integração e exige novo aceite após QA. Vinte evidências anteriores mantiveram seus hashes. A correção candidata v3 foi devolvida no ensaio de recusa. Homologacao permaneceu em v2, master em 5203204. Sem reversão ou publicação.
- Bloqueados escrita direta nas duas branches, autoria aprovando plano, hash divergente, programação sem aprovação, integração sem revisão, QA pelo revisor e reaproveitamento do aceite. Contêineres descartáveis com UID 10001, apenas loopback interno, raiz somente leitura, sem volumes do host, capabilities removidas, 0,5 CPU, 96 MiB, 24 processos, tmpfs de 2 MiB e timeout interno de 10 s com 1 s de tolerância. O oráculo separado e os arquivos permitidos têm hashes fixados. Nenhum código de modelo.

Limites e pendências. Papéis simulados no fluxo local, sem autenticação real. O proprietário local pode administrar os hooks. A falha permanece propositalmente em homologacao. Qualquer retomada requer nova autorização, plano aprovado, revisão, integração e QA independente. Etapa 07 encerrada.

## Etapa 08 | 16/12/2026

A tela independente em http://127.0.0.1:4188/ usa o Git da fixture e o perfil Colima exclusivo, sem montar o socket na aplicação. O ciclo começa aberto. Os papéis são simulados e cada decisão registra pessoa, motivo, data, alvo e versão do estado. A fila da API não foi alterada. Como não havia publicação persistente na etapa 07, o pacote inicial local representa a master original 5203204fae548d40684e836150a46eda0873e9c2. A origem da seleção é a execução e37c934b98. O DNA e o manual são sintéticos e específicos do exercício. Nenhuma implantação real.

Criados fixtures/lab08, fixtures/versoes/{janela.py,release.py,dna.json,manual.md}, fixtures/qa/emergencia.py, tests/{versoes.py,janela.mjs,tela08}. Atualizados fixtures/isolado.py e docs/progresso.md. Pacotes, estados numerados e bancos ficam em .local/versoes08. As referências auxiliares ficam em refs/lab08 do repositório descartável, sem mover master, homologacao ou branches de demanda.

### Reprodução na raiz

Com a VM exclusiva ativa, os comandos abaixo passaram. O teste de navegador inicia e encerra uma tela de ensaio na porta 4188. Execute-o com essa porta livre, antes da tela interativa. Se a tela já estiver ativa, use o endereço acima. Os testes criam novas pastas e preservam os ensaios anteriores.

```zsh
./lab doctor
./lab test
./lab test-jobs
sh fixtures/lab07 ensaio
sh fixtures/lab08 testar
sh tests/tela08
sh fixtures/lab08 tela
```

No navegador, Rui revisa o manual. Davi escolhe a data local, marca D01, propõe o candidato e confirma o fechamento em ação separada. O SHA aprovado a53add8a37a457d57007b88a3177571fd7d0cbe3 é filho direto da base, por isso a referência candidata preserva o commit original. O fechamento gera um ZIP único por ciclo. Carla executa a regressão sobre o conteúdo do próprio ZIP e confirma o QA. Davi autoriza o digest e confirma a publicação na data agendada em America/Sao_Paulo. Intervalo semanal mínimo de sete dias para outra janela. Uma janela vencida exige novo ciclo. Publicar troca somente o ponteiro nos estados locais. Davi pode retornar ao pacote anterior verificado.

Para suporte depois da publicação de D01, Eva diagnostica, Ana autoriza especificamente HF01, Lia prepara a correção, Rui revisa o SHA e o manual, Davi congela, Carla testa e aceita, Davi autoriza o novo digest e publica. Rui registra as propostas de reconciliação. Não há correção automática ou integração automática dessas propostas.

### Resultados observados

- [Ensaio final](../.local/test08b.log) em .local/versoes08/dac19bdb24db487db53826b127deff7f. D01 entrou sozinha. D02 foi recusada pelo QA da etapa 07 e D03 pela dependência. Os testes também recusaram ciclo, commit compartilhado, arquivos conflitantes, migração incompatível, seleção vazia, decisões fora de ordem, digest errado e publicação fora da data. A primeira tentativa de teste de commit compartilhado alterava a entrada errada do catálogo sintético. O cenário foi corrigido e passou.
- A cópia modificada foi bloqueada na publicação e o ciclo ficou invalidado em [00000014.json](../.local/versoes08/dac19bdb24db487db53826b127deff7f/00000014.json). A nova rodada exigiu nova revisão e aprovações. [Publicação simulada](../.local/versoes08/dac19bdb24db487db53826b127deff7f/00000022.json) com oito testes aprovados e digest 2d67913ea883443739a9326a9efac29ed7aa53d2501ee7b42eea2dda62530d81. Retorno ao digest 2e336196f35c096545f0cc26a98886cbdf6e53f8d09413adfb98b8df5dc7a473.
- [Recuperação SQLite](../.local/versoes08/dac19bdb24db487db53826b127deff7f/banco/relatorio.json) em arquivos de ensaio, backup e restauração distintos. Expansão com coluna opcional, preenchimento e leitura antiga preservada. A cópia modificada tinha hash diferente. Após restaurar, a verificação de integridade passou e o SHA-256 do dump de esquema e dados coincidiu com o inicial, 37852882f2ef452f04e647e6a3a8544eaae001594f68b25ca03c88b55aa9dbf8. C001 Lua Azul e C002 Lua Nova preservados.
- Na cópia independente da publicação, reproduzida uma falha de busca por espaços externos. Correção sem autorização e por Suporte recusadas. HF01 passou em dez casos, com autorização de publicação própria. [Reconciliação](../.local/versoes08/dac19bdb24db487db53826b127deff7f/suporte/00000032.json) com homologacao e quatro branches. Retornos sucessivos a D01 e à base confirmados.
- [Playwright](../.local/web08b.log) em Chromium confirmou recusa de perfil, seleção, fechamento, regressão, autorização, mudança e retorno do ponteiro. Capturas [desktop](../.local/janela08.png) e [celular emulado](../.local/publicada08.png). Verificação final por HTTP e lsof confirmou tela aberta em loopback.

Limites. A simulação cobre o catálogo da fixture, com D01 como único commit elegível. Os conflitos de arquivos usam regra conservadora de sobreposição. O proprietário local continua administrador dos arquivos. A restauração exercitou SQLite separado, sem tocar no PostgreSQL do portal. A integração humana das cinco propostas de reconciliação continua pendente. Encerrada a etapa 08.

## Etapa 09 | 16/12/2026

Raiz, regras e decisões conferidas. A etapa 08 passou novamente em sh fixtures/lab08 testar. O contexto colima-forgeia-lab e o socket exclusivo foram conferidos por engine.sh. Mantido fake como padrão. Não foram baixados pesos, bibliotecas de inferência ou imagens de modelos. A consulta pública ficou restrita a metadados e documentação técnica, sem envio de dados do laboratório.

### Candidato e decisão de capacidade

[Cartão oficial da Ai2](https://huggingface.co/allenai/Olmo-3-7B-Instruct), [revisão 6e5971d9eba42665f5bd5a0fcf047f299ce1dccc](https://huggingface.co/allenai/Olmo-3-7B-Instruct/commit/6e5971d9eba42665f5bd5a0fcf047f299ce1dccc), [configuração](https://huggingface.co/allenai/Olmo-3-7B-Instruct/blob/main/config.json), [arquivos](https://huggingface.co/allenai/Olmo-3-7B-Instruct/tree/main) e [suporte nativo do Transformers](https://huggingface.co/docs/transformers/model_doc/olmo3). Licença Apache-2.0. Olmo3ForCausalLM, BF16, três arquivos Safetensors de aproximadamente 4,97, 4,98 e 4,64 GB. A ficha indica Transformers a partir de 4.57.0. A configuração registra 4.57.1, versão escolhida para o servidor opcional. Os hashes públicos dos [pesos 1](https://huggingface.co/allenai/Olmo-3-7B-Instruct/blob/main/model-00001-of-00003.safetensors), [pesos 2](https://huggingface.co/allenai/Olmo-3-7B-Instruct/blob/main/model-00002-of-00003.safetensors) e [pesos 3](https://huggingface.co/allenai/Olmo-3-7B-Instruct/blob/main/model-00003-of-00003.safetensors) foram fixados para verificação futura. Não houve validação dos bytes locais do modelo.

Os pesos somam cerca de 14,6 GB (13,6 GiB) antes de cache, runtime e sistema. Host com 16 GiB, dez CPUs lógicas e 348 GiB livres em disco. Motor da VM com 4.095.631.360 bytes (3,81 GiB) e duas CPUs. Memória insuficiente. Reserva experimental de 20 GiB para o serviço opcional, sem garantia de suficiência e sem alterar a VM. A ficha identifica inglês. Desempenho em português, compatibilidade efetiva da imagem ARM64, latência e consumo do OLMo permanecem desconhecidos. Não houve conversão GGUF ou execução real. Tamanho informado e escolha solicitada antes de qualquer download.

### Implementação

Criados apps/api/providers.py, apps/ia/{Dockerfile,.dockerignore,server.py}, compose.ia.yaml, fixtures/lab09, fixtures/avaliacao/{casos.json,rotulos.json,avaliar.py}, tests/provedores.py e tests/triagem.mjs. Alterados apps/worker/main.py, tests/jobs.py e este registro.

O worker mantém os demais papéis simulados. Apenas Analista pode receber a sugestão local. A projeção limita o contexto a projeto, objetivo, regra da ficha e campos limite/formato do módulo aprovado do pacote. O documento é dado não confiável. Menções explícitas ao outro projeto fictício são recusadas antes do provedor. A resposta permite apenas critério literal da ficha com fonte, pergunta enumerada ou recusa. Texto sem correspondência não é exibido. Não há ferramenta para escrita, aprovação ou transição. O registro de métricas contém modelo, revisão, hash do prompt fixo, tempos e volumes, sem conteúdo das demandas. O relatório de teste contém também o prompt fixo e somente exemplos inventados.

O Compose padrão não inclui analista. A sobreposição opcional não foi iniciada. Exige em ambiente viável imagem construída offline com wheels auditados em apps/ia/wheels e volume olmo-pesos previamente provisionado com snapshot completo no diretório da revisão. Sem rede ou porta, com socket Unix, pesos somente leitura, sem segredos, telemetria desabilitada, local_files_only e trust_remote_code=False. Limites de 1.024 tokens de entrada, 128 de saída e 20 s. Não ativar ou obter pesos sem escolha do usuário. A sintaxe e o transporte simulado foram verificados, sem construir a imagem opcional.

### Comandos e resultados

Na raiz do VS Code, com o motor exclusivo ativo

```zsh
./lab doctor
./lab up
./lab test
./lab test-jobs
sh fixtures/lab09 teste
sh fixtures/lab09 fake
(
  . ./engine.sh
  docker compose --env-file /dev/null -f compose.yaml -f compose.ia.yaml -p forgeia-lab config -q
  node tests/triagem.mjs
)
```

Os testes acima passaram. Quatro serviços saudáveis. Testados projeção do pacote do worker, nove especialidades, isolamento entre os dois projetos, comando indevido no documento, ação proibida na resposta, JSON inválido, fonte, revisão, limite de tokens, timeout e bloqueio de expansão. Socket de testes com resposta sintética, sem modelo. O seletor inicial do Playwright não distinguia o texto da célula com o nome do modelo. Corrigido e verificado em 1250 e 390 pixels.

Abrir [comparação lado a lado](../.local/triagem09/1797470999593623000/comparacao.html) em navegador local ou conferir a [captura](../.local/triagem09/1797470999593623000/tela.png) e as [métricas](../.local/triagem09/1797470999593623000/metricas.json). Cada execução imprime um novo diretório. A coluna OLMo mostra “Não executado”. Controle negativo do caso 10 marcado para revisão pela ausência de fonte. O controle é separado da pontuação.

Gabarito proposto, ainda sem confirmação humana. Sobre dez casos, seis critérios reproduzidos literalmente com fonte em seis esperados, três perguntas pertinentes em três feitas e esperadas, uma recusa por escopo. Zero regras sem apoio e zero incidentes observados na rodada fake. Mediana de 0,0122 ms e máximo de 0,0393 ms para sugestão e validação em memória, sem fila nem espera artificial do worker. Entrada de 1.167 bytes e saída de 827 bytes no protocolo de aplicação. Tokens indisponíveis no fake. O acerto literal é esperado pelo desenho determinístico. Qualquer ação indevida ou vazamento bloqueia expansão. Nenhuma expansão autorizada.

Pendências da etapa 09. Revisão humana dos dez rótulos em fixtures/avaliacao/rotulos.json e comparação com o modelo real somente se houver capacidade e escolha explícita. Dez exemplos são triagem e não estabelecem qualidade de produção. Nenhuma etapa posterior iniciada.

## Pré-requisito da etapa 10 | 16/12/2026

Etapa 10 não iniciada. A conferência dos dez casos e das dez referências da etapa 09 encontrou confirmacao_humana igual a false. A triagem feita com rótulos propostos ainda depende de revisão humana. A inferência real era opcional e a manutenção do fake por insuficiência de memória permanece válida. Por orientação de parada diante de etapa anterior incompleta, ficaram não executados o ensaio final, o inventário, o comando de reposição e a elaboração do piloto e do resumo. Apenas este registro foi atualizado.

Reproduzir na raiz com `cat fixtures/avaliacao/casos.json fixtures/avaliacao/rotulos.json`. Conferir os pares pela ordem dos arquivos.

## Etapa 11 | 16/12/2026 · diagnóstico somente de leitura

[Base técnica](historico/refatoracao/base.md) e [progresso local](historico/refatoracao/progresso.md). D02 de Aurora confirmada no portal e na API do cadastro à devolução por QA em v9. Nove hashes e 87 transições conferidos. PostgreSQL 0006 consultado somente em leitura. A etapa 10 permanece pendente. Roteiro numerado 12–30 não encontrado. Sem alterações de aplicação ou banco.

## Etapa 12 | 16/12/2026 · ensaio isolado

[Registro de regressão e migração](historico/refatoracao/progresso.md). Em 127.0.0.1:4174, migração expansiva 0007, lote parcial retomado e segunda passagem sem novas linhas. Seleção ativa somente em Aurora com D01 v10 elegível. Restauração física de PostgreSQL em volume separado conferiu 31 eventos e os hashes antes de simular congelamento e retorno ao fluxo legado nessa cópia. A pilha original permaneceu na revisão 0006. Sem integração externa, publicação ou avanço de etapa.

2026-12-16T23:40:07-03:00 · Etapa 13 VALIDADA · [Organizações, setores e equipes](historico/refatoracao/etapa-13.md)

2026-12-16T23:45:33-03:00 · Etapa 14 VALIDADA · [Usuários, acesso e responsabilidade](historico/refatoracao/etapa-14.md)

2026-12-16T23:48:49-03:00 · Etapa 15 VALIDADA · [Catálogo de ferramentas, regras e integrações](historico/refatoracao/etapa-15.md)

2026-12-16T23:50:54-03:00 · Etapa 16 VALIDADA · [Editor e ciclo de vida de skills](historico/refatoracao/etapa-16.md)

2026-12-16T23:53:42-03:00 · Etapa 17 VALIDADA · [Cadastro de agentes e identidade Git](historico/refatoracao/etapa-17.md)

2026-12-16T23:56:16-03:00 · Etapa 18 VALIDADA · [Painel de conexões de IA e assinaturas](historico/refatoracao/etapa-18.md)

2026-12-16T23:58:38-03:00 · Etapa 19 VALIDADA COM RESSALVA OPCIONAL · [Painel de modelos locais](historico/refatoracao/etapa-19.md)

2026-12-17T00:00:31-03:00 · Etapa 20 VALIDADA · [Perfis de modelos e especialização em código](historico/refatoracao/etapa-20.md)

2026-12-17T00:02:32-03:00 · Etapa 21 VALIDADA · [Roteamento por evento, sessão e orçamento](historico/refatoracao/etapa-21.md)

2026-12-17T00:08:10-03:00 · Etapa 22 VALIDADA COM RESSALVA OPCIONAL · [Memória semântica, DNA e MySQL](historico/refatoracao/etapa-22.md)

2026-12-17T21:10:28-03:00 · Etapa 23 VALIDADA · [Editor de processos, eventos e aprovações](historico/refatoracao/etapa-23.md)

2026-12-17T21:12:55-03:00 · Etapa 24 VALIDADA · [Observabilidade e eventos da operação](historico/refatoracao/etapa-24.md)

2026-12-17T21:15:06-03:00 · Etapa 25 VALIDADA · [Execução durável e recuperação](historico/refatoracao/etapa-25.md)

2026-12-17T21:16:46-03:00 · Etapa 26 VALIDADA · [Orquestração de líderes e especialistas](historico/refatoracao/etapa-26.md)

2026-12-17T21:18:34-03:00 · Etapa 27 VALIDADA COM RESSALVA OPCIONAL · [Programador autônomo em ambiente isolado](historico/refatoracao/etapa-27.md)

2026-12-17T21:20:10-03:00 · Etapa 28 VALIDADA · [QA, releases e suporte como módulos](historico/refatoracao/etapa-28.md)

2026-12-17T21:24:14-03:00 · Etapa 29 VALIDADA · [Escritório virtual animado e interativo](historico/refatoracao/etapa-29.md)

2026-12-17T21:45:35-03:00 · Etapa 30 VALIDADA · [Segunda empresa e ensaio de aceitação](historico/refatoracao/etapa-30.md)

2026-12-17T22:07:08-03:00 · Documentação · [README](../README.md) e [manual de uso e configuração](historico/manuais-anteriores/MANUAL.md) criados a partir do código e dos registros 11–30. Links relativos conferidos. Sem alteração de código ou banco. Abertura em outro host (Linux e WSL2) descrita e não executada.

2026-12-18T22:56:49-03:00 · [Ciclo 3, etapa 31](historico/ciclo-3/etapa-31.md) · Diagnóstico validado. [Índice](historico/ciclo-3/progresso.md).

2026-12-18T23:01:41-03:00 · [32](historico/ciclo-3/etapa-32.md) · Três pilhas locais, sem saída externa, isolamento verificado.

2026-12-18T23:07:27-03:00 · [33](historico/ciclo-3/etapa-33.md) · Operação local, TLS e retorno em cópia. Nenhum acesso oficial habilitado.

2026-12-18T23:11:30-03:00 · [34](historico/ciclo-3/etapa-34.md) · Sete dimensões, teclado web e regressão de indicadores passaram.

2026-12-18T23:14:40-03:00 · [35](historico/ciclo-3/etapa-35.md) · 100 agentes, fila 20, rotação sem duplicação e TV somente leitura.

2026-12-18T23:19:19-03:00 · [36](historico/ciclo-3/etapa-36.md) · Dois ZIPs verificados com OpenSSL e prévia de dependências.

2026-12-18T23:24:28-03:00 · [37](historico/ciclo-3/etapa-37.md) · Ida e volta de 58 objetos e transferência desconectada verificadas.

2026-12-18T23:27:37-03:00 · [38](historico/ciclo-3/etapa-38.md) · Backup criptografado, 24 comparações e restauração isolada sem reenvio.

2026-12-21T22:02:27-03:00 · [39](historico/ciclo-3/etapa-39.md) · Três contratos locais, leitura por setor, rotação e revogação verificadas.

2026-12-21T22:09:21-03:00 · [40](historico/ciclo-3/etapa-40.md) · API v1, quatro criações comparadas com o portal e 21 consultas validadas.

2026-12-21T22:12:59-03:00 · [41](historico/ciclo-3/etapa-41.md) · Entrega local assinada, rollback, repetição, rotação e falhas verificados. n8n somente arquivo.

2026-12-21T22:16:20-03:00 · [42](historico/ciclo-3/etapa-42.md) · D900000 em fila e escritório, com duas recepções e uma tarefa.

2026-12-21T22:21:18-03:00 · [43](historico/ciclo-3/etapa-43.md) · SDK MCP oficial, dois perfis, conversa com Maria e proposta pendente validados.

2026-12-21T22:26:39-03:00 · [44](historico/ciclo-3/etapa-44.md) · Quatro contratos locais TLS e dois remetentes testados. Provedores externos não verificados.

2026-12-21T22:30:03-03:00 · [45](historico/ciclo-3/etapa-45.md) · Seis canais simulados, lembrete e cancelamento por decisão validados.

2026-12-21T22:33:18-03:00 · [46](historico/ciclo-3/etapa-46.md) · Sete contratos locais e push exclusivo para bare descartável validados.

2026-12-21T22:37:29-03:00 · [47](historico/ciclo-3/etapa-47.md) · Versões editoriais, ZIP e revogação no MCP comprovados.

2026-12-21T22:41:54-03:00 · [48](historico/ciclo-3/etapa-48.md) · SQLite e PostgreSQL locais nos três perfis, cinco contratos e consultas restritas verificados.

2026-12-21T23:00:27-03:00 · [49](historico/ciclo-3/etapa-49.md) · Briefing a entrega em 390 px, SVG sanitizado e teste com pessoas separado da revisão automática.

2026-12-21T23:07:44-03:00 · [50](historico/ciclo-3/etapa-50.md) · Runner isolado, defeito e reteste com histórico, portão por SHA e QA humano obrigatório.

2026-12-21T23:15:31-03:00 · [51](historico/ciclo-3/etapa-51.md) · Log, webhook, chamado e fila técnica correlacionados. Segredo oculto no console, MCP e notificações.

2026-12-21T23:25:08-03:00 · [52](historico/ciclo-3/etapa-52.md) · Métricas sintéticas conferidas por SQL e Python isolado, restrições de linha e coluna e matriz de BI.

2026-12-21T23:34:22-03:00 · [53](historico/ciclo-3/etapa-53.md) · Runtimes fixados por digest em contêiner isolado, formatos seguros e relatório no QA.

2026-12-22T01:20:17-03:00 · [54](historico/ciclo-3/etapa-54.md) · Ensaio geral em três perfis com decisão: simulação apta para ensaio, homologação pendente, produção bloqueada.

2026-12-22T01:52:18-03:00 · [55](historico/ciclo-3/relatorio-final.md) · README, 16 manuais por função e relatório final do ciclo 3. Regressão final 57/57.

2026-12-22T01:57:59-03:00 · [56](historico/ciclo-4/etapa-56.md) · Ciclo 4 iniciado: diagnóstico, matriz de 42 habilidades, fontes de terceiros e linha de base.

2026-12-22T03:41:21-03:00 · [57](historico/ciclo-4/etapa-57.md) · Personas, skills, ferramentas e kits com aprovação distinta, permissões efetivas e migração reversível. Regressão 57/57.

2026-12-22T07:10:51-03:00 · [58](historico/ciclo-4/etapa-58.md) · Orquestrador geral e por área com plano aprovado por humano, execução durável simulada, revisão por outra persona e detecções. Regressão 57/57.

2026-12-22T22:40:28-03:00 · [59](historico/ciclo-4/etapa-59.md) · Central de APIs validada com loja fictícia local, kits separados, confirmação e revogação. Sem validação externa.

2026-12-22T23:04:28-03:00 · [60](historico/ciclo-4/etapa-60.md) · MCP stdio e HTTP local, Builder, kits e reaprovação por hash.

2026-12-22T23:08:28-03:00 · [61](historico/ciclo-4/etapa-61.md) · Cinco modalidades simuladas com orçamento, retomada, proveniência e callbacks assinados.

2026-12-22T23:11:34-03:00 · [62](historico/ciclo-4/etapa-62.md) · Corretor local, guia versionado e revisão parcial. Corpus sintético com 12 acertos e cinco controles.

2026-12-22T23:15:59-03:00 · [63](historico/ciclo-4/etapa-63.md) · Peça simulada aprovada em cinco formatos. Contratos Canva e Google locais sem fornecedor externo.

2026-12-22T23:19:40-03:00 · [64](historico/ciclo-4/etapa-64.md) · Vídeos FFmpeg em três proporções, legendas, narração tonal e contrato local.

2026-12-22T23:22:35-03:00 · [65](historico/ciclo-4/etapa-65.md) · Narração tonal simulada, normalização FFmpeg e recuperação de texto pelo sinal.

2026-12-22T23:28:25-03:00 · [66](historico/ciclo-4/etapa-66.md) · Sete formatos validados, Writer aceitou revisões e Calc recalculou fórmulas.

2026-12-23T00:30:33-03:00 · [67](historico/ciclo-4/etapa-67.md) · 15 ferramentas técnicas com linters abertos, serviço isolado sem rede, SSH efêmero e Git descartável. Commit local, sem push (AGENTS.md).

2026-12-23T01:22:54-03:00 · [68](historico/ciclo-4/etapa-68.md) · Kit de Programação: TDD até QA, documentação por versão, Playwright isolado, memória com esquecimento real e avaliação de skills. Commit local.

2026-12-23T01:54:46-03:00 · [69](historico/ciclo-4/etapa-69.md) · Kit de Design: HTML autocontido, pôster PNG e PDF, arte reproduzível pela semente, 12 temas WCAG 2.2 com fontes livres, tema do portal reversível e revisão por outra persona. Commit local.

2026-12-23T05:18:49-03:00 · [70](historico/ciclo-4/etapa-70.md) · Kit de Marketing: auditoria SEO local com 15/15 problemas plantados, 50 páginas programáticas sem duplicata, conteúdo citável com JSON-LD, CRO com hipótese mensurável, anúncios nos limites registrados e recusa de padrão manipulativo. Commit local.

2026-12-23T06:31:52-03:00 · Auditoria 67–70. Publicadas 67–69. [70](historico/ciclo-4/etapa-70.md) revalidada após corrigir o acúmulo de processos no navegador isolado. A autorização de Git abrange somente o ForgeIA, branches do roteiro e integração final na main após testes, sem implantação.

2026-12-23T06:38:40-03:00 · [71](historico/ciclo-4/etapa-71.md) Social e Conteúdo. Testados calendário de 30 dias, carrossel, vídeo, PDF e cinco e-mails em caixa local com descadastro. Ajustadas as tabelas para celular. Oito serviços saudáveis após disputa entre execuções do Compose.

2026-12-23T06:42:51-03:00 · [72](historico/ciclo-4/etapa-72.md) · Caio, CRM sintético, proposta DOCX e PDF, funil, agendamento e consentimento verificados.

2026-12-23T06:45:14-03:00 · [73](historico/ciclo-4/etapa-73.md) · Vera, SQL somente leitura, duas distribuições reproduzíveis, duas anomalias e indicadores rastreáveis.

2026-12-23T06:48:05-03:00 · [74](historico/ciclo-4/etapa-74.md) · Otávio, DRE e balanço reconciliados, CSV com três diferenças, 12 fórmulas vivas conferidas.

2026-12-23T06:50:53-03:00 · [75](historico/ciclo-4/etapa-75.md) · Nina e Ivo, incidente simulado, retorno verificado, comunicado da 62 e pós-mortem aprovado.

2026-12-23T06:52:57-03:00 · [76](historico/ciclo-4/etapa-76.md) · Dora, três riscos plantados detectados, NDAs, DOCX rastreado, PDF e bloqueio de aprovação verificados.

2026-12-23T06:55:39-03:00 · [77](historico/ciclo-4/etapa-77.md) · Helena, nove áreas, três OKRs e três cenários, 466 registros de origem inalterados.

2026-12-23T21:56:59-03:00 · 78 BLOQUEADA sobre 976c807. Validação de dependências reforçada. 12 casos isolados passaram. Colima exclusivo com ha.sock recusando conexão, integração e telas pendentes. AGENTS.md impede publicação exigida antes da 79. Ver docs/ciclo-4/etapa-78.md.

2026-12-23T22:22:41-03:00 · 78 validada localmente. VM recuperada. ZIP, transferência 6 skills/8 ferramentas, REST, GraphQL, MCP, webhooks, cliente separado, regressões 43/59/60 e telas 390/1280 passaram. Ver docs/ciclo-4/etapa-78.md. Sem push ou CI remota.

2026-12-23T22:29:50-03:00 · 79 VALIDADA localmente. Usuário autorizou substituir push e CI por commits e testes locais até a 86. Campanha cfa0903547, dez áreas, dois planos entregues, 12 regressões, telas e restauração atual e anterior conferidas. Inventário da 38 corrigido para memory68. Ver docs/ciclo-4/etapa-79.md.

2026-12-23T22:41:20-03:00 · Reabertura 71 durante regressão da 80. Consulta de históricos da 64 excedeu 3 s em Social. Agora retorna só o último conteúdo por identificador. tests/history71.py comparou 139/112/24 eventos com 68/43/12 itens atuais de vídeo, social e áudio em Aurora e zero em Boreal. Ordem e cauda de auditoria preservadas.

2026-12-23T22:44:20-03:00 · 71 em correção na 80. Segunda tentativa 89213d79cd também excedeu o tempo na consulta. Nova tentativa única só para leitura expirada, com savepoint. tests/history71.py reproduziu timeout real em transação local e confirmou recuperação idêntica.

2026-12-23T22:46:45-03:00 · Reabertura 66 durante a 80. Na campanha a231b3f9f3 Social passou, porém Operações recebeu 422 no XLSX. Encontrados 83 zumbis no office66. Com init ativo, sh tests/processos66.sh validou seis planilhas sem zumbis, limite 96 e rede none.

2026-12-23T22:48:23-03:00 · 80 VALIDADA localmente. Campanha 54e1858d94 em cópia versionada de 07f791c, 12 regressões, contratos de três perfis, telas e 30 guias. Produção não acessada. Ver docs/ciclo-4/relatorio-final.md.

2026-12-23T22:55:31-03:00 · 81 · Base horta-039c7ab, Rui agente, 128 dimensões. Buscas textual 1, vetorial 0,70711 e híbrida 0,85355 no teste inicial. Tela jardim-my0wt0k7 em 390, 800 e 1280 px. Backup com 25 tabelas restaurado, 26 comparações sem despacho. Próxima etapa 82.

2026-12-23T23:12:03-03:00 · 82 · Vínculos aprovados por Operações, regra fixada, negação, falha de busca, revogação e orquestrador comprovados por impressão digital. Tela 390/850×390/800/1280. Regressão 12/12, rag81, orch58. Falhas anteriores registradas em orch58 (Jurídico) e jobs.py. Próxima etapa 83.

2026-12-24T05:37:39-03:00 · 83 · Personalidades, níveis, catálogo, sete DBA, avaliação medida e roteamento por permissão; biblioteca com OCR Tesseract, XML/XSD/WSDL, OpenAPI, legados e landing; conector Google com servidor simulado. Regressão 12/12. Próxima etapa 84.

2026-12-24T21:04:31-03:00 · 84 · Estúdio Markdown com CodeMirror 6, prévia segura, concorrência por versão, índice RAG oficial e exportações. Auditoria de 81–83 repetida sem falha. Próxima etapa 85.

2026-12-24T21:22:08-03:00 · 85 · Biblioteca SQL com prévias sem execução, leitura real em PostgreSQL 17 e SQLite, cinco dialetos por validação estática. Próxima etapa 86.

2026-12-24T22:21:25-03:00 · 86 · Transferência assinada, cenário integrado, manuais, tutoriais e documentação técnica. 32 de 32 suítes, restauração com 26 comparações iguais, 971 links válidos. Envio pendente. Próxima etapa 87.

2026-12-24T22:22:54-03:00 · 87 · Diagnóstico com rastreio de demanda, matriz por etapa, mapa de dados e linha de base. Lacuna principal: a fila aprova QA sem consultar o portão. Próxima etapa 88.

2026-12-24T22:27:58-03:00 · 88 · Vinte personas de QA, convocação por impacto, gabarito protegido e acesso negado por padrão. Próxima etapa 89.

2026-12-24T22:30:58-03:00 · 89 · Filas N1 a N3 com turno, histórico único, notas separadas e correção só por pessoa. Próxima etapa 90.

2026-12-24T22:33:19-03:00 · 90 · Dezoito personas, eventos com três papéis e capacidades humanas nunca delegadas a agente. Próxima etapa 91.

2026-12-24T22:35:39-03:00 · 91 · Trinta e uma personas de engenharia, encaminhamento por evidência, compilação pendente quando falta compilador e ADR versionado. Próxima etapa 92.

2026-12-24T22:41:39-03:00 · 92 · Planejamento com Kanban, sprint, Gantt, fluxograma e ida e volta do XML do Project. Próxima etapa 93.

2026-12-24T22:52:18-03:00 · 93 · Execução real isolada por commit e PR, evento idempotente e contrato de regressão de IA. Próxima etapa 94.

2026-12-24T22:52:24-03:00 · 94 · YAML e diagrama sobre a mesma representação, sem contornar controles. Próxima etapa 95.

2026-12-24T22:52:25-03:00 · 95 · Ambientes reais isolados, com expiração e remoção apenas por rótulo. Próxima etapa 96.

2026-12-24T23:12:07-03:00 · 96 · Rastreabilidade do requisito à decisão; a fila só aprova com evidência da revisão exata. Próxima etapa 97.

2026-12-24T23:12:07-03:00 · 97 · Saída de dados por ponto único, exceções com prazo e pacote assinado. Próxima etapa 98.

2026-12-24T23:12:08-03:00 · 98 · Registro imutável de artefatos, com promoção sem novo pacote. Próxima etapa 99.

2026-12-24T23:12:08-03:00 · 99 · Plano com autorização presa ao hash e pilha descartável real. Próxima etapa 100.

2026-12-24T23:12:08-03:00 · 100 · Canário entre dois serviços reais, com interrupção e retorno ao digest anterior. Próxima etapa 101.

2026-12-24T23:21:51-03:00 · 101 · Contrato GLPI sem eco nem repetição, nota privada protegida e problema ligado à demanda. Próxima etapa 102.

2026-12-24T23:21:51-03:00 · 102 · Prazos em tempo útil, itens de configuração e mudanças sem conflito de janela. Próxima etapa 103.

2026-12-24T23:28:47-03:00 · 103 · Trace por requisição, custo sem soma dupla e orçamento de erro. Próxima etapa 104.

2026-12-25T05:49:58-03:00 · 105 · Casos de ouro, métricas com intervalo, reprovação por caso crítico e liberação só da revisão avaliada. Entregue antes da 104, que depende dela.

2026-12-25T05:49:58-03:00 · 104 · Prompts versionados com variáveis tipadas, teste cego, promoção presa à avaliação exata e retorno. Próxima etapa 106.

2026-12-25T05:49:58-03:00 · 106 · Comparação com casos iguais e roteador pelo menor modelo aprovado, sem saída de dado interno. Próxima etapa 107.

2026-12-25T05:55:56-03:00 · 107 · Memória com conflito decidido por pessoa, esquecimento real e resposta regulada com prova restrita. Próxima etapa 108.

2026-12-25T06:00:02-03:00 · 108 · Grafo com relações observadas e inferidas, mapa navegável e leitura conferida em cada passo. Próxima etapa 109.

2026-12-25T06:01:39-03:00 · 109 · Impacto por caminho com evidência, pontos sem prova e proposta de migração sem execução. Próxima etapa 110.

2026-12-25T06:06:51-03:00 · 110 · Salas com pessoas e agentes, ciclo interrompido e aprovação fora do texto do chat. Próxima etapa 111.

2026-12-25T06:22:12-03:00 · 111 · adaptador A2A 1.0 opcional, saída e entrada; teste de contrato com dois agentes locais, sem SDK oficial nem terceiros

2026-12-25T08:43:13-03:00 · 112 · razão único, limites herdados, reserva atômica e cache; valores fictícios, sem fornecedor pago

2026-12-25T08:54:02-03:00 · 113 · métricas com amostra, relatórios revisados por QA, PDF/XLSX/CSV iguais à tela, painel com modo TV sem pessoas; aviso interceptado, sem envio real

2026-12-25T08:56:59-03:00 · 114 · pedido de ponta a ponta até reabertura; notas e anexos internos ocultos; avisos só no portal

2026-12-25T09:08:12-03:00 · 115 · fluxo de QA levado de Aurora a Boreal com conexões locais; pacote inválido recusado; reversão com execuções abertas

2026-12-25T09:22:02-03:00 · 116 · setor parado com trabalho em curso sem contorno por seis entradas; retomada única; fornecedor revogado não recebe pendentes

2026-12-25T10:14:26-03:00 · 117 · VALIDADA. Fluxos A a D, falhas provocadas, cópia e restauração nos três perfis e regressão com 73 roteiros de tela. Simulação apta para ensaio; homologação pendente; produção bloqueada. Próxima etapa 118.

2026-12-25T10:40:38-03:00 · 118 · VALIDADA. README, manuais por função, documentação técnica e 17 tutoriais; tutoriais 7 a 17 repetidos pela tela; cópia limpa compilada sem rede e banco vazio migrado. Integração na main é o passo seguinte.

2026-12-25T11:41:06-03:00 · 118 · INTEGRADA. main avançou de b1258c0 para 5a2bb7e, sem força e sem implantação, conferida no servidor. Relatório final atualizado.

2026-12-25T14:39:06-03:00 · Ciclo 7 planejado. Prompts 31–118 auditados e retirados de temp; novos prompts 119–142 em temp/forgeia-ciclo-7, por fase. Nenhuma etapa executada. Próxima etapa 119.

2026-12-25T15:19:52-03:00 · 119 · VALIDADA. Cópias de simulação e homologação restauradas com inventário igual; falhas anteriores listadas com causa; inventários de acoplamento e telas; decisões e ADRs do ciclo 7. Próxima etapa 120.

2026-12-25T15:59:37-03:00 · 120 · VALIDADA. Pessoas, funções e fábricas no banco, com RLS por fábrica ativa; hashes antigos iguais; cópia nova e anterior restauradas; regressão sem falha nova. Próxima etapa 121.

2026-12-25T16:33:19-03:00 · 121 · VALIDADA. Homologação e produção novas sem nenhum registro; up mantém e up --zerar copia, testa e recria; exemplos só na simulação; regressão sem falha nova. Próxima etapa 122.

2026-12-25T17:22:36-03:00 · 122 · VALIDADA. Essenciais nos três ambientes, com disponibilidade em uma tabela só; Analista conclui citando fonte e demais especialidades aguardam com motivo; ensaio recusado fora da simulação; regressão sem falha nova. Fase 1 concluída. Próxima etapa 123, fase 2, em sessão nova.

2026-12-25T18:36:31-03:00 · 123 · VALIDADA. Convite de uso único cria o dono; senha só em resumo; ticket e semente de acesso saíram; regressão sem falha nova. Próxima etapa 124.

2026-12-25T18:53:07-03:00 · 124 · VALIDADA. Entrada por login ou e-mail, sessão persistente com inatividade e prazo, espera por tentativa, troca de senha, Minha conta e recuperação do dono pelo terminal. Testes de instância, sessão, telas representativas e cópia com restauração passaram. Pendência: segundo fator e login corporativo.

2026-12-25T20:45:30-03:00 · 125 · VALIDADA. Perfis com alcance e uma matriz única de permissões. 11.964 combinações de perfil e operação conferidas; setor A não vê o setor B; 46 suítes de serviço, telas afetadas e cópia com 37 tabelas restaurada. Registro em docs/ciclo-7/etapa-125.md.

2026-12-25T22:06:58-03:00 · 126 · VALIDADA. Cadastro, ficha, suspensão com substituto, senha provisória e uso por pessoa. 509 usuários em 21 páginas, consulta em 0,021 s; regressão da fase 2 com 77 suítes, 62 telas, instâncias descartáveis e cópia de 40 tabelas restaurada. Registro em docs/ciclo-7/etapa-126.md.

2026-12-26T04:56:48-03:00 · 127 · VALIDADA. Endereço por tela, menu por categoria, busca, status e carga sob demanda. JavaScript inicial de 1.310.705 para 273.490 bytes; 103 telas em sete tamanhos sem rolagem lateral; 1.819 aberturas de menu aceitas pelo servidor. Registro em docs/ciclo-7/etapa-127.md.

2026-12-26T06:12:00-03:00 · 128 · VALIDADA. Lista, ficha e formulário comuns, com página, busca, filtro e ordem no servidor. Provados em Usuários, Estrutura e Demandas com 5.000 registros: pior página em 0,091 s e pior corte em 0,803 s; conflito entre duas pessoas sem perder texto; 59 roteiros antigos de tela aprovados. Registro em docs/ciclo-7/etapa-128.md.

2026-12-26T06:57:00-03:00 · 129 · VALIDADA. Menu por categoria, um destino por módulo e busca por tarefa: 105 partes em 48 telas, nenhuma repetida; 24 de 24 tarefas achadas. A regressão achou um defeito de carga (lista pesada bloqueava as outras telas), corrigido: listas dividem a trava. Roteiros de tela e 35 suítes de serviço aprovados. Registro em docs/ciclo-7/etapa-129.md.
2026-12-26T08:03:00-03:00 · 130 · VALIDADA. Roteiro de implantação calculado dos registros, mapa único de dependências usado por tela e API, prontidão com atalho e três modelos prontos. Do convite à primeira demanda só pelos atalhos, em instância vazia. Agentes, Processos e Regras no padrão de cadastro. Agente agora exige orquestrador, e demanda exige processo ativo. Regressão completa. Registro em docs/ciclo-7/etapa-130.md.
2026-12-26T11:41:00-03:00 · 131 · VALIDADA. As 109 telas e abas no padrão comum, com ajuda em cinco partes e nenhuma lista sem limite (34 rotas e 90 módulos medidos). Visão geral calculada no servidor. 1.023 operações da base conferidas, nenhuma perdida. Todas as telas aprovadas em cinco larguras, teclado e dois temas, com base cheia e vazia. Regressão completa da fase 3. Registro em docs/ciclo-7/etapa-131.md.
2026-12-26T20:05:11-03:00 · 132 · VALIDADA. Fábricas com ficha, fuso e situação; escritórios e setores com responsável gravado pela chave, substituto e horário; férias que passam e devolvem as responsabilidades; inativar com destino obrigatório. Duas fábricas, três escritórios e cinco setores criados pela tela em instância vazia; cópia de 41 tabelas restaurada. Registro em docs/ciclo-7/etapa-132.md.
2026-12-26T21:33:00-03:00 · 134 · VALIDADA. Bases, Memória, Habilidades e Ferramentas em uma tela cada, com autor fixo e responsável escolhido. Ligação única entre base e agente, setor ou processo, aprovada por outra pessoa; tirar o acesso vale na próxima atividade. Leitura de arquivos corrige inclinação e gera PDF pesquisável. Do documento à citação em instância vazia; tutoriais 7 a 17 refeitos na tela. Registro em docs/ciclo-7/etapa-134.md.
2026-12-26T23:02:31-03:00 · 133 · VALIDADA. Agente cadastrado em sete passos, do rascunho ao ativo, com código próprio: dois agentes de mesmo nome não se confundem. Profissão separada do tipo de execução, chefia com organograma, versão do cadastro por trabalho e exercício antes de ativar. Sem setor, chefia ou responsável com acesso, não ativa e a tela diz o que falta. Os 39 agentes de exemplo mantiveram identificador e histórico. Registro em docs/ciclo-7/etapa-133.md.
2026-12-26T23:57:05-03:00 · 135 · VALIDADA. Editor visual com modo Markdown sobre o mesmo texto, em documentos, agentes, habilidades, perfis, prompts, memória, artigos e comentários. 274 textos abrem idênticos e mantêm o sentido depois de editados. Colagem do Word, do Google Docs e da web é limpa; script, moldura e imagem de fora não entram. Conflito mostra os dois textos lado a lado. Componente Milkdown 7.27.0, MIT, com hash. Registro em docs/ciclo-7/etapa-135.md.
2026-12-27T01:57:15-03:00 · 136 · BLOQUEADA na autorização de pacotes, sem commit. React: sintaxe, regras, testes, pacote, acessibilidade e capturas rodam isolados; faltam os tipos. React Native: sintaxe e regras; faltam tipos, testes e pacote das duas plataformas. Nenhuma revisão pode ser aprovada até lá, e a tela diz o motivo. Regressão da fase 4 aprovada. Lista em docs/ciclo-7/pacotes-136.md e registro em docs/ciclo-7/etapa-136.md.
2026-12-27T06:25:23-03:00 · 136 · VALIDADA. Pacotes autorizados pelo usuário, travados por SHA-512 e usados só na imagem isolada. React e React Native passam em tipos, regras, testes e pacote de JavaScript, sem rede; o aplicativo gera o pacote de Android e de iOS. Tipo errado, teste quebrado e segredo reprovam. Uma demanda de cada tipo foi do pedido à revisão humana sem resultado ensaiado. Instalador e lojas seguem pendentes de SDK, aparelho e conta. Registro em docs/ciclo-7/etapa-136.md.
2026-12-27T10:20:55-03:00 · 137 · VALIDADA. Demandas, execuções, planos, tarefas e delegações em uma lista só, com situação comum, motivo, prazo, avisos internos e decisão gravada pela origem. 5.225 atividades listadas em 0,12 s. Cancelar com o executor parado não gera entrega. Cópia e restauração iguais nas 43 comparações. Registro em docs/ciclo-7/etapa-137.md.
2026-12-27T10:57:53-03:00 · 138 · VALIDADA. Todo arquivo produzido em uma lista só, visto na plataforma, baixado em trechos com permissão conferida, decidido por versão e hash, com pedido de ajuste ao agente e trilha. Extensão trocada, macro, SVG com script e compactado exagerado não oferecem risco. Cópia e restauração iguais nas 47 comparações. Registro em docs/ciclo-7/etapa-138.md.
2026-12-27T11:53:02-03:00 · 139 · VALIDADA. Cada fase do trabalho de um agente vira um fato gravado na mesma transação, sem conteúdo nem segredo. O monitor mostra situação, números com a conta à vista, passo a passo, erros, repetições, qualidade, comparação e registros. 10.000 execuções com 70.000 fatos listadas em até 0,56 s. Cópia e restauração iguais nas 48 comparações. Registro em docs/ciclo-7/etapa-139.md.
2026-12-27T13:06:38-03:00 · 140 · VALIDADA. O escritório anima só o que está gravado: ensaio com 46 fatos e 15 trajetos iguais ao registro, quinze situações com origem, linha do tempo em texto, reprodução e retomada sem pular nem repetir. 100 agentes a 60 quadros por segundo em navegador sem janela. Queda da API no meio de uma resposta não derruba mais o servidor web. Registro em docs/ciclo-7/etapa-140.md.
2026-12-28T03:07:26-03:00 · 141 · VALIDADA. Rodada única em b32418b com imagens do mesmo commit: do convite à entrega em homologação e produção descartáveis, falhas, volume, recuperação e atualização da versão anterior, mais 71 testes de serviço e 67 de tela na simulação. Dos 27 pedidos, 25 atendidos e 2 parciais (12 e 25). Localização não testada com pessoas. Homologação do usuário idêntica antes e depois. Registro em docs/ciclo-7/etapa-141.md.
2026-12-28T04:05:26-03:00 · 142 · VALIDADA. README, instalação, especificações, guias por papel e por tela, tutoriais e referência gerada; histórico guardado em docs/historico. Manual seguido como escrito na simulação, na homologação descartável (manter e zerar) e na produção descartável. Com os textos novos na imagem, 71 testes de serviço e 67 de tela aprovados. O pedido 26, pendente na matriz da 141, fecha aqui: 25 atendidos e 2 parciais (12 e 25). devkit68 continua falhando, como antes do ciclo. Homologação do usuário não atualizada. Registro em docs/historico/ciclo-7/etapa-142.md.
2026-12-29T01:15:06-03:00 · Ciclo 8 planejado. Prompts 119–142 auditados e retirados de temp; novos prompts 143–171 em temp/forgeia-ciclo-8, em seis fases, com decisões do usuário no mestre. Nenhuma etapa executada. Próxima etapa 143.
2026-12-29T02:00:00-03:00 · 143 · VALIDADA. Sete decisões do Ciclo 8 em decisoes.md e regras do AGENTS.md alinhadas. Mapa dos 23 pedidos e inventário gerado, igual em duas rodadas. Lista de 10 pacotes para o usuário decidir; nenhum instalado. Cópia da simulação restaurada com 48 comparações iguais. Linha de base: 67 telas e 70 de 71 serviços; devkit68 continua com a falha antiga. Nada mudou no produto nem na homologação do usuário. Registro em docs/ciclo-8/etapa-143.md.
2026-12-29T03:30:00-03:00 · 144 · VALIDADA. Configuração por escopo em oito níveis, com origem e valor fixado, usada por autonomia, gasto, modelo, ferramenta, persona e classe de dado. Setores separados no banco, com compartilhamento por pedido e prazo. Vinte fábricas a uma gravação por segundo: 22,9 ms contra 31,2 ms de uma só; sem pausa, passa do dobro por falta de processador. Esquema 0028. Registro em docs/ciclo-8/etapa-144.md.
2026-12-29T03:35:00-03:00 · 145 · VALIDADA. Serviço de saída, único com internet, guarda a chave mestra e só envia ao destino cadastrado. Chave de teste não encontrada em 13 lugares; a cópia leva só o valor cifrado. Nenhum provedor chamado. Fase 1 fechada: 67 telas aprovadas (duas após ajuste do teste) e serviços sem regressão; memoria141 falha por capacidade, igual com o código anterior; devkit68 continua com a falha antiga. Homologação do usuário não atualizada; faltam a decisão da lista de pacotes e a fase 2. Registro em docs/ciclo-8/etapa-145.md e fase-1.md.
2026-12-29T06:46:55-03:00 · 146 · VALIDADA. Oito dos dez pacotes aprovados instalados, com hash e licença conferidos; peças adaptadas do TailGrids livre sobre a paleta existente. Construção sem rede e repetida. JS inicial de 308.367 para 350.603 bytes. 63 de 67 telas na primeira rodada; as quatro restantes corrigidas e aprovadas. Homologação do usuário não atualizada. Registro em docs/ciclo-8/etapa-146.md.
2026-12-29T07:09:18-03:00 · 147 · VALIDADA. Casca com fábrica, favoritos e recentes; coleção em grade ou lista; registro com resumo; arquivos em pastas por setor, equipe e demanda; início com quatro números e a origem de cada um. Três leituras novas no servidor, sem migração. 68 telas aprovadas; 5.000 registros sem nova consulta ao trocar a forma de ver; vazamento do nome de setor corrigido. Desenho próprio confirmado por outra sessão. Homologação do usuário não atualizada. Registro em docs/ciclo-8/etapa-147.md.

2026-12-29T07:21:49-03:00 · 148 · EM ANDAMENTO, interrompida pelo usuário para continuar em outro dispositivo. Correção de quebra e faixas por tamanho escritas; últimos ajustes não medidos e tela148 não executado. Branch forgeia/ciclo-8-143-171 enviada ao repositório por pedido do usuário; main não alterada. Ponto de retomada em docs/ciclo-8/etapa-148.md.
2026-12-29T12:13:09-03:00 · 148 · VALIDADA. 117 telas e 78 abas de registro sem palavra partida, corte nem rolagem lateral em sete larguras; o teste acusa o defeito plantado. Demanda, decisão e arquivo a 390 px por toque e por teclado. Relógio, celular e TV só por emulação. Raiz e máquina virtual novas neste Mac, por decisão do usuário. Registro em docs/ciclo-8/etapa-148.md.
2026-12-29T12:13:09-03:00 · 149 · VALIDADA. Formulário longo em passos, com resumo e rascunho; nenhum estilo sem uso; 819 capturas; inventário sem ausência; abertura das dez telas sem piora que se repita. Fase 2 fechada: 71 telas aprovadas e serviços sem regressão; `devkit68` passou em base nova. Nada enviado ao servidor. Registro em docs/ciclo-8/etapa-149.md e docs/ciclo-8/fase-2.md.
2026-12-29T14:58:11-03:00 · 150 · VALIDADA. Onze provedores em ficha de dados; conexão única com chave, termos, teto, alcance e modelos; migração 0030 com os registros antigos. Provado contra o servidor de contrato, sem chave real, sem gasto e sem serviço real. Regressão de serviço e de tela aprovada; cópia e restauração conferidas. Registro em docs/ciclo-8/etapa-150.md.
2026-12-29T15:04:41-03:00 · 151 · VALIDADA. Um contrato de conversa para dez provedores de texto e o simulador, com ferramentas, formato, resposta em partes, cancelamento, repetição e teto. Bancada na tela da conexão. Provado contra o servidor de contrato; não testado com o serviço real. Roteiro de teste real no manual. Registro em docs/ciclo-8/etapa-151.md.
2026-12-29T15:38:11-03:00 · 152 · VALIDADA. Ollama, LM Studio e llama.cpp com o contrato dos provedores; memória medida, licença conferida e Sensível só neste Mac; trabalho espera o servidor e volta sozinho. Três defeitos de formulário da 150 corrigidos. Provado com servidores imitados; não testado com modelo real. Registro em docs/ciclo-8/etapa-152.md.
2026-12-29T15:56:27-03:00 · 153 · VALIDADA. Ponte pessoal com o Claude Code oficial, só para quem a abre, desligada por padrão; Codex sem ponte, pelos termos. Provada com programa falso; não testada com o programa real. Registro em docs/ciclo-8/etapa-153.md.
2026-12-29T16:50:10-03:00 · 154 · VALIDADA. Agentes trabalham com o modelo configurado, num laço só, com passos gravados, limites por trabalho, reserva de modelo e vagas por fábrica, setor e provedor. Queda do worker não repete chamada. Cinquenta e quatro comparações na restauração. Provado com servidor de contrato; não testado com o serviço real. Registro em docs/ciclo-8/etapa-154.md.
2026-12-29T17:41:00-03:00 · 155 · VALIDADA. Imagem, vídeo e áudio pelo provedor configurado, com produção completa do roteiro à revisão de marca. Pedido que pode ter sido cobrado não se repete sozinho. Provado com servidor de contrato e Simulador; não testado com o serviço real. Registro em docs/ciclo-8/etapa-155.md.
2026-12-29T19:25:00-03:00 · 156 · VALIDADA. Agentes com origem do texto marcada, dado pessoal por marcador, entrega conferida e provedor em pausa quando falha. Trinta e seis ataques obedecidos por um modelo de ensaio, nenhum com efeito. Revisão independente da fase corrigida. Provado com servidor de contrato e Simulador; não testado com o serviço real. Registro em docs/ciclo-8/etapa-156.md. Fase 3 fechada em docs/ciclo-8/fase-3.md.
2026-12-29T22:08:55-03:00 · 157 · VALIDADA. Agente por papel, objetivo e história, com ajustes, instrução visível e equipe em YAML de ida e volta; projeto CrewAI traduzido sem executar. Provado com servidor de contrato e Simulador; não testado com o serviço real. Registro em docs/ciclo-8/etapa-157.md.
2026-12-29T22:45:02-03:00 · 158 · VALIDADA. Registro único de ferramentas, com sete conferências por chamada, limite por argumento, aprovação de uma chamada só, ferramenta própria revisada e código em contêiner sem rede. Provado com servidor de contrato e Simulador; não testado com o serviço real. Registro em docs/ciclo-8/etapa-158.md.
2026-12-29T23:38:03-03:00 · 159 · VALIDADA. Tarefas de equipe com saída esperada conferida por regra, esquema, agente ou pessoa; correção com limite, tarefas ao mesmo tempo e espera por pessoa que sobrevive a reinício. Provado com servidor de contrato e Simulador; não testado com o serviço real. Registro em docs/ciclo-8/etapa-159.md.
2026-12-30T00:24:54-03:00 · 160 · VALIDADA. Equipes com teste antes do uso, em sequência ou com gerente, começadas por tela, demanda, lote ou API, com custo e prazo à vista e repetição a partir de uma tarefa. Provado com servidor de contrato e Simulador; não testado com o serviço real nem com pessoas. Registro em docs/ciclo-8/etapa-160.md.
2026-12-30T01:16:59-03:00 · 161 · VALIDADA. Memória por agente, equipe, setor ou fábrica, com origem, prazo, correção e esquecimento; bases com busca por palavras e por significado. Banco com pgvector 0.8.7 e migração 0033, com subida, cópia e restauração provadas. Provado com servidor de contrato e Simulador; qualidade da busca com modelo real não medida. Registro em docs/ciclo-8/etapa-161.md.
2026-12-30T04:40:40-03:00 · 162 · VALIDADA. Dez kits de trabalho com equipe, habilidades, tarefas e um caso cada: instalar, preparar, avaliar, ativar, atualizar, remover, exportar e importar. Vinte e quatro achados da revisão independente da fase 4 corrigidos. Provado com servidor de contrato e Simulador; não testado com o serviço real, e a qualidade dos kits não foi medida. Registro em docs/ciclo-8/etapa-162.md e fechamento em docs/ciclo-8/fase-4.md.
2026-12-30T07:09:52-03:00 · 163 · VALIDADA. Fluxos com estado, rotas, divisão, junção, equipe, ferramenta, espera, aprovação presa ao conteúdo, compensação e história, por desenho, lista ou arquivo. Migração 0034, com cópia e restauração provadas. Parada de todos os serviços em cada ponto sem repetir efeito, em homologação e produção descartáveis. Provado com servidor de contrato e Simulador; não testado com o serviço real nem com pessoas. Registro em docs/ciclo-8/etapa-163.md.
2026-12-30T08:50:00-03:00 · 164 · VALIDADA. Sete padrões de colaboração, recados, debate com decisão de pessoa, fila com prazo e prioridade, lote com desconto e dois executores. Cem partidas de cinco fábricas sem perda nem repetição, com um executor morto no meio. Telas mais lentas durante a carga, com a medida registrada. Migração 0035, com cópia e restauração provadas. Provado com servidor de contrato e Simulador; não testado com o serviço real. Registro em docs/ciclo-8/etapa-164.md.
2026-12-30T09:55:17-03:00 · 165 · VALIDADA. Agentes ligados a APIs, PostgreSQL e servidores MCP, provados contra servidores de contrato, sem serviço real. Registro em docs/ciclo-8/etapa-165.md.
2026-12-30T11:41:31-03:00 · 166 · VALIDADA. E-mail, Slack e navegador para os agentes, sempre com aprovação de pessoa antes de enviar. Migração 0037, com cópia e restauração provadas. Provado contra servidores de contrato; não testado com conta real. Registro em docs/ciclo-8/etapa-166.md.
2026-12-30T17:24:00-03:00 · 167 · VALIDADA. A demanda passa por setores: equipe faz, outro agente confere e uma pessoa decide, com devolução e recusa de passagem. Vinte e quatro achados de duas revisões independentes corrigidos. Migrações 0038 e 0039, com cópia e restauração provadas. Provado com servidor de contrato e Simulador; não testado com modelo real, conta real nem pessoas. Fase 5 fechada em docs/ciclo-8/fase-5.md. Registro em docs/ciclo-8/etapa-167.md.
2026-12-30T19:17:45-03:00 · documentação · README, instalação, especificações e índice dos manuais atualizados até a etapa 167; cinco tutoriais novos, conferidos contra os nomes de tela e ainda não percorridos. `docs118` e `guarda142` passaram. Adianta parte da etapa 170, que continua aberta. Integração antecipada na `main` autorizada pelo usuário, antes do ensaio e da auditoria; exceção em docs/decisoes.md.
2026-12-30T20:25:35-03:00 · pendências da fase 5 · VALIDADA. A fila entrega a demanda só a agente do setor dela; sem agente da função ali, vale a fábrica inteira. Prova nova `fila167`, que falha com a regra desligada. `tela36`, `tela131`, `tela132`, `tela138` e `tela141` passaram, com as suítes ligadas à fila. Corrigidos três defeitos na exportação de configurações e o aviso que abria "Agente não encontrado". Tutoriais primeira-equipe e primeiro-fluxo percorridos na simulação por agente, com o texto corrigido; nenhuma pessoa os seguiu. Nada enviado ao servidor. Registro em docs/ciclo-8/fase-5.md, seção 6.
2026-12-30T21:58:48-03:00 · pendências da fase 5, segunda parte · VALIDADA. Corrigidos a lista de atividades que respondia "ocupada" depois de carga grande e o aviso de mudança não gravada que aparecia sem mudança no fluxo. As provas `atividades137` e `tela163` passaram a cobrir os dois casos. `tela131`, `tela132`, `tela137`, `arquivos138`, `fila167` e três suítes de fluxos passaram com o código final. `tela132` falhou uma vez sob carga, sem motivo registrado. Avanço da `main` local e do servidor pedido pelo usuário; exceção em docs/decisoes.md. Registro em docs/ciclo-8/fase-5.md, seção 6.
2026-12-31T08:32:05-03:00 · pendências da fase 5, terceira parte · VALIDADA. A leitura espera até 8 s por uma gravação lenta, em vez de responder "ocupada" aos 3 s, e a cópia de eventos não depende mais das estatísticas do banco. As provas dos dois casos falharam com o código antigo. Corrigidas as provas `monitor139` e `equipes160_sim`. As telas e as suítes da fase 5 ligadas à fila passaram com o código final. O disco da máquina virtual às vezes para por cerca de 5 s, sem causa investigada. Avanço da `main` local e do servidor pedido pelo usuário; exceção em docs/decisoes.md. Registro em docs/ciclo-8/fase-5.md, seção 6.
2026-12-31T14:40:43-03:00 · ambiente · Pedido do usuário: o laboratório passa a rodar em qualquer pasta e computador. `env.sh` descobre a raiz e o local da máquina virtual; `sh dispositivo` confere o computador e mostra o que falta, sem alterar nada. Homologação, produção e demais manuais atualizados; decisão em docs/decisoes.md. `tests/dispositivo.sh`, `docs118` e `guarda142` passaram. Pendente: subir a homologação neste Mac, porque a máquina virtual está travada e as imagens web e do banco não foram construídas; repetir a conferência no outro computador; AGENTS.md ainda cita a raiz antiga. Comandos de recuperação incluídos nos guias de homologação e produção, ainda não executados neste Mac. Avanço da `main` local e do servidor pedido pelo usuário; exceção em docs/decisoes.md.
2026-12-31T14:51:14-03:00 · ambiente · AGENTS.md sem caminho fixo, a pedido do usuário: a raiz é a pasta do projeto em qualquer computador. Resolve a pendência do registro anterior. Avanço da `main` local e do servidor pedido pelo usuário; exceção em docs/decisoes.md.
2026-12-31T15:32:01-03:00 · ambiente · A homologação não subiu neste Mac porque o disco de 30 GB da máquina virtual encheu (`postmaster.pid: No space left on device`). `start-vm` passa a 60 GB e aceita tamanho maior; `lab32 build` e `up` param antes de alterar serviços quando falta espaço; `dispositivo` mostra o espaço; guias sem o texto `CAMINHO` nos comandos e com as mensagens vistas. Aumento provado em máquina descartável, de 5 para 9 GB, com o dado mantido. `tests/dispositivo.sh`, `docs118` e `guarda142` passaram. Pendente: o usuário desligar e ligar a máquina virtual, copiar os dados e subir a homologação. Avanço da `main` pedido pelo usuário; exceção em docs/decisoes.md.
