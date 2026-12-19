#!/bin/sh
set -eu
. ./engine.sh
project=forgeia33-simulation
from=${project}_pgdata
db=$project-db-1
copy=forgeia33-restore-$(date +%s)
test "$(docker volume inspect "$from" --format '{{index .Labels "com.docker.compose.project"}}')" = "$project"
test "$(docker inspect "$db" --format '{{index .Config.Labels "com.docker.compose.project"}}')" = "$project"
pg=$(docker inspect "$db" --format '{{.Image}}')
old=sha256:939d72b0a1a99f790ccf8054c758bc84d05dbfe6302558c43d36fceef7fc564a
docker image inspect "$old" >/dev/null
test ! "$(docker volume ls -q --filter name="^$copy$")"
docker volume create "$copy"
trap 'docker start "$db" >/dev/null' EXIT
docker stop "$db"
test -z "$(docker ps -q --filter volume="$from")"
docker run --rm --network none --read-only --user postgres --cap-drop ALL --security-opt no-new-privileges \
  -v "$from:/source:ro" -v "$copy:/var/lib/postgresql/data" --entrypoint sh "$pg" -ec '
  set -o pipefail
  test ! -f /source/postmaster.pid
  test -z "$(ls -A /var/lib/postgresql/data)"
  tar -C /source -cf - . | tar -C /var/lib/postgresql/data -xf -
  diff -qr /source /var/lib/postgresql/data'
docker start "$db"
trap - EXIT
docker run -d --name "$copy" --network none --user postgres --cap-drop ALL --security-opt no-new-privileges \
  -v "$copy:/var/lib/postgresql/data" "$pg" >/dev/null
trap 'docker stop "$copy" >/dev/null' EXIT
for i in $(seq 1 20); do
  if docker exec "$copy" pg_isready -U postgres -d lab; then break; fi
  sleep 1
done
folder="$root/.local/share/33/simulation"
docker run --rm --network "container:$copy" --read-only --cap-drop ALL --security-opt no-new-privileges \
  -v "$folder/app:/run/secrets/app:ro" -e PGHOSTADDR=127.0.0.1 -e FORGEIA_ENV=simulation \
  -e FORGEIA_TARGET="$(cat "$folder/target")" -e FORGEIA_PORT=4232 -e FORGEIA_SIMULATION=local \
  -e FORGEIA_NETWORK=internal -e FORGEIA_ENSAIO=ciclo "$old" python -c '
from main import health
from db import connect
from backlog import context,dict_row
assert health()["database"]=="ok"
with connect() as conn:
    c=conn.cursor(row_factory=dict_row)
    context(c,"Aurora","Ana")
    assert c.execute("SELECT count(*) n FROM demand_events WHERE code=%s",("D02",)).fetchone()["n"]==9
print("Imagem 32 leu a cópia 33 e nove eventos de D02")'
