#!/bin/sh
set -eu
. ./engine.sh
base="$root/.local/share/33"
dir=$(mktemp -d "$base/fixture37-XXXXXX")
openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out "$dir/test.key"
openssl pkey -in "$dir/test.key" -pubout -out "$dir/test.pub"
chmod 444 "$dir/test.pub"
for env in staging production; do
  name="forgeia37-$env-${dir##*/}"
  docker run -d --name "$name" --network none --read-only --tmpfs /tmp --tmpfs /transfer:uid=10001,gid=10001 \
    --cap-drop ALL --security-opt no-new-privileges --pids-limit 32 --memory 192m --cpus 0.5 \
    -e FORGEIA_ENV="$env" -e FORGEIA_TARGET="$(cat "$base/$env/target")" -e FORGEIA_PORT="$([ "$env" = staging ] && echo 4233 || echo 4234)" \
    -e FORGEIA_NETWORK=internal -e FORGEIA_ENSAIO=ciclo -v "$dir/test.pub:/run/secrets/approver:ro" \
    -v "$base/$env/export_key:/run/secrets/export_key:ro" \
    -v "$base/staging/export_pub:/run/secrets/trust_staging:ro" \
    -v "$base/production/export_pub:/run/secrets/trust_production:ro" \
    "$(cat "$base/python.id")" sleep 150 >/dev/null
done
trap 'docker stop "forgeia37-staging-${dir##*/}" "forgeia37-production-${dir##*/}" >/dev/null' EXIT
python3 -B - "$dir" <<'PY'
from pathlib import Path
import sys,json,subprocess,base64
folder=Path(sys.argv[1])
def run(env,code,body,reject=False):
    r=subprocess.run(['docker','exec','-i','forgeia37-'+env+'-'+folder.name,'python','-c',code],
        input=json.dumps(body).encode(),capture_output=True)
    if reject:
        assert r.returncode!=0
        return
    if r.returncode:raise ValueError(r.stderr[-250:])
    return json.loads(r.stdout)
cmd='import runpy;runpy.run_module("offline37",run_name="__main__")'
source=run('staging','''import portable,json,base64
x='obj-'+'a'*24
items={x:dict(id=x,type='Regras',data=dict(rule='Ensaio'),version=1,label='Ensaio',requires=[],sensitivity='Interna')}
print(json.dumps(dict(zip=base64.b64encode(portable.package(items,'Aurora',[x])).decode())))''',{})
for env in ['production','staging']:
    req=dict(project='Aurora',op='preview',choices={},bindings={},**source)
    plan=run(env,cmd,req)['plan']
    sig=subprocess.check_output(['openssl','dgst','-sha256','-sign',str(folder/'test.key')],
            input=json.dumps(plan,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode())
    req.update(op='apply',approval=base64.b64encode(sig).decode())
    run(env,cmd,dict(req,project='Boreal'),True)
    assert run(env,cmd,req)['count']==1
    source=run(env,cmd,dict(project='Aurora',op='export'))
    print(env,'destino trocado recusado e confirmação sintética verificada')
PY
