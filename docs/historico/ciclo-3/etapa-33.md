# 33 · Operação e segurança no laboratório

Base e9e48d09956c4b008b003ae3da44ed11c0fc4c1f verificada com fetch, divergência 0/0. Mudanças em profiles32.py, lab32, API, migrações iniciais, proxy, catálogo React e testes. [Componentes e licenças declaradas](componentes-33.md).

## Instalação e controle de mudança

1. Conferir raiz, branch, revisão e status. Conferir em subshell `(. ./engine.sh && docker ps)`. Parar pontes da 32 e, ainda na revisão anterior, parar cada pilha com FORGEIA_ENV definido e sh lab32 stop. Os volumes da 32 ficam preservados. Usar apenas as pilhas novas forgeia33 no ensaio. Não reapontar uma instalação com contas antigas para o perfil oficial.
2. Revisar com outra pessoa as imagens, locks, migrações, espaço, backup e ensaio de retorno antes de propor uma mudança operacional. Não há autorização de operação real. Rodar `sh lab32 build`. A CLI preserva o nome e agora usa .local/share/33. Imagens base fixadas, dependências offline em cache. API e worker compartilham imagem. Sem transferência de dados entre perfis.
3. Em cada terminal usar `export FORGEIA_ENV=simulation`, staging ou production. Executar `sh lab32 prepare` uma vez por perfil novo. Para atualização preservar a pasta. Executar `sh lab32 validate && sh lab32 up && sh lab32 health`. Aguardar migração com saída 0 e quatro serviços saudáveis. Abrir `sh lab32 portal` em primeiro plano. Começar na simulação, conferir saúde, permissões e regressão antes de repetir em homologação e só depois no ensaio descartável production. Portas 4232 HTTP, 4233 e 4234 HTTPS em 127.0.0.1. Certificados de laboratório não são de confiança pública.
4. Para verificar TLS em staging, no terminal da raiz com o perfil exportado, usar em outro terminal com o mesmo perfil

```sh
d=.local/share/33/$FORGEIA_ENV
if test -f "$d/certificate"; then d="$d/$(cat "$d/certificate")"; fi
curl --cacert "$d/tls_cert" https://127.0.0.1:4233/api/readiness
```

5. Para renovar o par TLS local antes de sete dias, executar `sh lab32 rotate-tls && sh lab32 up`, repetir a consulta e conferir rejeição com o certificado anterior. Material anterior preservado em pasta privada. Primeira tentativa manteve o web antigo. Após incluir versão TLS nos labels, o novo passou e o antigo falhou com curl 60. Convites de homologação são temporários e de uso único. Chaves de biblioteca e senha do banco não possuem rotação online neste ensaio.
6. Abortar em caso de destino divergente, falha de migração, perda de isolamento ou prontidão. Parar a ponte e executar `sh lab32 stop`. Manter dados congelados. Para voltar à 32 usar os artefatos e volumes anteriores isolados, reconciliando eventos novos antes de liberar escrita. Não fazer downgrade de dados. Para ensaiar leitura com a imagem anterior usar o teste abaixo em simulação, nunca no perfil oficial.

## Controles e limites

- Origens por esquema e porta. TLS a partir de 1.2 em homologação e produção local. Sessão segura HttpOnly SameSite Strict de 15 minutos nesses perfis. Expiração, CSRF, geração, projeto, RLS e autorização por ação. Em cada processo até 1.024 sessões, 30 requisições de sessão e 600 POST por minuto. Limites globais de laboratório podem afetar outros operadores. Auditoria de POST por identificador aleatório, perfil, indicação de login e status, sem conteúdo. Para consultar use os logs do serviço api no contexto exclusivo.
- Em banco novo production as migrações 0002, 0004 e 0007 omitem a carga fictícia. Sem fixtures, bootstrap ou convites locais. O servidor recusa login e a tela informa o bloqueio. Sem provedor de identidade oficial configurado não há ações críticas autorizadas nem evidência de MFA real. Nenhuma aprovação de negócio concedida.
- Pools automáticos esgotados. Conferidas redes antes de atribuir 10.238.32.0/24, 10.238.33.0/24 e 10.238.34.0/24 internas. Cada serviço limitado a 384 MiB, 0,75 CPU e 96 processos, sem privilégios adicionais. Aplicação somente leitura, PostgreSQL mantém volume gravável. Orçamento agregado pode exceder os 4 GiB da VM. Evitar concorrência intensa. Um nó, sem alta disponibilidade. Antes de redundância, externalizar sessões e limites, replicar banco, testar eleição, falha de nó e reconciliação de filas.
- Liveness verifica processo. Readiness exige banco e heartbeat recente. Uvicorn tem 15 s para drenar, Compose permite 30 s. O worker preserva reservas com expiração e retomada. Conferir estado do worker durante a janela de 30 s de tolerância. Retentar apenas com chave idempotente.

## Ensaios locais

Com as três pontes abertas, usar na raiz

```sh
(
 . ./engine.sh
 python3 -B tests/profiles32.py
 node tests/tela32.mjs
 docker exec -i forgeia33-simulation-api-1 python - < tests/operations33.py
 docker exec -i forgeia33-simulation-api-1 python - < tests/rls.py
 node tests/metrics.mjs
 docker exec forgeia33-simulation-api-1 python -m pip check
 docker exec forgeia33-simulation-web-1 npm ls --all --offline
 python3 -B tests/inventory33.py
)
sh tests/recovery33.sh
sh tests/rollback33.sh
```

- Três portais saudáveis, mesma imagem por serviço e três bancos. Controle cruzado, expiração sintética no processo de teste, limites, conflito e RLS passaram. O teste de Chromium fixa as chaves públicas locais para o navegador de teste. A verificação independente por HTTPS valida cada certificado. Produção sem formulário de convite, zero linhas em principals e projects.
- Instância Python descartável sem rede e sem montagem de app recusou conexão por FileNotFoundError antes de acessar o banco. Banco de simulação parado de fato, liveness 200 e readiness 503. Após retorno e reinício do worker, saudável e 200. Teste de retorno parou temporariamente apenas o banco de simulação, comparou cópia física e iniciou PostgreSQL sem rede. A imagem 32 leu saúde e nove eventos D02 na cópia forgeia33-restore-1797645864. A cópia foi parada e preservada.
- pip check e npm ls passaram. Inventário gerado de metadados e lock com integridade SHA-512 dos pacotes npm. Sem varredura de CVEs ou validação de terceiros. Perfis e Chromium repetidos após rotação.
