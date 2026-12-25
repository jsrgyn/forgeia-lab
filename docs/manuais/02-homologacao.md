# 02 · Subir homologação (perfil staging)

## Para quem é

Para quem opera o laboratório e precisa de uma instância de **homologação** isolada, em https://127.0.0.1:4233, para validar uma versão antes da janela semanal. Diferenças em relação à simulação: TLS local, login apenas por **convite de uso único**, sessão de 15 minutos e destino de dados próprio. Leia antes [Instalação e simulação](01-instalacao-simulacao.md).

## Pré-requisitos

1. Passos 1–7 de [Instalação e simulação](01-instalacao-simulacao.md) concluídos: VM `forgeia-lab` ativa, `sh lab32 build` com `.local/share/33/python.id` e `web.id`.
2. Recomendado: simulação saudável e regressão passando antes ([etapa 33](../ciclo-3/etapa-33.md), passo 3).
3. OpenSSL e curl no host (`profiles32.py` gera o par TLS com `openssl req`).
4. Uma versão aprovada por QA para ensaiar ([decisões](../decisoes.md): só a versão aprovada por QA entra na janela semanal).

## Perfil e permissão necessários

| Papel | Quem (fictício) | Faz |
|---|---|---|
| Operações (host) | Davi | sobe a pilha, gera o primeiro convite no contêiner, para e recupera |
| Administração (portal) | Ana em Aurora, Bia em Boreal | gera convites para as demais pessoas em **Administração → Pessoas e acesso** |
| Autoria | Lia (Aurora) | cadastra a primeira demanda |
| Qualidade | Carla (Aurora) | registra evidência de QA e aprova como QA humano |

O responsável por subir não aprova a própria entrega: separação de funções de [decisões](../decisoes.md).

## Caminho exato

Raiz `/Volumes/MyDisc/Projetos/forgeia-lab`, comandos `sh lab32 …` com `FORGEIA_ENV=staging`. Portal: https://127.0.0.1:4233.

## Nomes isolados

| Recurso | Nome |
|---|---|
| Projeto Compose | `forgeia33-staging` |
| Contêineres | `forgeia33-staging-db-1`, `-migrate-1`, `-api-1`, `-worker-1`, `-web-1`, `-data48-1` |
| Rede interna | `forgeia33-staging_default`, `10.238.33.0/24`, sem saída externa |
| Volume do banco | `forgeia33-staging_pgdata` |
| Pasta do perfil | `.local/share/33/staging/` |
| Marcador de destino | tabela `forgeia_guard.destination` com o mesmo valor do arquivo `target` (formato `staging-<32 hex>`) |

API e worker recusam conexão se o marcador do banco divergir do `target` (`apps/api/environment32.py`, função `verify`).

## Variáveis e segredos por referência

| Variável | Quem define | Valor/forma |
|---|---|---|
| `FORGEIA_ENV` | você | `staging` |
| `FORGEIA_PORT` | `profiles32.py` | `4233` |
| `FORGEIA_TARGET` | `profiles32.py`, lido de `target` | `staging-` + 32 hex |
| `FORGEIA_NETWORK`, `FORGEIA_ENSAIO` | `profiles32.py` | `internal`, `ciclo` |
| `FORGEIA_SIMULATION` | `profiles32.py` | vazio (desliga o seletor de perfis) |
| `FORGEIA_DEBUG`, `FORGEIA_CALLBACK`, `DEBUG` | ninguém | qualquer valor é recusado |

Segredos entram como arquivos montados em `/run/secrets/` e nunca como variável: `app`, `admin`, `factory_master`, `library_*` (só em perfis criados antes da chave mestra), `export_key`, `trust_simulation`/`trust_staging`/`trust_production` (chaves públicas `export_pub` existentes), `tls_key`, `tls_cert`, `reader`, `local_cert`. Origem: `.local/share/33/staging/` (e `…/staging/tls-<versão>/` após rotação, apontada pelo arquivo `certificate`). Não abra, não copie entre perfis, não versione.

## Exemplo fictício preenchido

- Organização: Aurora. Administradora: Ana. Autora: Lia. QA: Carla. Operações: Davi.
- Primeira demanda: código `D05`, cadastrada por Lia.

## O que funciona em cada ambiente

| Módulos | Simulação | Homologação | Produção |
|---|---|---|---|
| Cadastros, pessoas, agentes, biblioteca, skills, conhecimento, memórias, coordenação, orquestração, fila, fábrica de software, qualidade, segurança, publicações, custos, relatórios e governança | Sim | Sim | Sim |
| Central de APIs e Google Workspace | Com contrato local | Só cadastro e revisão | Só cadastro e revisão |
| Documentos locais e ferramentas técnicas | Sim | Com o serviço no ar | Com o serviço no ar |
| E-mail e webhooks | Canal interceptado | Canal interceptado | Não |
| Interoperabilidade | Envia | Recebe | Não |
| Gateway de IA, revisão de texto, imagem, vídeo e áudio | Gerador simulado | Não | Não |
| Kits de área prontos, bancos de dados, analistas e BI, programação, Central MCP, Central de integrações, serviços e Git | Exemplo | Não | Não |

Um módulo fechado aparece no menu como **indisponível**. Ao abrir, ele mostra o motivo e o que falta para liberar. Falha provocada, relógio adiantado e outras operações de ensaio só existem na simulação.

Os serviços de documentos e de ferramentas são opcionais fora da simulação. Prepare as imagens com `sh prepare66` e `sh prepare67`, e rode `sh lab32 up`. Se faltar imagem ou memória, o ambiente sobe sem eles e o comando avisa.

### Quem responde como agente

| Motor | Onde | O que faz |
|---|---|---|
| Simulação | Só na simulação | Respostas de exemplo |
| Motor local por regras | Homologação e produção | Atende **Analista** e **Conhecimento**. Copia as regras aprovadas e cita as fontes. Não é um modelo de IA |
| Modelo conectado | Onde for autorizado e ligado | Nenhum está ligado hoje |

Nas outras especialidades o trabalho fica em **aguardando**, com o motivo na tela. Ele não gasta tentativa e não inventa resposta. Depois de conectar um provedor, use **retomar**.

## Subir mantendo ou subir zerado

A homologação nova nasce **vazia**: nenhuma fábrica, pessoa, agente ou demanda.

| Comando, com `FORGEIA_ENV=staging` | Efeito |
|---|---|
| `sh lab32 up` | Aplica a versão e as migrações e **mantém todos os cadastros** |
| `sh lab32 up --zerar` | ⚠️ Apaga a base da homologação e sobe outra, sem nenhum registro |

Como `--zerar` funciona:

1. Mostra o ambiente, o volume e quantas fábricas, usuários, agentes e demandas serão apagados.
2. Pede que você digite `ZERAR HOMOLOGACAO`. Qualquer outra resposta cancela.
3. Para o portal, faz a cópia, testa e restaura a cópia em separado. Se algo falhar, nada é apagado e o portal volta.
4. Apaga só o volume de dados da homologação e sobe a base nova.
5. Mostra a referência da cópia e o comando para recuperá-la.

Certificados, chaves de recuperação e cópias permanecem. As sessões antigas deixam de valer. Se o comando parar depois de apagar, repita-o: ele termina a criação. Até lá, `up`, `health` e `portal` avisam que a base não está pronta.

Exige terminal interativo. Produção e simulação recusam.

> **Antes de zerar:** a base nova não tem usuário e ainda não há tela para criar o primeiro. Uma homologação zerada hoje abre, mas ninguém entra. Para experimentar, use uma [instância descartável](01-instalacao-simulacao.md#instância-descartável-para-testes).

## Passo a passo

Os passos com Ana, Lia, Carla e Davi valem para uma homologação que já tinha as fábricas de exemplo. Numa base nova eles não existem.

1. Confirme a raiz e o motor:

   ```sh
   cd /Volumes/MyDisc/Projetos/forgeia-lab
   (. ./engine.sh && docker context show)   # colima-forgeia-lab
   ```

2. Terminal 1, só na primeira vez do perfil (cria pasta, `target`, chaves e par TLS de 7 dias):

   ```sh
   export FORGEIA_ENV=staging
   sh lab32 prepare
   ```

3. Validar, subir e conferir. O `up` aplica as migrações e não carrega exemplo:

   ```sh
   sh lab32 validate && sh lab32 up && sh lab32 health
   ```

4. Terminal 2, ponte em primeiro plano:

   ```sh
   export FORGEIA_ENV=staging
   sh lab32 portal
   ```

5. Validação de saúde com o certificado local (terminal 3, na raiz):

   ```sh
   export FORGEIA_ENV=staging
   d=.local/share/33/$FORGEIA_ENV
   if test -f "$d/certificate"; then d="$d/$(cat "$d/certificate")"; fi
   curl --noproxy '*' --cacert "$d/tls_cert" https://127.0.0.1:4233/api/readiness
   ```

   Esperado: `{"api":"ok","database":"ok","worker":"ok"}`. O certificado é de laboratório e não tem confiança pública; o navegador mostrará alerta.

6. Criação do administrador por convite (uma única vez por banco). No terminal 3:

   ```sh
   (. ./engine.sh && docker exec -it forgeia33-staging-api-1 python access.py Aurora)
   ```

   O comando imprime um convite `Ana.<código>` válido por 10 minutos e de uso único. **Não registre nem cole a saída em lugar nenhum.** Exige terminal interativo (`-t`); é recusado em production e na simulação. Uma segunda execução retorna `409 Administrador já inicializado`. Para Boreal use `Boreal` (gera convite de Bia).
7. Abra https://127.0.0.1:4233, confira a faixa **Homologação · https://127.0.0.1:4233**, cole o convite no campo **Convite local** e clique **Entrar**.
8. Convites das demais pessoas: como Ana, **Administração → Pessoas e acesso**, na linha de Lia ou Carla use **Gerar convite de uso único (10 min)**. Entregue o convite pessoalmente, fora do sistema.
9. Módulo fechado: como Ana, abra **Administração → Central de integrações**. A tela deve mostrar o motivo e o que falta, sem formulário. O conector de teste só existe na simulação.
10. Primeira demanda: entre como Lia (convite), **Minha fila → Nova demanda**, código `D05` (padrão `D` + 2 a 6 dígitos), confirme com motivo e evidência.
11. Evidência de QA por SHA (terminal 3):

    ```sh
    sh qa50 api v2     # imprime o caminho do JSON em .local/share/33/qa
    ```

    Como Carla, **Administração → QA e evidências**: salvar caso com requisito `D05` e Evidência obrigatória, **Importar resultado** (Runner isolado JSON), conferir **Liberação por SHA** e usar **Aprovar como QA humano** só com evidência completa ([etapa 50](../ciclo-3/etapa-50.md)).
12. Promoção de configuração vinda da simulação: **Administração → Portabilidade → Importar e comparar ZIP**, prévia, revisão humana e aprovação ([etapa 37](../ciclo-3/etapa-37.md)). Sem login, só por `sh transfer37` com chave de aprovador (ver [Produção](03-producao.md)).

## Salvar e ativar

Configurações são eventos no diário (`admin_log`) e são gravadas ao confirmar cada formulário. Conectores nascem desativados; importações entram inativas até revisão. Nada é ativado automaticamente.

## Como verificar o resultado

```sh
export FORGEIA_ENV=staging
sh lab32 health
(. ./engine.sh && docker inspect forgeia33-staging-api-1 --format '{{.Image}}'; cat .local/share/33/python.id)
```

Os dois IDs devem coincidir (mesma imagem da simulação). Com as três pontes abertas: `(. ./engine.sh && python3 -B tests/profiles32.py)` confere isolamento entre os três bancos.

## Onde consultar logs

```sh
(. ./engine.sh
 docker logs forgeia33-staging-migrate-1
 docker logs forgeia33-staging-api-1 2>&1 | grep 'env=staging'
 docker logs forgeia33-staging-web-1 2>&1 | grep 'proxy 502')
```

Histórico de ações: **Auditoria** em cada módulo de Administração.

## Erros comuns e correção

| Sintoma | Causa | Correção |
|---|---|---|
| `curl: (60)` | certificado antigo ou caminho errado | usar o bloco do passo 5, que segue o arquivo `certificate` |
| Tela sem seletor de pessoas | esperado em staging | usar **Convite local** |
| `403 Acesso negado` ao entrar | convite expirado (10 min), já usado ou pessoa bloqueada | gerar outro convite |
| `409 Administrador já inicializado` | bootstrap já feito | pedir a Ana um convite pelo portal |
| `access.py` termina com `Acesso negado` | sem terminal interativo (faltou `-it`) ou perfil não permitido | repetir com `docker exec -it` no perfil staging |
| `Opção não reconhecida` | argumento a mais, ou `--zerar` fora do `up` | usar só `sh lab32 up` ou `sh lab32 up --zerar` |
| `A zeragem deste perfil não terminou` | `--zerar` parou depois de apagar | repetir `sh lab32 up --zerar` |
| `Destino divergente` | banco não corresponde a `target` | parar; não reapontar volumes |
| Promoção com `IncompleteRead` | intermitência observada no ensaio 54 | repetir a operação idempotente; registrar |
| `429` | limite de login/POST | aguardar `Retry-After` (60 s) |

## Rollback e desativação

1. Parar a ponte (Ctrl+C) e `FORGEIA_ENV=staging sh lab32 stop`. Volume e chaves preservados.
2. Configuração promovida errada: **Portabilidade → Histórico de importações** e restaurar a versão anterior (acrescenta novo registro).
3. Conector: **Rotacionar e suspender** ou **Revogar**.
4. Software: voltar às imagens anteriores conforme [Operação contínua](15-operacao-continua.md). Sem downgrade de dados.
5. Renovar TLS antes de 7 dias: `sh lab32 rotate-tls && sh lab32 up`.

## Atualizar uma homologação que já existe

1. Copie antes de tudo. A cópia aceita bancos de versões anteriores.

   ```sh
   export FORGEIA_ENV=staging
   sh recovery38 init      # só na primeira vez do perfil
   sh recovery38 backup    # anote o campo ref
   sh recovery38 test REF
   ```

2. Pare a ponte. Rode `sh lab32 validate && sh lab32 up && sh lab32 health`. ⚠️ O `up` aplica as migrações.
3. Abra a ponte de novo e faça os testes de fumaça abaixo.

As migrações não voltam. O retorno de dados é pela cópia, com `sh recovery38 restore REF`, que cria um banco separado e sem rede para conferência.

## Massa, destinos e importação de configuração

| Item | Em homologação |
|---|---|
| Massa de dados | O `up` não carrega nada. Uma homologação antiga mantém Aurora e Boreal, que eram de exemplo. Crie registros inventados. `sh recovery38 sanitize REF` só funciona no perfil de simulação e não serve para limpar dado real. Nunca traga dado real para cá |
| Destinos de teste | Só a caixa de e-mail e os webhooks interceptados. Os servidores de contrato, o simulador do GLPI e o coletor de traces existem apenas na simulação |
| Configuração da simulação | Em **Portabilidade**, exporte na simulação e, em homologação, use **Importar e comparar ZIP** → **Prévia sem aplicação** → **Aprovar e registrar versão** |
| Conexões importadas | Chegam desligadas. Informe a referência de segredo deste ambiente e teste sem escrita |

## Testes de fumaça

Faça na ordem e anote o resultado. Uma falha encerra a janela.

| Nº | Teste | Esperado |
|---|---|---|
| 1 | `sh lab32 health` | Serviços saudáveis e `migrate` com saída 0 |
| 2 | Leitura de `/api/readiness` com o certificado | `api`, `database` e `worker` iguais a `ok` |
| 3 | Mesma imagem da simulação | Os dois IDs coincidem |
| 4 | Entrar com convite e tentar usar o mesmo de novo | Primeiro entra, segundo recebe 403 |
| 5 | Lia cria uma demanda; Eva, de Boreal, procura | Eva não encontra |
| 6 | Autora tenta aprovar a própria demanda | Recusado |
| 7 | **Governança e emergência** → **Ver alcance** | Mostra o que seria parado, sem parar |
| 8 | `sh recovery38 backup` e `test REF` | Cópia feita e arquivo truncado recusado |

## Aprovação da versão

Carla registra a decisão de qualidade para o SHA e o pacote exatos. Davi confere a janela, a cópia e o caminho de volta. Quem escreveu a versão não aprova. Só depois disso a mesma imagem pode ser candidata ao [guia de produção](03-producao.md).

Merge, entrega e implantação são decisões diferentes. O código estar na linha principal não autoriza esta subida.

## Situação

| Item | Situação |
|---|---|
| Subida, saúde, TLS, mesma imagem, rede interna, runtimes e promoção em staging | **Real e testado** ([etapa 33](../ciclo-3/etapa-33.md), [37](../ciclo-3/etapa-37.md), [54](../ciclo-3/etapa-54.md)) |
| Decisão de prontidão | **PENDENTE** ([etapa 54](../ciclo-3/etapa-54.md)) |
| Bootstrap por `access.py` no staging | **Não testado** neste ciclo (exercitado só em transação revertida na etapa 14; testes emitem convite direto) |
| Conector, primeira demanda e QA pela interface em staging | **Não testados** em staging (testados na simulação); `tests/qa50.sh` rodou com `FORGEIA_ENV=staging` |
| Identidade oficial com MFA | **Ausente**; depende de fornecedor |
| Integrações reais | **Simuladas** por contrato local |
| Recuperação no próprio perfil staging | **Testada** em 25/12/2026: cópia antes e depois de atualizar e restauração isolada ([etapa 117](../evolucao-87-118/etapa-117.md)) |
