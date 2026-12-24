#!/bin/sh
set -eu
. ./engine.sh
[ "$(docker info --format '{{.Name}}')" = colima-forgeia-lab ] || exit 1
out=$(mktemp -d "$root/.local/tmp/reg79.XXXXXX")
echo "$out"
failed=0
start=$(date +%s)
if python3 -B tests/service40.py >"$out/service40.log" 2>&1; then result=OK; else result=FALHA; failed=1; fi
echo "service40 $result $(($(date +%s)-start))s" | tee -a "$out/results"
for name in webhooks41 mcp43 bi52 api59 central60 gateway61 text62 image63 video64 documents66 tech67; do
  start=$(date +%s)
  if docker exec -i forgeia33-simulation-api-1 python -B -u - < "tests/$name.py" > "$out/$name.log" 2>&1; then result=OK; else result=FALHA; failed=1; fi
  echo "$name $result $(($(date +%s)-start))s" | tee -a "$out/results"
done
exit "$failed"
