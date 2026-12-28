# 54 — Ensaio geral e decisão de prontidão

Base 94f546926891128ad1b606cf26631dd27c15cd8a. Hash do roteiro no índice. Ensaio na VM exclusiva forgeia-lab (contexto colima-forgeia-lab), com as três pilhas locais forgeia33-simulation, forgeia33-staging e forgeia33-production em redes internas 10.238.32–34.0/24, portais apenas em 127.0.0.1:4232/4233/4234. Todos os dados são fictícios. Nenhum serviço externo, conta, credencial pessoal ou chamada paga.

## Alterações

| Arquivo | Mudança |
|---|---|
| tests/ensaio54.sh | Orquestrador do ensaio geral: 57 itens em cinco grupos (base, fluxo, portab, recup, ui), mede tempos e grava TSV em .local/share/33/ensaio54/ sem segredos. Pausa entre telas para respeitar o limite de 30 logins por minuto |
| tests/ensaio54.py | Agência de Marketing ainda configurável: modelo de cinco etapas sem Git ou implantação, versão incompatível recusada (422), autora sem permissão recusada (403), prévia, importação, isolamento Boreal × Aurora (403) e reversão. Transação desfeita ao final |
| tests/tela50.mjs | Correção de teste: localizava o primeiro defeito "Aberto" da lista e não o criado na própria execução. Repetições deixavam defeitos abertos que bloqueavam o gate do qa50. Agora filtra pelo SHA da execução |
| apps/web/server.js | Repasse do cabeçalho Retry-After nas respostas 429 (antes descartado pelo proxy) e registro da causa de cada 502 (rota de primeiro nível, nome e código do erro, sem corpo nem cabeçalhos) |

Sem migração, sem nova dependência e sem imagem baixada. Imagem rebuild offline: api sha256:22f1315e270d…, web sha256:709896a6dbdc…, idênticas nos três perfis (item mesma-imagem).

Dados alterados na simulação durante o diagnóstico: dois defeitos fictícios deixados abertos por execuções antigas da tela50 foram fechados pelo fluxo normal (correção por Lia, reteste por Carla com execução isolada que passou no SHA 94f5469). Nenhum registro apagado.

## Ensaio executado

Comando: `sh tests/ensaio54.sh` (ou grupos: `sh tests/ensaio54.sh base fluxo`). Rodada final 20261222T010617.tsv: **56 OK, 1 FALHOU** (promover-homologacao, `IncompleteRead` na resposta HTTPS da homologação). Repetido isoladamente 4/4 OK, sem reinício, OOM ou erro registrado nos contêineres. Tratado como intermitência sem causa determinada.

| Grupo | Itens | Tempo somado | Conteúdo |
|---|---|---|---|
| base | 9 | 33,9 s | saúde dos três perfis, mesma imagem, rede interna e saída para internet bloqueada nos três (conexão a 1.1.1.1:443 recusada), profiles32, inventário 33, operação 33, RLS, Agência de Marketing |
| fluxo | 16 | 134,5 s | incidente por webhook assinado (42) → suporte e logs por trace (51) → técnico e Git local (46) → editorial (47) → QA por SHA com defeito, correção, reteste e QA humano (50) → design com aprovação por pessoa distinta (49) → BI (52) → runtimes isolados em simulação e homologação (53); MCP (43), REST e GraphQL (40), webhooks com reenvio autorizado (41), e-mail (44), notificações (45), conectores (39), bancos e aliases (48) |
| portab | 7 | 45,3 s | exportação seletiva e completa pela interface (36), verificação de assinatura e conteúdo dos ZIPs, rejeições, promoção simulação → homologação com ida e volta de 98 objetos (37), negativos em homologação, instância descartável com perfil production e staging em `--network none` (offline37: destino trocado recusado, confirmação sintética), tela de promoção |
| recup | 6 | 76,5 s | banco parado (liveness 200, readiness 503), reinício do worker e retomada (readiness 200 e worker saudável em 4,4 s), backup cifrado e assinado (0,9 s), arquivo truncado e chave ausente recusados, restauração em volume novo com 24 comparações (2–3 s), cópia higienizada sem contas, saturação de login (26 aceitos, 14 recusados com 429 e Retry-After 60) |
| ui | 20 | 126,8 s | Chromium 390 px: perfis, interface e modo TV (34), escritório e painel em qualquer tela (35), recuperação, integrações, API, webhooks, incidentes, MCP, e-mail, notificações, serviços, editor, bancos, design, QA, suporte, BI, runtimes e métricas |

O fluxo incidente → suporte → técnico → QA → aprovação → versão simulada foi exercitado como **sequência de ensaios por módulo na mesma instância**, não como uma única transação ponta a ponta. A correlação entre módulos usa os identificadores já testados (trace, código da demanda, SHA).

Volumes criados pela recuperação (não apagados): forgeia38-d6035cbe0933 e forgeia38-a1dd54e23684 da rodada anterior; forgeia38-5a92a192bcf9 (restauração) e forgeia38-e0c30e1c6797 (higienizada) da rodada final.

## Falhas encontradas e corrigidas

1. Orquestrador chamava qa50.py e runtimes53.py sem os scripts de entrada (variáveis RUNS e FILES ausentes). Corrigido para `sh tests/qa50.sh` e `sh tests/runtimes53.sh`.
2. Telas 44–50 falharam em sequência: o limite de 30 logins por minuto (operations33) recusou com 429. Controle funcionando; o orquestrador agora pausa 15 s entre telas.
3. tela50 contaminava o estado do QA (ver Alterações). Corrigido no teste.
4. Proxy descartava Retry-After. Corrigido.
5. Item de saturação aparecia OK com asserção falha porque o `sleep` final mascarava a saída. Corrigido.
6. tela35 falhou 2 vezes antes do rebuild (502 do proxy). Após rebuild e restart, 6/6 isoladas e OK na rodada final, sem nenhum "proxy 502" no log. Causa não determinada.

## Limites, fornecedores, acessibilidade, licenças e riscos

| Tema | Situação |
|---|---|
| Carga | Limites do laboratório: 600 POST por minuto e 30 logins por minuto por processo; QA 2000 requisições com p95 7,04 ms no runner isolado; corpo administrativo 8 KiB, editor 260 KB, runtimes 64 KiB, promoção 3 MB; contêineres 384 MiB e 0,75 CPU. Não é teste de capacidade de produção |
| Fornecedores | Contrato local, integração externa não verificada: Figma, Canva, Jira, Xray, TestRail, Qase, plataformas de BI, Trello, Ads, GLPI, Wiki, n8n (intercâmbio por arquivo), provedores de e-mail e notificações. Grafana e Zephyr Squad não suportados. Java, C, C++, Pascal e R bloqueados sem imagem |
| Acessibilidade | Telas a 390 px sem rolagem horizontal, rótulos e papéis ARIA usados pelos testes, revisão WCAG automática no design (49). Sem auditoria com leitor de tela nem pessoas reais |
| Licenças | Python (PSF), Node.js (MIT), PostgreSQL (PostgreSQL License), FastAPI e Starlette (MIT), psycopg (LGPL-3.0), React e Vite (MIT), Playwright (Apache-2.0), SDK MCP (MIT), Colima (MIT), motor Docker (Apache-2.0). Nenhum componente pago |
| Riscos | Intermitência HTTP sem causa (2 ocorrências em ~170 execuções); provedor de identidade oficial ausente; chave pública de aprovador para transfer37 não cadastrada; recuperação provada apenas em volume local; aprovações humanas são perfis fictícios |

## Decisão de prontidão

| Ambiente | Decisão | Justificativa e evidência |
|---|---|---|
| Simulação | **APTO PARA ENSAIO** | 57 itens com 56 OK na rodada final e o restante OK na repetição; RLS, isolamento por organização, marketing configurável, backup e restauração verificados. Integrações externas apenas simuladas ou por contrato local |
| Homologação | **PENDENTE** | Mesma imagem, promoção e runtimes OK. Pendências: provedor de identidade oficial com MFA, chave de aprovador independente para transfer37, integrações reais não verificadas, intermitência HTTP observada na promoção, recuperação não ensaiada no próprio perfil staging |
| Produção | **BLOQUEADO** | Login recusado por desenho sem provedor oficial; só instância descartável sem rede foi ensaiada; sem recuperação comprovada em infraestrutura de produção; nenhuma integração validada com serviço real; checklist abaixo sem assinatura. Este trabalho não autoriza produção real |

## Guia de operação

Raiz `/Volumes/MyDisc/Projetos/forgeia-lab`. Antes de qualquer comando: `. ./engine.sh` e conferir `docker context show` = colima-forgeia-lab. Se a VM estiver parada: `sh start-vm`.

| Perfil | Subir | Saúde | Portal |
|---|---|---|---|
| simulation | `FORGEIA_ENV=simulation sh lab32 up` | `FORGEIA_ENV=simulation sh lab32 health` | `FORGEIA_ENV=simulation sh lab32 portal` → http://127.0.0.1:4232 |
| staging | `FORGEIA_ENV=staging sh lab32 up` | `FORGEIA_ENV=staging sh lab32 health` | `FORGEIA_ENV=staging sh lab32 portal` → https://127.0.0.1:4233 |
| production | `FORGEIA_ENV=production sh lab32 up` | `FORGEIA_ENV=production sh lab32 health` | `FORGEIA_ENV=production sh lab32 portal` → https://127.0.0.1:4234 (login bloqueado) |

Build offline: `sh lab32 build`. Parar: `FORGEIA_ENV=<perfil> sh lab32 stop`. Ensaio geral: `sh tests/ensaio54.sh`. Backup: `FORGEIA_ENV=<perfil> sh recovery38 backup`; testar: `sh recovery38 test REF`; restaurar em volume novo: `sh recovery38 restore REF`. Runtimes: `sh lab53 check`. QA runner: `sh qa50 api v1`.

### Inventário de variáveis (somente nomes)

Ambiente: FORGEIA_ENV, FORGEIA_PORT, FORGEIA_TARGET, FORGEIA_NETWORK, FORGEIA_SIMULATION, FORGEIA_ENSAIO, FORGEIA_VERSION, FORGEIA_DISABLED_PROJECTS, FORGEIA_CALLBACK, FORGEIA_DEBUG, POSTGRES_DB, POSTGRES_PASSWORD_FILE, DOCKER_CONTEXT, COLIMA_HOME. Segredos como arquivo montado: /run/secrets/admin, app, reader, export_key, trust_staging, trust_production, approver, tls_cert, tls_key, local_cert, library_*. Valores ficam em .local/share/33/<perfil>/ e .local/recovery-keys/, fora do Git.

### Contingência

| Situação | Procedimento |
|---|---|
| API sem banco | readiness 503; `docker start forgeia33-<perfil>-db-1`, reiniciar worker, conferir readiness 200 (recovery33.sh) |
| 429 em login ou POST | Aguardar Retry-After (60 s); não elevar limites sem aprovação de Operações |
| 502 do portal | Conferir `docker logs forgeia33-<perfil>-web-1 \| grep "proxy 502"` e saúde da API; repetir a operação idempotente |
| Configuração promovida errada | Restauração pela promoção (37) com o pacote anterior; staging e production só por transfer37 com aprovador |
| Perda de dados | `recovery38 restore` em volume novo, comparar inventário, só então decidir troca por Operações |
| Imagem defeituosa | Voltar ao commit anterior, `sh lab32 build`, `sh lab32 up` por perfil |

### Checklist de aprovação por responsáveis

| Item | Responsável | Situação |
|---|---|---|
| Escopo e requisitos do ensaio | Ana Luz (Produto) | Pendente de assinatura |
| Viabilidade e revisão por pessoa diferente do autor | Bruno Vale (Engenharia) | Pendente de assinatura |
| QA independente com evidência por SHA | Carla Sol (Qualidade) | Evidência registrada, assinatura pendente |
| Janela, recuperação e contingência | Davi Mar (Operações) | Pendente de assinatura |
| Incidentes sem correção automática | Eva Rio (Suporte) | Pendente de assinatura |

## Desfazer

`git revert` do commit desta etapa remove os testes do ensaio e volta tela50 e server.js. Depois: `sh lab32 build` e `FORGEIA_ENV=<perfil> sh lab32 up` nos três perfis. Os registros TSV e os volumes de restauração ficam em .local e podem ser mantidos.

## Para a etapa 55

Passos reais: `. ./engine.sh`, `sh lab32 build`, `sh lab32 up` e `sh lab32 health` por perfil, `sh tests/ensaio54.sh`, conferir o TSV gerado, executar recovery38 backup/test/restore. A decisão acima deve ser repetida no README.
