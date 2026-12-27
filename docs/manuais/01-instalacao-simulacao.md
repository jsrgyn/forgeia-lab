# 01 · Instalação e simulação

## Para quem é

Para quem vai instalar o ForgeIA Lab pela primeira vez num Mac e quer usar o perfil **simulação** (`simulation`), em http://127.0.0.1:4232, com pessoas fictícias selecionáveis e sem senha. Não é preciso conhecer a plataforma. Homologação e produção têm manuais próprios: [Homologação](02-homologacao.md) e [Produção](03-producao.md).

## Pré-requisitos

| Item | Detalhe | Fonte |
|---|---|---|
| Computador | macOS arm64 (único caminho executado) | [README](../../README.md#instalação-e-execução-macos-caminho-validado) |
| Raiz exata | `/Volumes/MyDisc/Projetos/forgeia-lab`. `env.sh` encerra com código 1 em qualquer outra pasta | `env.sh` |
| Ferramentas no host | Colima, Docker CLI, plugin `docker compose` 5.4.0, Python 3.12+, Node 22+ (só para testes de tela), Git, OpenSSL, curl | README, `profiles32.py` |
| VM | Colima perfil `forgeia-lab`: 2 CPU, 4 GiB, disco de 30 GiB, sem ssh-agent | `start-vm` |
| Rede | Só na primeira montagem (imagens base, pacotes e wheels). Depois o build roda com `--network none` | `prepare40`, `prepare43`, `lab32` |
| Disco livre | cerca de 10 GiB | README |

Instalação das ferramentas (uma vez, fora do laboratório):

```sh
brew install colima docker docker-compose python node git
```

## Perfil e permissão necessários

- No host: o usuário dono da pasta do laboratório. Nenhuma ação privilegiada (sudo) é necessária.
- No portal de simulação: qualquer pessoa fictícia do seletor. Ana administra Aurora; Bia administra Boreal.

| Organização | Autoria | Produto | Engenharia | QA | Operações |
|---|---|---|---|---|---|
| Aurora | Lia | Ana | Rui | Carla | Davi |
| Boreal | Eva | Bia | Bruno | Ivo | Teo |

## Caminho exato

Todos os comandos rodam **na raiz**. Os scripts carregam `env.sh` (HOME, DOCKER_CONFIG e COLIMA_HOME exclusivos em `.l/` e `.local/`) e `engine.sh` (contexto `colima-forgeia-lab`).

| Comando | Onde está | O que faz |
|---|---|---|
| `sh prepare` | `prepare` | cria `.l/`, `.local/`, segredos `admin` e `app` da pilha base e copia `init.sql` |
| `sh start-vm` | `start-vm` | inicia a VM exclusiva `forgeia-lab` |
| `sh prepare43` | `prepare43` (chama `prepare40`) | baixa wheels fixados por hash para `.local/deps40` e `.local/deps43` |
| `./lab up` / `./lab stop` | `lab` | primeiro build com rede (popula o cache) e pilha base em 127.0.0.1:4173 |
| `sh lab32 build` | `lab32` | build offline; grava IDs em `.local/share/33/python.id` e `web.id` |
| `sh lab32 prepare\|validate\|up\|health\|portal\|stop` | `lab32` → `profiles32.py` | operação por perfil |

## Campos e variáveis obrigatórios

| Variável | Valor na simulação | Significado |
|---|---|---|
| `FORGEIA_ENV` | `simulation` | único valor que você define. Escolhe porta 4232, projeto Compose `forgeia33-simulation` e pasta `.local/share/33/simulation` |
| demais `FORGEIA_*` | **não definir** | `profiles32.py` deriva `FORGEIA_PORT`, `FORGEIA_TARGET`, `FORGEIA_NETWORK`, `FORGEIA_ENSAIO` e `FORGEIA_SIMULATION=local`. Qualquer outra variável `FORGEIA_` ou `DEBUG` no terminal gera `Configuração ambígua` |

Arquivos criados por `sh lab32 prepare` em `.local/share/33/simulation/` (somente nomes; nunca abra nem copie entre perfis): `target`, `app`, `admin`, `factory_master`, `library_Aurora`, `library_Boreal`, `init.sql`. No primeiro `up` surgem `export_key`, `export_pub`, `recovery/` e `data48/`.

## Exemplo fictício preenchido

Terminal 1 (pilha) e terminal 2 (ponte do portal), ambos na raiz:

```sh
export FORGEIA_ENV=simulation
```

Depois de abrir o portal, escolha **Ana · Aurora · Produto / Autora do catálogo** no seletor **SIMULAÇÃO · PERFIL LOCAL**.

## Passo a passo

1. Confirme a raiz: `cd /Volumes/MyDisc/Projetos/forgeia-lab && pwd`.
2. Primeira vez no host: `sh prepare`. Em cópia que já tem `.local/share/admin` e `app`, ele só confere; se faltarem, pare e recupere os originais ([recuperação](../recuperacao.md)).
3. Suba a VM: `sh start-vm`.
4. Confira o motor exclusivo: `(. ./engine.sh && docker context show)` deve mostrar `colima-forgeia-lab`. Se aparecer `Socket exclusivo indisponível`, volte ao passo 3.
5. Baixe os wheels fixados (rede): `sh prepare43`. Deve terminar com `OK` na conferência do hash do graphql-core.
6. Primeiro build com rede e pilha base: `./lab up`, depois `./lab stop`. Isso só popula o cache de camadas; a pilha base (porta 4173) não é usada neste manual.
7. Build offline das imagens dos perfis: `sh lab32 build`. Imagens idênticas servirão aos três perfis.
8. No terminal 1: `export FORGEIA_ENV=simulation` e, **somente na primeira vez deste perfil**, `sh lab32 prepare`. Uma segunda execução falha porque a pasta já existe (proteção contra sobrescrita).
9. Ainda no terminal 1: `sh lab32 validate && sh lab32 up && sh lab32 health`. O `up` aplica migrações (`alembic upgrade head`), carrega os dados de exemplo (só a simulação os recebe) e espera até 120 s pelos serviços.
10. No terminal 2: `export FORGEIA_ENV=simulation` e `sh lab32 portal`. Deixe em primeiro plano; é a ponte para 127.0.0.1:4232.
11. Abra http://127.0.0.1:4232. Confira a faixa azul **Simulação · dados de exemplo · http://127.0.0.1:4232** no topo.
12. Login inicial: no seletor **SIMULAÇÃO · PERFIL LOCAL** escolha Ana. Não há senha. A sessão dura uma hora em memória e é perdida ao reiniciar a API.

## Salvar e ativar

Não há botão de “ativar” a instalação. O estado fica salvo assim:

| O quê | Onde | Persistência |
|---|---|---|
| Banco PostgreSQL 17 | volume `forgeia33-simulation_pgdata` | sobrevive a `stop` e `up` |
| Chaves e destino do perfil | `.local/share/33/simulation/` | arquivos locais fora do Git |
| IDs das imagens | `.local/share/33/python.id`, `web.id` | até o próximo `sh lab32 build` |
| Fonte sintética de dados (etapa 48) | serviço `data48` em `tmpfs` | recriada a cada subida |

Serviços do projeto: `db`, `migrate` (termina com código 0), `api`, `worker`, `web` e `data48`, numa rede interna `10.238.32.0/24` sem saída para a internet. Só o `web` é alcançado, e apenas via ponte em 127.0.0.1.

## Como verificar o resultado

```sh
export FORGEIA_ENV=simulation
sh lab32 health          # lista os serviços; esperado: saudáveis, migrate encerrado com 0
curl --noproxy '*' -fsS http://127.0.0.1:4232/api/health
# {"status":"ok"}
curl --noproxy '*' -fsS http://127.0.0.1:4232/api/readiness
```

Conferência visual: faixa **Simulação**, seletor de perfis visível, Ana enxerga Aurora e não enxerga Boreal. Regressão opcional (com a ponte aberta): `(. ./engine.sh && python3 -B tests/profiles32.py)` — exige os três perfis com pontes abertas, ver [Homologação](02-homologacao.md).

## Reiniciar e parar sem perda

```sh
# parar: Ctrl+C no terminal 2 (ponte) e, no terminal 1
FORGEIA_ENV=simulation sh lab32 stop
# retomar
FORGEIA_ENV=simulation sh lab32 up && FORGEIA_ENV=simulation sh lab32 health
FORGEIA_ENV=simulation sh lab32 portal
```

`stop` apenas para os contêineres. **Nunca** use `docker compose down -v`, `docker volume rm` ou `sh lab32 prepare` de novo: isso perderia dados ou chaves. Após reiniciar o Mac, rode `sh start-vm` antes do `up`.

## Instância descartável para testes

Cria uma homologação ou produção **vazia**, com nome, porta, rede e volume próprios. Não toca nos três perfis.

```sh
sh instancia criar staging meuteste   # ou production
sh instancia listar
sh instancia portal meuteste          # terminal próprio; a porta aparece em listar
sh instancia subir meuteste           # aplica a versão compilada e mantém os dados
sh instancia remover meuteste         # apaga só o que tem o rótulo desta instância
```

O nome tem de 4 a 16 letras minúsculas ou números. A porta fica entre 4300 e 4399, só em 127.0.0.1. `remover` confere o rótulo de cada contêiner, volume e rede antes de apagar o primeiro. ⚠️ `remover` apaga também as cópias e as chaves dessa instância.

## Onde consultar logs

```sh
(. ./engine.sh
 docker logs forgeia33-simulation-migrate-1   # migrações e carga fictícia
 docker logs forgeia33-simulation-api-1       # auditoria: env= trace= login= status=
 docker logs forgeia33-simulation-worker-1
 docker logs forgeia33-simulation-web-1 | grep "proxy 502")
```

Os logs não contêm corpo de requisição nem segredos (auditoria por identificador aleatório, [etapa 33](../ciclo-3/etapa-33.md)).

## Erros comuns e correção

| Mensagem ou sintoma | Causa | Correção |
|---|---|---|
| Comando sai com código 1 sem mensagem | Fora da raiz exata | `cd /Volumes/MyDisc/Projetos/forgeia-lab` |
| `Socket exclusivo indisponível` | VM parada | `sh start-vm`; não recrie a VM |
| `Restaurar segredos originais antes de continuar` | `.local/share/admin` ou `app` ausente | recuperar a cópia original; não gerar outro sobre banco existente |
| `Informe FORGEIA_ENV e prepare, validate, …` | variável ausente ou ação inválida | `export FORGEIA_ENV=simulation` |
| `Opção não reconhecida` | argumento a mais no comando | `sh lab32 up` aceita só `--zerar`, e apenas em [homologação](02-homologacao.md#subir-mantendo-ou-subir-zerado) |
| `Configuração ambígua` | outra `FORGEIA_*` ou `DEBUG` no terminal | `unset` dessas variáveis ou abrir terminal novo |
| `FileExistsError` no `prepare` | perfil já preparado | não repetir; seguir com `validate` e `up` |
| `lab32 build` falha em `pip`/`npm` ou `COPY .local/deps4*` | cache vazio ou wheels ausentes | `sh prepare43` e `./lab up` com rede, depois repetir |
| Página não abre em 4232 | ponte não iniciada | `sh lab32 portal` em terminal próprio |
| `429` com `Retry-After: 60` | mais de 600 pedidos da mesma sessão, ou 30 convites e recuperações, em um minuto | aguardar 60 s |
| `readiness` 503 | banco parado ou worker sem batimento | ver [Operação contínua](15-operacao-continua.md) |

## Como desativar ou desfazer

- Desligar: `Ctrl+C` na ponte e `FORGEIA_ENV=simulation sh lab32 stop`. Dados preservados.
- Desfazer uma versão de software: ver “Atualização e retorno” em [Operação contínua](15-operacao-continua.md). Não há downgrade de dados.
- Remover o perfil não é coberto: o laboratório não apaga volumes nem chaves.

## Situação

| Item | Situação |
|---|---|
| `lab32 build/prepare/validate/up/health/portal/stop` na simulação | **Real e testado** no laboratório ([etapa 32](../ciclo-3/etapa-32.md), [33](../ciclo-3/etapa-33.md), [54](../ciclo-3/etapa-54.md): simulação APTO PARA ENSAIO) |
| Login por seletor sem senha | **Simulado** por desenho; sem autenticação real |
| Dados Aurora e Boreal | **Fictícios**. A carga fica em `apps/api/sementes` e se recusa a rodar fora da simulação |
| Compilar e migrar a partir de cópia limpa | **Testado** na [etapa 118](../evolucao-87-118/etapa-118.md): só arquivos do Git, sem rede, banco vazio até o esquema `0016` |
| Passos 2–7 em uma máquina nova, com os downloads | **Não testado** de ponta a ponta |
| Linux, WSL2 ou outra raiz | **Não testado**; scripts presos a esta raiz |
| Integrações externas | **Ausentes**; apenas contratos locais |

## Dependências adicionais do ciclo 4

Na raiz do laboratório, confira primeiro o destino pelo [início rápido](../../README.md). Para uma instalação nova, os pacotes públicos verificados e as imagens locais precisam estar disponíveis antes de compilar sem rede. Não execute preparação sobre uma pilha existente por rotina.

1. Confira as instruções de pacotes das etapas [63](../ciclo-4/etapa-63.md) e [64](../ciclo-4/etapa-64.md) para sh prepare63 e sh prepare64.
2. Prepare os serviços das etapas [66](../ciclo-4/etapa-66.md) e [67](../ciclo-4/etapa-67.md) com sh prepare66 e sh prepare67. Para fontes confira [69](../ciclo-4/etapa-69.md) e sh prepare69.
3. Siga o build do perfil local e verifique os oito serviços da simulação. Se faltar uma imagem ou um pacote, confira a etapa específica antes de tentar novamente. A preparação de uma VM vazia não foi repetida na revisão 80.
