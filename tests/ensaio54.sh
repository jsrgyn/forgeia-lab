#!/bin/sh
# Etapa 54: ensaio geral. Executa os ensaios existentes em ordem, mede tempos e grava TSV sem segredos.
# Uso: sh tests/ensaio54.sh [lista de grupos]  (grupos: base fluxo portab recup ui) — padrão: todos
set -u
. ./engine.sh
test "$DOCKER_CONTEXT" = colima-forgeia-lab || { echo 'Contexto inválido'; exit 2; }
test "$(pwd)" = /Volumes/Dados/johnathansilvaresende/projetos/my/forgeia-lab || exit 2
out="$root/.local/share/33/ensaio54"; mkdir -p "$out"
run="$out/$(date +%Y%m%dT%H%M%S).tsv"
groups=${*:-base fluxo portab recup ui}
printf 'grupo\titem\tresultado\tsegundos\n' >"$run"
item(){ g=$1; n=$2; shift 2
  case " $groups " in *" $g "*) ;; *) return 0;; esac
  s=$(python3 -c 'import time;print(time.time())')
  if sh -c "$*" >"$out/last-$n.log" 2>&1; then r=OK; else r=FALHOU; fi
  e=$(python3 -c "import time;print(round(time.time()-$s,1))")
  printf '%s\t%s\t%s\t%s\n' "$g" "$n" "$r" "$e" | tee -a "$run"
}
sim='docker exec -i forgeia33-simulation-api-1 python -'
stg='docker exec -i forgeia33-staging-api-1 python -'
# Base: perfis, imagens iguais nos três perfis, inventário, RLS
item base saude 'for e in simulation staging production; do FORGEIA_ENV=$e sh lab32 health >/dev/null || exit 1; done'
item base mesma-imagem 'test $(for e in simulation staging production; do docker inspect forgeia33-$e-api-1 --format "{{.Image}}"; done | sort -u | wc -l) -eq 1 && test $(for e in simulation staging production; do docker inspect forgeia33-$e-web-1 --format "{{.Image}}"; done | sort -u | wc -l) -eq 1'
item base rede-interna 'for e in simulation staging production; do test "$(docker network inspect forgeia33-${e}_default --format "{{.Internal}}")" = true || exit 1; docker exec forgeia33-$e-api-1 python -c "import socket;s=socket.socket();s.settimeout(3)
try:s.connect((\"1.1.1.1\",443))
except OSError:raise SystemExit(0)
raise SystemExit(1)" || exit 1; done'
item base perfis 'python3 -B tests/profiles32.py'
item base inventario 'python3 -B tests/inventory33.py'
item base operacao "$sim < tests/operations33.py"
item base rls "$sim < tests/rls.py"
item base marketing "$sim < tests/ensaio54.py"
# Fluxo: incidente → suporte → técnico → QA → aprovação → versão simulada; MCP, REST, GraphQL, notificações
item fluxo incidente "$sim < tests/inbox42.py"
item fluxo suporte "$sim < tests/support51.py"
item fluxo tecnico-git "docker exec -i forgeia33-simulation-api-1 python -u - \$(git rev-parse HEAD) < tests/adapters46.py"
item fluxo editorial "$sim < tests/editor47.py"
item fluxo qa "sh tests/qa50.sh"
item fluxo design-aprovacao "$sim < tests/design49.py"
item fluxo bi "sh tests/bi52.sh"
item fluxo runtimes "sh tests/runtimes53.sh"
item fluxo mcp "$sim < tests/mcp43.py"
item fluxo rest-graphql 'python3 -B tests/service40.py'
item fluxo webhooks-reenvio "$sim < tests/webhooks41.py"
item fluxo email "$sim < tests/mail44.py"
item fluxo notificacoes "$sim < tests/notify45.py"
item fluxo conectores "$sim < tests/connectors39.py"
item fluxo bancos-alias "$sim < tests/databases48.py"
item fluxo homologacao-runtimes "FORGEIA_ENV=staging sh tests/runtimes53.sh"
# Portabilidade: exportação em simulação, importação/promoção em homologação, produção descartável e caminho inverso
item portab exportar 'node tests/tela36.mjs'
item portab pacotes 'python3 -B tests/portable36.py $(ls -t .local/ciclo/fluxo-*.zip | head -1) $(ls -t .local/ciclo/fabrica-*.zip | head -1)'
item portab rejeicao "$sim < tests/reject36.py"
item portab promover-homologacao 'python3 -B tests/promotion37.py $(ls -t .local/ciclo/fabrica-*.zip | head -1)'
item portab negativos "$stg < tests/negative37.py"
item portab producao-descartavel 'sh tests/offline37.sh'
item portab tela-promocao 'node tests/tela37.mjs $(ls -t .local/ciclo/fabrica-*.zip | head -1)'
# Recuperação: falha de banco/worker com retomada, backup cifrado, restauração e cópia higienizada
item recup falha-worker 'sh tests/recovery33.sh'
item recup backup 'FORGEIA_ENV=simulation sh recovery38 backup > .local/tmp/b54.json'
item recup controles 'FORGEIA_ENV=simulation sh recovery38 test $(python3 -c "import json;print(json.load(open(\".local/tmp/b54.json\"))[\"ref\"])")'
item recup restaurar 'FORGEIA_ENV=simulation sh recovery38 restore $(python3 -c "import json;print(json.load(open(\".local/tmp/b54.json\"))[\"ref\"])")'
item recup higienizar 'FORGEIA_ENV=simulation sh recovery38 sanitize $(python3 -c "import json;print(json.load(open(\".local/tmp/b54.json\"))[\"ref\"])")'
item recup saturacao 'python3 -B - <<"PY"
import json,urllib.request as u
from urllib.error import HTTPError
codes=[]
for i in range(40):
    r=u.Request("http://127.0.0.1:4232/api/session/Carla",data=b"{}",headers={"Content-Type":"application/json","Origin":"http://127.0.0.1:4232","X-Lab":"1"})
    try:codes.append(u.urlopen(r,timeout=5).status)
    except HTTPError as e:codes.append(e.code);retry=e.headers.get("Retry-After")
assert 429 in codes and codes.count(200)<=30 and retry=="60",codes
print("Logins aceitos",codes.count(200),"recusados 429",codes.count(429),"Retry-After",retry)
PY
rc=$?; sleep 61; exit $rc'
# Interface 390 px: escritório móvel, TV, painéis
for t in tela32 tela34 tela35 tela38 tela39 tela40 tela41 tela42 tela43 tela44 tela45 tela46 tela47 tela48 tela49 tela50 tela51 tela52 tela53 metrics; do
  # O portal limita 30 logins por minuto (operations33). Pausa para não confundir controle com regressão.
  case " $groups " in *" ui "*) sleep 15;; esac
  item ui "$t" "node tests/$t.mjs"
done
echo "Registro: $run"
grep -c "	OK	" "$run" | sed 's/^/OK: /'; grep "	FALHOU	" "$run" || true
