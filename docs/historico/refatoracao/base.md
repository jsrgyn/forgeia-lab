# ForgeIA · linha de base de 16/12/2026

**Diagnóstico 11 · somente leitura.** A aplicação React consultou a API e exibiu a devolução de Aurora / Clientes / D02 v9. A conexão entre essa decisão e os ensaios independentes de Git e publicação ainda não existe. A etapa 10 não ocorreu. Este levantamento não encerra o estudo nem autoriza uma refatoração.

## Origem e preservação

- Raiz física e Git coincidentes em `/Volumes/MyDisc/Projetos/forgeia-lab`. Único [AGENTS.md](../../../AGENTS.md) encontrado na raiz e nas árvores de trabalho examinadas. Lidos [decisões](../../decisoes.md), [histórico](../../progresso.md), [recuperação](../manuais-anteriores/recuperacao.md), [matriz](../../tecnica/transicoes.md) e [roteiro de Git local](../../../fixtures/README.md). A pasta de refatoração ainda não existia.
- Antes da documentação, branch main sem HEAD, índice com zero caminhos e 93 arquivos não rastreados. Não há referência Git principal para distinguir versões anteriores de mudanças locais. O Git aninhado da fixture não protege a raiz. Sem stage, checkout, reset ou commit. A relação completa pode ser reobtida com os comandos abaixo, descontando os dois arquivos novos desta pasta. `.l`, `.local` e execuções ignoradas não entram nesse total.
- Ambiente macOS 27.2.1, Git 2.55.0, Python host 3.14.6, Node host 26.7.0. Docker 29.5.2, Compose 5.4.0, contexto colima-forgeia-lab. O script engine.sh verifica o socket dentro de .l/.colima/forgeia-lab antes das consultas. Não houve instalação ou atualização de dependências.
- Processo em execução no Compose forgeia-lab. PostgreSQL 17.12 em pgdata, Python 3.12.16, FastAPI 0.168.1, Uvicorn 0.57.0, Alembic 1.20.1, psycopg 3.3.10 e Pydantic 2.14.4. Web em Node 22.24.0, React e React DOM 19.2.4, Vite 7.3.2. Teste no host com Playwright 1.56.1 e Chromium 141.0.7390.37. Locks em apps/api/requirements.lock e apps/web/package-lock.json. Inventário completo e licenças da etapa 10 continuam ausentes.

## Resultado por recurso do laboratório

Comprovado indica observação direta nesta rodada, limitada ao escopo descrito. Parcial indica cobertura incompleta. Ausente indica que o artefato não foi encontrado. Não testado indica que não exercitamos o comportamento agora, ainda que exista registro histórico.

| Etapa e recurso | Classificação | Evidência ou limite |
|---|---|---|
| 01 · raiz, regras e papéis | Comprovado | Raiz validada, decisões e matriz localizadas. Não há commit de proteção. |
| 02 · execução local | Comprovado | db, api, worker e web saudáveis. migrate saiu com 0. Apenas 127.0.0.1:4173 publicado pelo Compose. |
| 03 · autenticação e escopo | Parcial | Sessão fictícia de Lia, recusa HTTP de outro projeto e CSRF ruim. RLS forçada em oito tabelas. Identidade real e separação organizacional não demonstradas. |
| 03 · catálogo, DNA e busca | Não testado | Implementados em catalog.py e Catalog.jsx. Busca e aprovação podem gravar no ledger. MySQL é metamodelo JSON fictício. |
| 04 · histórico e decisão QA | Comprovado | Nove eventos com hash de conteúdo, sem assinatura digital, conferidos contra D02 e o DOM. 87 transições idênticas às da documentação. |
| 04 · rejeição de decisão obsoleta e idempotência | Não testado | Checagens de expected e fingerprint no servidor. Testes de escrita excluídos. |
| 05 · fila e agentes | Parcial | API mostrou D01 concluída em duas tentativas com um erro e D04 aguardando em uma. Não provocamos concorrência ou parada. |
| 06 · painel e filtros | Parcial | React real abriu o detalhe. Testes puros das métricas passaram. Sem repetir a devolução, o formulário ou a regressão móvel completa. |
| 07 · programação e QA isolados | Parcial | Repositório e referências presentes. Sem novo commit, execução de patch ou rodada em contêiner. |
| 08 · versão, suporte e retorno | Parcial | GET da janela, hashes de dois ZIPs e integridade dos bancos SQLite existentes conferidos. Sem nova implantação, autorização ou restauração. |
| 09 · fake e comparação | Parcial | Código do worker usa fake por padrão. Rótulos continuam sem confirmação humana. Relatório HTML da avaliação é estático. |
| 09 · inferência local | Não testado | Sobreposição compose.ia.yaml opcional, sem pesos baixados. Memória documentada da VM inferior aos pesos BF16. |
| 10 · estudo final, inventário consolidado, reposição e piloto | Ausente | Etapa interrompida por revisão dos rótulos. A lacuna não impede observar o sistema existente. |
| Autenticação corporativa, integração Git–fila–release e restauração PostgreSQL comprovada | Ausente | Nenhuma integração autorizada ou criada. Não presumir isso a partir de nomes D01 ou D02 repetidos. |

## D02 · evidência de ponta a ponta até QA

São dados da carga sintética de apps/api/fixtures.py, não atos reais de pessoas nem uma nova execução das transições. O teste comparou a resposta em execução ao detalhe React, recalculou o SHA-256 canônico de cada evento e conferiu projeto, versão, reviewedVersion e reviewedHash. Os prefixos abaixo permitem localizar o ponto exato de divergência. Cadeia consistente não prova autoria.

| v | Perfil e ação | Estado resultante e evidência | SHA-256 parcial |
|---|---|---|---|
| 1 | Lia cadastra | Análise · exportação ignora filtro | c1086b536475 |
| 2 | Lia especifica | Especificação em revisão · incluir C001 e excluir C002 | 9324bba334c2 |
| 3 | Ana aprova v2 | Viabilidade · aceite de Produto | 35d6700427e4 |
| 4 | Lia planeja | Plano em revisão · reutilizar filtro e comparar CSV | 0b164c4afcfe |
| 5 | Rui aprova v4 | Desenvolvimento · plano e teste aceitos | 871aa46954d4 |
| 6 | Lia programa | Revisão de código · EXP-02 declarada, teste só com C001 | 253990ab753b |
| 7 | Rui aprova v6 | Integração · revisão distinta da autoria | 8b1cddc118eb |
| 8 | Lia integra | QA · LAB-02 com cabeçalho válido | 7836549c3947 |
| 9 | Carla devolve v8 | Devolvida · QA independente encontrou C002 no CSV | 091e379746f0 |

Em 16/12/2026 às 02h05min57s UTC, 23h05min57s do dia 15 em São Paulo, Carla registrou “QA-02 reprovado. Esperado C001. CSV trouxe C001 e C002. Corrigir filtro.” A devolução invalidou decisões 3, 5 e 7. A consulta parou em v9. Sem aprovação de QA, publicação ou avanço para a fila semanal. D03 v1 segue bloqueada por D02. D04 v1 está bloqueada por ausência de regra. D01 v2 está em Especificação em revisão apesar de o trabalho do analista estar concluído.

## Prova reproduzível de consulta

No terminal zsh da raiz, com a pilha já saudável e o Chromium do laboratório disponível, execute o bloco completo. A sessão fictícia é criada em memória. O navegador aceita apenas os caminhos de leitura listados e o seletor de perfil. A tentativa cruzada usa somente Consultar. Nenhuma decisão é enviada.

```sh
(
. ./env.sh
node --input-type=module <<'JS'
import {chromium} from './.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
const base='http://127.0.0.1:4173'
const start=performance.now()
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try {
 const page=await browser.newPage({serviceWorkers:'block'})
 page.setDefaultTimeout(8000)
 await page.route('**/*',r=>{
   const req=r.request(),u=new URL(req.url()),path=u.pathname
   if(u.origin!==base)return r.abort()
   if(req.method()==='GET' && (['/','/api/health'].includes(path)||path.startsWith('/assets/')))return r.continue()
   if(req.method()==='POST'){
     const b=req.postDataJSON()
     if(path==='/api/session/Lia' ||
       (['/api/backlog/Aurora','/api/backlog/Boreal'].includes(path)&&b.action==='Consultar') ||
       (path==='/api/jobs/Aurora'&&b.action==='listar'))return r.continue()
   }
   return r.abort()
 })
 await page.goto(base)
 const login=page.waitForResponse(base+'/api/session/Lia')
 const backlog=page.waitForResponse(base+'/api/backlog/Aurora')
 await page.getByLabel(/PERFIL LOCAL/).selectOption('Lia')
 const response=await backlog
 assert.equal(response.status(),200)
 const {items,jobs}=await response.json()
 console.log(Object.values(items).map(es=>[es.at(-1).code,es.at(-1).version,es.at(-1).state]))
 console.log(jobs.map(j=>[j.code,j.state,j.attempts,j.errors.length]))
 const events=items.D02
 assert.equal(events.length,9)
 const canonical=x=>Array.isArray(x)?x.map(canonical):x && typeof x==='object'?
   Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x
 for(const [i,e] of events.entries()){
   const {hash,...body}=e
   const json=JSON.stringify(canonical(body)).replace(/[^\x00-\x7f]/g,
      c=>'\\u'+c.charCodeAt(0).toString(16).padStart(4,'0'))
   assert.equal(createHash('sha256').update(json).digest('hex'),hash)
   assert.equal(e.version,i+1)
   assert.equal(e.reviewedVersion,i)
   assert.equal(e.reviewedHash,i?events[i-1].hash:null)
   assert.equal(e.project,'Aurora')
   console.log(e.version,e.actor,e.action,e.state,e.hash.slice(0,12))
 }
 const last=events.at(-1)
 assert.equal(last.role,'QA')
 assert.equal(last.source,'QA')
 assert.equal(last.action,'Devolver')
 assert.equal(last.state,'Devolvida')
 console.log(last.reason,last.invalidated,last.utc)
 const list=page.waitForResponse(base+'/api/jobs/Aurora')
 await page.locator('[data-code="D02"]').click()
 assert.equal((await list).status(),200)
 await page.locator('ol').getByText('Motivo · '+last.reason,{exact:true}).waitFor()
 const statuses=await page.evaluate(async token=>{
   const read=async (project,csrf)=> (await fetch('/api/backlog/'+project,{
     method:'POST',headers:{'Content-Type':'application/json','X-Lab':'1','X-CSRF':csrf},
     body:JSON.stringify({action:'Consultar'})})).status
   return [await read('Boreal',token),await read('Aurora','invalido')]
 },(await (await login).json()).csrf)
 assert.deepEqual(statuses,[403,403])
 console.log('Projeto e CSRF',statuses,'Total ms',Math.round(performance.now()-start))
} finally {await browser.close()}
JS
)
```

## Superfícies e limites de confiança

- Navegação em apps/web/main.jsx → Catalog.jsx → Queue.jsx → Board.jsx e Jobs.jsx. Visão geral, Demandas, Minha fila, Agentes, Conhecimento, Versões e Suporte. metrics.mjs deriva o recorte em America/Sao_Paulo. Jobs e eventos de negócio têm estados separados. A tela Versões lista estados, a janela de publicação é outro processo.
- Proxy Node em apps/web/server.js → FastAPI em apps/api/main.py. GET / e /assets/* entregam a aplicação. GET /api/health consulta heartbeat. POST /api/session/{person} seleciona perfil sem senha. Sessão em memória de uma hora com cookie HttpOnly SameSite Strict, origem local, X-Lab e X-CSRF após seleção. Reiniciar a API perde sessões. O seletor não autentica uma pessoa real.
- POST /api/catalog/{project} trata state, get, export, search, draft, approve e open. As fontes aprovadas são fixadas ao abrir atividades. POST /api/backlog/{project} usa Consultar ou comandos da [matriz](../../tecnica/transicoes.md). POST /api/jobs/{project} permite listar, solicitar, pausar, retomar, cancelar, reprocessar e propor rascunho. POST /api/defects/{project} registra relato pós-publicação. Só sessão, Consultar e listar foram chamados nesta rodada além dos GETs. A origem e o papel são verificados pelo servidor.
- apps/api/db.py e init.sql ligam o serviço ao PostgreSQL lab. Alembic em apps/api/migrations/versions passa por 0001 heartbeat, 0002 projects/modules/members/ledger, 0003 demand_events, 0004 queue_members, 0005 jobs e 0006 defects. Em leitura, app sem superusuário nem bypass, zero eventos visíveis sem contexto. RLS habilitada e forçada nessas oito tabelas de negócio. heartbeat e alembic_version sem RLS. O proprietário do esquema ainda pode administrar políticas. Projeto não equivale a organização.
- apps/api/jobs.py fixa ficha, versão, hash e documentos. scheduler.py reserva com trava e SKIP LOCKED, posse de oito segundos renovada e token exigido na entrega. Duas vagas comuns e uma de emergência. Três tentativas com esperas de 2 e 4 s. Escopo técnico do agendador atravessa projetos, sem vínculo de decisão humana. apps/worker/main.py executa providers.py e agents.py. Analista, arquiteto, líder técnico, programador, QA, documentador, implantação, suporte e conhecimento são simulados. Somente Analista admite sugestão local opcional. Atraso artificial de cerca de 6 s. O laço atual aguarda 1 s, diferente dos 5 s citados no guia antigo.
- fixtures/fluxo.py e isolado.py usam comandos locais e oráculo separado. Na execução e37c934b98, master 5203204, D01-v1 a53add8, D02-v1 4da2c00, D02-v2 e homologacao cdacec6, D02-v3 313eba1. Versões da fixture não são versões do backlog. Em especial, o aceite da D01 nesse Git não autoriza D01 v2 no portal.
- fixtures/versoes/janela.py serve GET e POST / em 127.0.0.1:4188. release.py trata manifesto, regressão, autorização por digest, ponteiro, retorno, incidente e reconciliação em arquivos locais. No ensaio dac19bdb24db487db53826b127deff7f os ZIPs semanais e emergenciais conferiram com os digests registrados 2d67913ea883… e d6e984d39089…. Os três SQLite abertos com mode=ro e immutable=1 passaram em integrity_check. Dump lógico de backup e restaurado igual a 37852882f2ef452f04e647e6a3a8544eaae001594f68b25ca03c88b55aa9dbf8, ensaio alterado a457376435ca…. São evidências antigas rechecadas. O HTML da triagem em .local/triagem09 é relatório estático.

## Reprodução complementar e medições

Amostras únicas de diagnóstico, sem objetivo de benchmark. GET de saúde retornou HTTP 200 com api, database e worker ok em 14 ms. GET da janela retornou 200 em 6 ms. Chromium levou 1.138 e 1.104 ms em duas execuções, incluindo inicialização. node tests/metrics.mjs passou em 215 e 116 ms. Leitura e cálculo sobre ZIPs e SQLite levaram 88 ms. Os sete módulos abaixo tiveram prefixos SHA-256 coincidentes entre disco e imagem da API, sem provar equivalência do restante da árvore.

```sh
pwd -P
git rev-parse --show-toplevel
GIT_OPTIONAL_LOCKS=0 git status --short -uall
git ls-files | wc -l
git ls-files -o --exclude-standard | wc -l
git rev-parse --verify HEAD  # falhou como esperado, não há commit
./lab doctor && ./lab status
curl --noproxy '*' -sS -w ' %{http_code} %{time_total}\n' http://127.0.0.1:4173/api/health
curl --noproxy '*' -sS -o /dev/null -w '%{http_code} %{time_total}\n' http://127.0.0.1:4188/
(
. ./engine.sh
dc11(){ docker compose --env-file /dev/null -f compose.yaml -p forgeia-lab exec -T "$@"; }
time node tests/metrics.mjs
dc11 db postgres --version
dc11 api python -V
dc11 web node -v
dc11 api python -B -c 'import importlib.metadata as m; print([(p,m.version(p)) for p in ("fastapi","alembic","psycopg","uvicorn","pydantic")])'
dc11 web node -e 'for(let x of ["react","react-dom","vite"]) console.log(x,require(x+"/package.json").version)'
dc11 db psql -X -w -U app -d lab -v ON_ERROR_STOP=1 <<'SQL'
BEGIN READ ONLY;
SELECT current_user,current_database(),current_setting('transaction_read_only'),version_num FROM alembic_version;
SELECT rolbypassrls,rolsuper FROM pg_roles WHERE rolname=current_user;
SELECT relname,relrowsecurity,relforcerowsecurity FROM pg_class WHERE relnamespace='public'::regnamespace AND relkind='r' ORDER BY 1;
SELECT count(*) AS sem_contexto FROM demand_events;
ROLLBACK;
SQL
dc11 api python -B -c 'from backlog import MATRIX
import sys
doc={tuple(map(str.strip,line.strip().strip("|").split("|"))) for line in sys.stdin if line.startswith("| ") and not line.startswith("| Origem")}
code={(*k,*v) for k,v in MATRIX.items()}
print(len(doc),len(code),len(doc^code));assert code==doc' < docs/transicoes.md
dc11 api sha256sum backlog.py agents.py catalog.py jobs.py scheduler.py providers.py worker/main.py
shasum -a 256 apps/api/{backlog,agents,catalog,jobs,scheduler,providers}.py apps/worker/main.py
)
```

Para conferir os artefatos preservados sem iniciar os ensaios de escrita, use o bloco a seguir.

```sh
git -C fixtures/execucoes/e37c934b98/clientes branch -v
python3 -IB - <<'PY'
import sqlite3,hashlib,json,pathlib
r=pathlib.Path('.local/versoes08/dac19bdb24db487db53826b127deff7f')
for folder in [r,r/'suporte']:
 for p in sorted(folder.glob('*.json')):
  s=json.loads(p.read_text())
  if s['fase']=='publicada':
   key=s['atual']['digest']
   assert hashlib.sha256((folder/(key+'.zip')).read_bytes()).hexdigest()==key
   print(key,s['atual']['manifesto']['demandas'])
for name in ['backup','restaurado','ensaio']:
 db=sqlite3.connect(f'file:{r}/banco/{name}.db?mode=ro&immutable=1',uri=True)
 print(name,db.execute("PRAGMA integrity_check").fetchone(),hashlib.sha256("\n".join(db.iterdump()).encode()).hexdigest())
 db.close()
PY
```

Não executar aqui ./lab up, ./lab test, ./lab test-jobs, tests/portal.mjs, tests/recovery.py, tests/catalog.py ou ensaios 07–09. Podem migrar, inserir, alterar serviços ou produzir arquivos. Mesmo os testes transacionais podem avançar sequências. A leitura não suspendeu a atualização normal de heartbeat pelo worker.

## Falhas históricas e plano de recuperação

O histórico relata navegador integrado indisponível, extração travada do Chromium, sockets Colima obsoletos, saída 137 durante retomada, perda de posse do worker e CSV contendo C002. As referências locais a IDs de execução, portas e navegador são frágeis. A disponibilidade atual não demonstra recuperação após desastre.

**Proposta, não executada.** Primeiro preservar a árvore em cópia local autorizada com manifesto de hashes, incluindo evidências de fixtures e estados de versão em separado. Excluir credenciais, sockets, caches e discos ativos. Não copiar pgdata em uso como backup lógico. Registrar a revisão, políticas, extensões, sequências e contagens por projeto em snapshot consistente. Antes de extrair dados, verificar se existe papel autorizado capaz de exportar todas as linhas sob FORCE RLS. Sem cobertura demonstrável, parar. Não desativar RLS nem elevar privilégios.

Prever pg_dump 17 em formato custom, com integridade SHA-256 e retenção local restrita. Restaurar em outro projeto Compose, outro volume vazio, rede interna sem portas e banco lab_restore exclusivo, sem worker, bootstrap, fixtures ou migração automática. Validar que origem e destino têm nomes, volumes e identificadores distintos. Preservar papéis e propriedade por mapeamento previamente aprovado, sem importar segredos. Usar pg_restore com interrupção no primeiro erro e sem limpeza. Comparar revisão 0006, contagens, sequências, hashes, aprovações, gatilhos e RLS. Repetir consulta D02 e negativas entre projetos na cópia. Registrar tempos e desvios. Não substituir a origem nem promover a cópia.

## Divisões propostas e dependências futuras

Manter o monólito modular FastAPI, psycopg, Alembic, React e worker Python. Isolar internamente identidade e escopo, catálogo e versões do DNA, política de transição pura, repositório de eventos, agendamento e posse, provedores de sugestão, evidências de QA e publicação, consultas dos painéis. Interfaces pequenas para relógio, repositório, provedor e armazenamento de pacotes permitem testes em memória. O domínio conserva a decisão humana, a versão esperada e a idempotência. Nenhuma divisão implementada.

O roteiro numerado 12–30 não consta nos documentos ou arquivos de projeto encontrados. Não há base para atribuir entregas a esses números. Mapa provisório de dependências, sem ordem de execução autorizada:

- Identidade e organização → escopo transacional → políticas e testes cruzados → catálogo, backlog e painéis.
- DNA fixado + ficha versionada → aprovação de Produto e plano → trabalho isolado → revisão por outra pessoa → integração → QA independente.
- QA e documentação revisada + dependências resolvidas → seleção de SHAs → manifesto e digest → regressão → autorização humana → ponteiro.
- Publicação identificável → incidente → autorização específica → correção isolada → revisão e QA emergencial → autorização separada → reconciliação.
- Cópia restaurável e linha de base protegida precedem mudanças persistentes. Rótulos humanos precedem comparação assistida. Cada etapa numerada depende do roteiro oficial para ser detalhada.
