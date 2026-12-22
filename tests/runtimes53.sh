#!/bin/sh
# Isolamento, execução de exemplos, troca de lock e importação do relatório na API e no QA.
set -eu
. ./engine.sh
sh lab53 run | tail -1
report=$(ls -t "$root"/.local/share/53/report-*.json | head -1)
python3 -B - <<'PY'
import json,shutil,sys
sys.path.insert(0,'.')
import runtimes53 as r
from pathlib import Path
tmp=Path('.local/tmp/lock53');shutil.rmtree(tmp,ignore_errors=True);shutil.copytree(r.FIX,tmp)
(tmp/'requirements.lock').write_text('requests==0.0.0 # alterado\n')
r.FIX=tmp
cases,_=r.runtime_jobs('Python',r.RUNTIMES['Python'],'Aurora')
assert len(cases)==1 and cases[0]['status']=='bloqueado' and cases[0]['kind']=='lock',cases
print('Lock alterado bloqueou a execução Python OK')
PY
python3 - "$report" > "$root/.local/tmp/runtimes53-head.py" <<'PY'
import base64,glob,json,os,sys
lock=json.load(open('fixtures/runtimes53/project.json'))['Aurora']['Python']['sha256']
files={os.path.basename(f):base64.b64encode(open(f,'rb').read()).decode() for f in glob.glob('fixtures/runtimes53/*')}
print('import json,base64')
print('REPORT=json.loads(base64.b64decode(%r))'%base64.b64encode(open(sys.argv[1],'rb').read()).decode())
print('REPORT_LOCK=%r'%lock)
print('FILES=%r'%files)
PY
cat "$root/.local/tmp/runtimes53-head.py" tests/runtimes53.py | docker exec -i "forgeia33-${FORGEIA_ENV:-simulation}-api-1" python -
