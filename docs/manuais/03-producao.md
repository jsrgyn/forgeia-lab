# 03 · Subir produção

> **Aviso obrigatório.** Este manual descreve o procedimento do perfil `production` **como existe no laboratório**. Documentar não autoriza implantação. A decisão da [etapa 54](../ciclo-3/etapa-54.md) é **BLOQUEADO** para produção. O perfil só foi exercitado numa pilha local de ensaio (`forgeia33-production`, banco vazio, 127.0.0.1:4234) e em instâncias descartáveis sem rede (`tests/offline37.sh`). Não existe infraestrutura de produção real, domínio, provedor de identidade oficial nem dado real. No laboratório o login de produção é **recusado por desenho**.

## Para quem é

Para o operador autorizado de Operações (papel de Davi Mar em [decisões](../decisoes.md)) que precisa ensaiar ou auditar o perfil de produção. Este guia é independente: não pressupõe leitura dos outros, mas usa os mesmos scripts de [Instalação](01-instalacao-simulacao.md) e [Homologação](02-homologacao.md).

## Pré-requisitos

| Requisito | No laboratório | Para produção real |
|---|---|---|
| Autorização | checklist da etapa 54 **sem assinatura** de Ana, Bruno, Carla, Davi e Eva | as cinco assinaturas e versão aprovada por QA na janela semanal |
| Infraestrutura | VM Colima `forgeia-lab`, 2 CPU, 4 GiB, 1 nó, sem alta disponibilidade | **ausente**; README sugere 4 vCPU, 8 GiB, 50 GiB SSD como ponto de partida não medido |
| Domínio | nenhum; só `127.0.0.1` | **ausente** |
| TLS | certificado autoassinado `CN=127.0.0.1`, 7 dias, TLS ≥ 1.2 | certificado de confiança pública **ausente** |
| Autenticação | nenhuma; login recusado (`403 Sem provedor oficial habilitado`) | OIDC/SAML com MFA **ausente** |
| Armazenamento | volume `forgeia33-production_pgdata` na VM | armazenamento externo e backup fora do host **ausentes** |
| Chaves | arquivos em `.local/share/33/production/` | cofre gerenciado, rotação e custódia **ausentes** |
| Imagens | `sh lab32 build` já executado (`.local/share/33/python.id`, `web.id`) | registro de imagens **ausente** |

## Perfil e permissão necessários

- Host: operador com acesso ao motor exclusivo `colima-forgeia-lab`. Nenhuma ação privilegiada.
- Portal: **nenhum perfil consegue entrar**. A tela mostra “Acesso suspenso até configurar identidade oficial e segundo fator.”
- `access.py` (bootstrap de convite) recusa `FORGEIA_ENV=production`.
- Importação de configuração só por `sh transfer37` com chave pública de um **aprovador independente** em `.local/share/33/production/approver.pub` — **não cadastrada** neste laboratório.

## Caminho exato

Raiz `/Volumes/MyDisc/Projetos/forgeia-lab`. Comandos `sh lab32 …`, `sh recovery38 …`, `sh transfer37` com `FORGEIA_ENV=production`. Portal https://127.0.0.1:4234 (apenas loopback).

## Variáveis, segregação e chaves

| Item | Valor | Significado |
|---|---|---|
| `FORGEIA_ENV` | `production` | única variável definida pelo operador |
| `FORGEIA_PORT`, `FORGEIA_TARGET`, `FORGEIA_NETWORK`, `FORGEIA_ENSAIO` | derivados por `profiles32.py` | `4234`, `production-<32 hex>`, `internal`, `ciclo` |
| `FORGEIA_SIMULATION` | vazio | sem seletor de pessoas |
| Projeto e rede | `forgeia33-production`, `10.238.34.0/24` interna | sem saída externa, sem objetos compartilhados com outros perfis |
| Segredos montados | `app`, `admin`, `factory_master`, `library_*` (só em perfis criados antes da chave mestra), `tls_key`, `tls_cert`, `trust_*`, `reader`, `local_cert` | arquivos em `.local/share/33/production/`; `export_key` **não** é montado na API de produção |
| Migração | `alembic upgrade head` e `backfill.py` | sem dado de exemplo: a base nova fica vazia. `--zerar` é sempre recusado aqui |

## O que está disponível

Veja a tabela em [O que funciona em cada ambiente](02-homologacao.md#o-que-funciona-em-cada-ambiente). Em produção também ficam fechados e-mail, webhooks e interoperabilidade, porque hoje só têm canal de ensaio.

## Exemplo fictício preenchido

Ensaio do operador Davi numa terça-feira de janela semanal fictícia, com a imagem já aprovada por Carla na simulação e em homologação. Nenhum dado de Aurora ou Boreal é carregado em produção.

## Passo a passo

### A. Comandos somente de leitura (não alteram estado)

```sh
cd /Volumes/MyDisc/Projetos/forgeia-lab
git status -sb && git log -1 --format=%H
(. ./engine.sh && docker context show)                      # colima-forgeia-lab
cat .local/share/33/python.id .local/share/33/web.id          # digests a promover
(. ./engine.sh && for e in simulation staging production; do
   docker inspect forgeia33-$e-api-1 --format '{{.Image}}'; done)
FORGEIA_ENV=production sh lab32 validate                     # só valida a configuração
FORGEIA_ENV=production sh lab32 health                       # lista serviços
```

Verificação de saúde (ponte aberta, terminal separado):

```sh
d=.local/share/33/production
if test -f "$d/certificate"; then d="$d/$(cat "$d/certificate")"; fi
curl --noproxy '*' --cacert "$d/tls_cert" https://127.0.0.1:4234/api/readiness
```

### B. Comandos que alteram estado (exigem autorização registrada)

1. **Interromper se** qualquer item do checklist da [etapa 54](../ciclo-3/etapa-54.md) estiver sem assinatura. No laboratório, todos estão.
2. Primeira preparação do perfil (cria pasta, `target`, chaves e TLS; recusa sobrescrita):

   ```sh
   export FORGEIA_ENV=production
   sh lab32 prepare
   ```

3. **Backup prévio** (só se o banco já existir). Material de chave separado, uma vez por perfil, depois o backup:

   ```sh
   FORGEIA_ENV=production sh recovery38 init      # gera .local/recovery-keys/production
   FORGEIA_ENV=production sh recovery38 backup    # imprime ref; arquivos em .local/recovery/production
   FORGEIA_ENV=production sh recovery38 test REF  # truncado e chave ausente devem ser recusados
   ```

4. **Promoção da mesma imagem por digest**: não rode `sh lab32 build` entre homologação e produção. O `up` usa exatamente os IDs em `python.id` e `web.id`, recusa ID fora do formato `sha256:<64 hex>` e usa `pull_policy: never`.
5. **Migração e início**:

   ```sh
   FORGEIA_ENV=production sh lab32 up && FORGEIA_ENV=production sh lab32 health
   FORGEIA_ENV=production sh lab32 portal          # terminal próprio
   ```

6. **Importação de configurações** (somente arquivo, sem portal): exige `approver.pub` do aprovador independente. Envie JSON por stdin com `op` `preview`, `project` (`Aurora` ou `Boreal`), `zip` em base64, `choices` e `bindings`; revise `plan` e `missing`; o aprovador assina os bytes de `plan` (chaves ordenadas, sem espaços, SHA-256, ECDSA); reenvie com `op` `apply` e `approval` ([etapa 37](../ciclo-3/etapa-37.md)).

   ```sh
   FORGEIA_ENV=production sh transfer37 < pedido.json
   ```

## Salvar e ativar

Não há ativação de usuários em produção no laboratório. Configurações importadas por `transfer37` ficam em `.local/share/33/production/transfer/` com revisão, bloqueio de arquivo e troca atômica, sem concessão de acesso, agenda ou conector.

## Como verificar o resultado

- `readiness` 200 com `{"api":"ok","database":"ok","worker":"ok"}`.
- Faixa **Produção · ensaio isolado · https://127.0.0.1:4234**.
- Mesmo ID de imagem nos três perfis (item `mesma-imagem` de `sh tests/ensaio54.sh base`).
- Tentativa de login recusada com 403; formulário de convite ausente; zero linhas em `principals` e `projects` ([etapa 33](../ciclo-3/etapa-33.md)).

## Monitoração e onde consultar logs

```sh
(. ./engine.sh
 docker logs forgeia33-production-migrate-1
 docker logs forgeia33-production-api-1 2>&1 | grep 'env=production'   # trace, login, status
 docker logs forgeia33-production-web-1 2>&1 | grep 'proxy 502'
 docker inspect forgeia33-production-worker-1 --format '{{.State.Health.Status}}')
```

Liveness verifica processo; readiness exige banco e batimento do worker (< 30 s). Não há monitoração externa, alertas nem painel de métricas em produção.

## Critérios de interrupção

Interrompa imediatamente, pare a ponte e rode `FORGEIA_ENV=production sh lab32 stop` se houver: destino divergente (`Destino divergente`), migração com saída diferente de 0, perda de isolamento de rede ou de dados, readiness diferente de 200, imagem diferente da homologada, ou qualquer pedido de login sendo aceito. Mantenha os dados congelados.

## Erros comuns e correção

| Sintoma | Causa | Correção |
|---|---|---|
| `403 Sem provedor oficial habilitado` | comportamento por desenho | nenhuma no laboratório |
| `Falta chave pública do aprovador local` | `approver.pub` ausente | obter do aprovador independente; não gerar no lugar dele |
| `Imagem inválida` ou `FileNotFoundError` | `python.id`/`web.id` alterado ou ausente | parar; refazer build só com nova aprovação de QA |
| `Ambiente inválido` em `recovery38` | `FORGEIA_ENV` ausente ou contexto errado | `export FORGEIA_ENV=production` |
| `Material já provisionado` | `recovery38 init` repetido | não gerar nova chave; usar a existente |
| `Revisar inventário antes do backup` | o banco tem tabelas que esta versão não conhece | parar e usar a versão do código que criou o banco. Esquemas anteriores conhecidos são aceitos |

## Retorno (desfazer)

1. Parar a ponte e `FORGEIA_ENV=production sh lab32 stop`. Não usar `down -v`.
2. Configuração: nova importação `transfer37` do pacote anterior (`op` `export` gera o atual).
3. Dados: `FORGEIA_ENV=production sh recovery38 restore REF` cria volume novo, sem rede; comparar inventário e só então decidir troca, por Operações. Não há troca automática nem downgrade de dados.
4. Software: imagens anteriores, conforme [Operação contínua](15-operacao-continua.md).

## Plano para uma produção real

> Nada desta seção foi executado. É o roteiro que a equipe precisa completar com os próprios responsáveis e valores.

### Antes da janela

| Assunto | O que decidir ou medir | Responsável |
|---|---|---|
| Capacidade | Meça com o seu uso. No laboratório, uma pilha de 2 CPUs e 4 GiB respondeu 60 leituras, seis ao mesmo tempo, com p95 de 690 ms. Esse número serve só para comparar versões | Operações |
| Gravações simultâneas | Cada organização grava uma por vez. Duas pessoas ao mesmo tempo podem receber 409 e repetir | Engenharia |
| Crescimento | O diário só cresce. Defina arquivamento e espaço em disco | Operações |
| Hospedagem | Compare as opções no [tutorial 17](../tutoriais/17-escolher-hospedagem.md) | Engenharia |
| DNS | Nome próprio, com validade curta na véspera da mudança | Infraestrutura |
| TLS | Certificado de confiança pública, TLS 1.2 ou superior, renovação e alerta | Infraestrutura |
| Identidade | Provedor OIDC ou SAML com segundo fator. Falta implementar no ForgeIA | Segurança |
| Acesso mínimo | Quem entra no servidor, no banco e no cofre, com prazo | Segurança |
| Segredos | Cofre gerenciado. No ForgeIA fica só a referência | Segurança |
| Rede | Só o proxy recebe acesso. Banco e worker ficam em rede interna | Infraestrutura |
| Dados pessoais | Base legal, retenção, operadores e transferência internacional, com parecer | Jurídico e encarregado |

### Durante a janela

1. ⚠️ Confirme as assinaturas de Produto, Engenharia, QA e Operações para o digest exato.
2. Anote os digests: `cat .local/share/33/python.id .local/share/33/web.id`. Eles precisam ser iguais aos de homologação.
3. ⚠️ Faça a cópia, guarde a cópia e a chave em outro local e restaure em um ambiente separado. Cópia não restaurada não conta.
4. ⚠️ Aplique a migração e suba a mesma imagem, sem recompilar.
5. Faça os testes de fumaça só com leitura.
6. Aumente o uso aos poucos e observe por um tempo combinado.

### Quando interromper

Valores iniciais sugeridos. São os que o módulo **Publicações** usa. Ajuste com a sua linha de base.

| Medida | Interrompa se |
|---|---|
| Erros | mais de 2 pontos acima da versão estável |
| p95 | mais de 1,3 vez o da versão estável |
| Qualidade das respostas | queda acima de 0,03 |
| Custo médio | mais de 1,5 vez o da versão estável |
| Amostra | menos de 50 pedidos: não avance |
| Isolamento, dado de outra organização ou pacote diferente | sempre, na hora |

### Voltar

| O que voltar | Como | Cuidado |
|---|---|---|
| Aplicação | Suba os digests anteriores | A versão antiga precisa aceitar o banco já migrado |
| Configuração | Reimporte o pacote anterior | Fica registrado como nova versão |
| Dados | Restaure a cópia em banco novo, compare e troque | O que foi gravado depois da cópia se perde. A decisão é de Operações e Produto |
| Mudança de IA | **Revogar versão** ou **Reverter** | Sessões abertas trocam de versão |

### Contatos por função

Preencha com nomes e telefones fora deste repositório.

| Função | Aciona quando |
|---|---|
| Operações de plantão | queda, lentidão, disco ou cópia |
| Engenharia | erro na aplicação ou migração |
| QA | comportamento diferente do aprovado |
| Segurança | acesso indevido ou credencial exposta |
| Encarregado de dados | qualquer incidente com dado pessoal |
| Produto | decidir entre voltar e seguir |

### Merge, entrega e implantação

Merge coloca o código na linha principal. Entrega deixa o pacote pronto. Implantação faz a versão rodar. Neste repositório, enviar código ao servidor Git **não** implanta: não há automação configurada para isso.

## Situação

| Item | Situação |
|---|---|
| Decisão de prontidão | **BLOQUEADO** ([etapa 54](../ciclo-3/etapa-54.md)) |
| Pilha local `forgeia33-production`, TLS, readiness, mesma imagem, login recusado | **Real e testado** no laboratório, banco vazio |
| `transfer37`/`offline37` | **Testado** só em instância descartável `--network none` com chave sintética de teste; `approver.pub` real **ausente** |
| `recovery38` no perfil production | **Testado** em 25/12/2026 com a pilha local e banco sem dados: cópia, recusa de arquivo truncado ou sem chave e restauração isolada ([etapa 117](../evolucao-87-118/etapa-117.md)) |
| Domínio, TLS público, identidade oficial com MFA, cofre, armazenamento externo, monitoração | **Ausentes**; dependem de fornecedor e plano |
| Implantação real | **Não autorizada** e não executada |
