# 15 · Operação contínua

## Para quem é

Para quem mantém o laboratório funcionando no dia a dia nos três perfis locais (simulação 4232, homologação 4233, produção de ensaio 4234): ler logs e indicadores, tratar falhas, reprocessar trabalhos, recuperar o worker, atualizar a versão e voltar à versão de uma etapa **sem reset destrutivo**. Pressupõe instalação feita ([Instalação e simulação](01-instalacao-simulacao.md)).

## Pré-requisitos

- Raiz `/Volumes/MyDisc/Projetos/forgeia-lab`, VM `forgeia-lab` ativa (`sh start-vm` após reiniciar o Mac).
- Contexto exclusivo conferido: `(. ./engine.sh && docker context show)` → `colima-forgeia-lab`.
- Para recuperação: `FORGEIA_ENV=<perfil> sh recovery38 init` já executado uma vez no perfil.

## Perfil e permissão necessários

| Tarefa | Quem (fictício) | Onde |
|---|---|---|
| Logs, saúde, parar/subir | Davi (Operações), no host | terminal |
| Reprocessar falhas esgotadas | Davi ou Teo (Operações) | portal, na demanda |
| Pausar, retomar, cancelar trabalho | Autoria (Lia, Eva) ou Operações | portal |
| Painel de recuperação | Davi (Operações com Aprovar entrega); Ana recebe 403 | **Sistema → Cópia e recuperação** |
| Registrar incidente | Eva Rio (Suporte) — **não corrige automaticamente** | **Chamados → aba Defeitos** |

## Caminho exato

| Ação | Comando ou menu |
|---|---|
| Estado dos serviços | `FORGEIA_ENV=<perfil> sh lab32 health` |
| Saúde HTTP | `curl --noproxy '*' -fsS http://127.0.0.1:4232/api/readiness` (staging/production com `--cacert`, ver [Homologação](02-homologacao.md)) |
| Logs | `docker logs forgeia33-<perfil>-<serviço>-1` dentro de `(. ./engine.sh && …)` |
| Painel ao vivo | **Acompanhar → Fábrica ao vivo → aba Escritório**; **Modo TV** no cabeçalho ou `/?tv` |
| Reprocessar | **Demandas** → abrir a demanda → **Agentes simulados** → **reprocessar trabalho** |
| Retomar trabalho sem provedor | Abra o trabalho em **aguardando** e leia o motivo. Depois de conectar o provedor, use **retomar** |
| Backup e restauração | `sh recovery38 backup\|list\|test REF\|restore REF\|sanitize REF` |
| Ensaio geral | `sh tests/ensaio54.sh [base fluxo portab recup ui]` |

## Variáveis obrigatórias

| Variável | Significado |
|---|---|
| `FORGEIA_ENV` | `simulation`, `staging` ou `production`. Obrigatória em `lab32` e `recovery38`. Não defina outras `FORGEIA_*` |
| `REF` | referência numérica de 19 dígitos impressa por `recovery38 backup` (campo `ref`) |

Inventário completo de nomes (sem valores): [etapa 54 · Inventário de variáveis](../ciclo-3/etapa-54.md).

## Exemplo fictício preenchido

Segunda-feira, Davi abre a simulação, vê `readiness` 503, encontra o banco parado, religa, reinicia o worker e confere que o trabalho de análise da D01 de Lia retomou sozinho. Uma falha esgotada na D04 é reprocessada por Davi; Eva registra o incidente em Suporte sem alterar código.

## Logs e onde consultar

```sh
(. ./engine.sh
 docker logs --since 1h forgeia33-simulation-api-1 2>&1 | grep 'env=simulation'
 docker logs --since 1h forgeia33-simulation-worker-1
 docker logs forgeia33-simulation-web-1 2>&1 | grep 'proxy 502'
 docker logs forgeia33-simulation-migrate-1)
```

| Registro | Local |
|---|---|
| Auditoria de POST (`env= trace= login= status=`, sem conteúdo) | log do serviço `api` |
| Causa de 502 do proxy (rota, nome e código do erro) | log do serviço `web` |
| Situação do último backup/restauração | `.local/share/33/<perfil>/recovery/status.json` e **Sistema → Cópia e recuperação** |
| Resultados do ensaio geral | `.local/share/33/ensaio54/<data>.tsv` e `last-<item>.log` |
| Evidências do runner de QA | `.local/share/33/qa/*.json` |
| Histórico de configuração | **Auditoria** no fim de cada tela de módulo (`admin_log`) |

O cabeçalho `X-Request-ID` de cada resposta POST corresponde ao `trace=` do log ([etapa 51](../ciclo-3/etapa-51.md) correlaciona incidentes por trace).

## Métricas

- Portal: **Painel** (indicadores) e **Acompanhar → Fábrica ao vivo → aba Escritório** (gargalos: agentes em falha, bloqueio, dúvida ou espera de decisão). Modo TV mostra só totais e saúde, atualizando a cada 10 s.
- Contadores Prometheus da API em `/api/internal/metrics` (texto `forgeia_calls_total{operation="…"}`). A rota **não** é repassada pelo proxy web; só é acessível de dentro da rede do perfil.

## Falhas, reprocessamento e recuperação do worker

Regras do orquestrador: três tentativas por ciclo com espera de 2 s e 4 s; esgotadas vão para a fila lógica **falhas** com auditoria; reserva expira em 8 s e é retomada após reinício ([decisões, etapa 05](../../decisoes.md)).

1. Banco parado (liveness 200, readiness 503):

   ```sh
   (. ./engine.sh && docker start forgeia33-simulation-db-1 && docker restart forgeia33-simulation-worker-1)
   curl --noproxy '*' -fsS http://127.0.0.1:4232/api/readiness
   ```

   Esperado: 200 e worker `healthy` em poucos segundos (4,4 s no ensaio 54).
2. Worker travado: `docker restart forgeia33-<perfil>-worker-1`. Uvicorn drena por 15 s; Compose espera 30 s. Não apague reservas.
3. Falha esgotada: como Davi, abrir a demanda → **Agentes simulados** → **reprocessar trabalho**. Inicia outro ciclo na mesma linha. Repita só com a mesma chave idempotente.
4. Antes de liberar filas após qualquer restauração: conciliar IDs de `effects`, `event_outbox` e `jobs` com os recibos do consumidor e isolar os de resultado incerto para revisão humana ([etapa 38](../ciclo-3/etapa-38.md)).

## Atualização (salvar e ativar uma versão nova)

1. Fazer backup: `FORGEIA_ENV=<perfil> sh recovery38 backup` e `sh recovery38 test REF` (mesmo `FORGEIA_ENV`).
2. Com a revisão aprovada pela Engenharia e por QA: `sh lab32 build` (offline).
3. Simulação primeiro, depois homologação: `FORGEIA_ENV=<perfil> sh lab32 up && FORGEIA_ENV=<perfil> sh lab32 health`. As migrações são expansivas; não há downgrade de dados.
4. Ensaio: `sh tests/ensaio54.sh base` e conferir o TSV. Produção segue BLOQUEADO ([Produção](03-producao.md)).

## Retorno à versão de uma etapa em cópia isolada

Princípio: **voltar imagem troca software; restaurar configuração (etapa 37) troca configuração; restaurar banco recupera o conjunto consistente**. Nunca `git reset --hard`, `down -v` ou `volume rm`.

1. Avaliar primeiro numa **cópia**: `sh tests/rollback33.sh` para brevemente o banco de simulação, copia o volume para `forgeia33-restore-<epoch>` e lê a cópia com a imagem antiga (etapa 32), sem rede. A cópia é parada e preservada.
2. Dados de um ponto anterior em volume novo, sem rede:

   ```sh
   export FORGEIA_ENV=simulation
   sh recovery38 list
   sh recovery38 restore REF      # cria forgeia38-<hex>, compara 24 inventários e para a instância
   ```

3. Software: criar um commit de reversão (`git revert <commit-da-etapa>`), sem reescrever histórico, depois `sh lab32 build` e `FORGEIA_ENV=<perfil> sh lab32 up` em cada perfil ([etapa 54 · Desfazer](../ciclo-3/etapa-54.md)). Push só com autorização humana.

## Checklist diário

- [ ] `pwd` é a raiz; `docker context show` = `colima-forgeia-lab`.
- [ ] `sh lab32 health` sem serviço `unhealthy` nos perfis em uso.
- [ ] `readiness` 200 em cada portal aberto.
- [ ] Sem `proxy 502` novo no log do web.
- [ ] **Sistema → Cópia e recuperação** sem alerta de comprovante ausente ou antigo (mais de 70 min); `sh recovery38 list` indica o que revisar após 30 dias (sem expurgo automático).
- [ ] Fila **falhas** revisada por Operações; nada reprocessado sem análise.
- [ ] Certificado TLS de staging/production com menos de 7 dias (`sh lab32 rotate-tls && sh lab32 up`).
- [ ] Incidentes registrados por Suporte, sem correção automática.

## Como verificar o resultado

`sh tests/ensaio54.sh base recup` deve gravar OK nos itens `saude`, `mesma-imagem`, `rede-interna`, `falha-worker`, `backup`, `controles`, `restaurar`. O grupo `recup` cria volumes novos e acrescenta dados fictícios; use só em simulação.

## Erros comuns e diagnóstico por sintoma

| Sintoma | Causa provável | Ação |
|---|---|---|
| `Socket exclusivo indisponível` | VM parada | `sh start-vm` |
| readiness 503, liveness 200 | banco parado ou worker sem batimento há 30 s | passo 1 de Falhas |
| `429` com `Retry-After: 60` | em um minuto: 600 pedidos da mesma sessão, 12.000 da instância ou 30 convites e recuperações | aguardar; não elevar limites sem Operações |
| `502` no portal | API indisponível ou tempo esgotado | `grep "proxy 502"` no web, conferir saúde, repetir operação idempotente |
| `409 Atualize…` | versão esperada desatualizada | recarregar e decidir de novo |
| Painel “Desatualizado” | SSE desconectado | reconectar e conferir a fila |
| Recuperação mostra comprovante antigo | backup com mais de 70 min | `sh recovery38 backup` |
| `Destino divergente` | banco não corresponde ao perfil | parar; não reapontar volumes |
| Página 4232/4233/4234 não abre | ponte encerrada (limite de 180 s por conexão) | `sh lab32 portal` de novo |

## Como desativar ou desfazer

- Parar perfil: Ctrl+C na ponte e `FORGEIA_ENV=<perfil> sh lab32 stop`.
- Agendamento de backup `sh recovery38 schedule`: Ctrl+C (roda em primeiro plano, não fica ativo).
- Uma organização inteira: não há chave equivalente em `lab32` (`profiles32.py` recusa `FORGEIA_DISABLED_PROJECTS`); a variável só vale para `lab-ciclo`.
- Configuração: ver [Portabilidade](14-portabilidade-recuperacao.md).

## Situação

| Item | Situação |
|---|---|
| Banco parado, reinício de worker, backup, teste, restauração e cópia higienizada | **Real e testado** na simulação ([etapa 38](../ciclo-3/etapa-38.md), [54](../ciclo-3/etapa-54.md)) |
| `rollback33.sh` com imagem da etapa 32 | **Real e testado** ([etapa 33](../ciclo-3/etapa-33.md)) |
| Reprocessamento pela interface | **Testado** em ciclos anteriores; não repetido no ciclo 3 |
| `git revert` + rebuild para voltar a uma etapa | **Não testado** |
| `/api/internal/metrics` em `lab32` | **Não testado** neste manual; sem Prometheus/Grafana nos perfis 32–34 |
| Recuperação em staging e production | **Não testada** |
| Perda do host ou da VM | **Ausente**; backup no mesmo disco |
