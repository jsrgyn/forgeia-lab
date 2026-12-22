#!/bin/sh
# Teste de métricas e execução Python isolada do relatório reprodutível.
set -eu
. ./engine.sh
out="$root/.local/tmp/bi52.out"
docker exec -i "forgeia33-${FORGEIA_ENV:-simulation}-api-1" python - < tests/bi52.py > "$out"
grep -v '^JOB=' "$out"
image=$(cat "$root/.local/share/33/python.id")
grep '^JOB=' "$out" | cut -c5- | docker run --rm -i --network none --read-only --tmpfs /tmp:size=8m --cap-drop ALL \
  --security-opt no-new-privileges:true --pids-limit 32 --memory 128m --cpus 0.5 --user 10001:10001 "$image" \
  timeout 20 python bi52job.py > "$root/.local/tmp/bi52-isolado.json"
python3 - "$root/.local/tmp/bi52-isolado.json" <<'PY'
import json,sys
d=json.load(open(sys.argv[1]))
got={r['sector']:(r['rework']['value'],r['approval']['hours']) for r in d['results']}
assert got=={'Técnico':(0.6667,12.0),'QA':(0.5,15.0)},got
assert '| QA | 0.5000 | 1 | 2 | 15.0000 | 0 |' in d['report']
open(sys.argv[1].replace('.json','.md'),'w').write(d['report'])
print('Python isolado sem rede reproduziu as referências. Conjunto',d['dataset'][:12],'relatório em .local/tmp/bi52-isolado.md')
PY
echo "R · indisponível: nenhuma imagem R instalada ou baixada"
