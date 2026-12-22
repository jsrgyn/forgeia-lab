#!/bin/sh
# Executa o runner isolado (v1 com defeito semeado, v2 corrigida, desempenho) e passa os resultados ao teste da API.
set -eu
. ./engine.sh
v1=$(sh qa50 api v1); v2=$(sh qa50 api v2); perf=$(sh qa50 perf v2 3 4)
{ printf "import json\nRUNS=json.loads(r'''{\"v1\":%s,\"v2\":%s,\"perf\":%s}''')\n" "$(cat "$v1")" "$(cat "$v2")" "$(cat "$perf")"
  cat tests/qa50.py; } | docker exec -i "forgeia33-${FORGEIA_ENV:-simulation}-api-1" python -
