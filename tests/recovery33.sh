#!/bin/sh
set -eu
. ./engine.sh
base=forgeia33-simulation
db=$base-db-1
worker=$base-worker-1
api=$base-api-1
for service in "$db" "$worker" "$api"; do
  test "$(docker inspect "$service" --format '{{index .Config.Labels "com.docker.compose.project"}}')" = "$base"
done
url=http://127.0.0.1:4232/api
status(){ curl -qsS --max-time 8 -o /dev/null -w '%{http_code}' "$url/$1"; }
test "$(status readiness)" = 200
trap 'docker start "$db" "$worker" >/dev/null' EXIT
docker stop "$db"
test "$(status liveness)" = 200
test "$(status readiness)" = 503
echo 'Banco parado, liveness 200 e readiness 503'
docker start "$db"
docker restart "$worker"
for attempt in $(seq 1 40); do
  if [ "$(status readiness)" = 200 ] && [ "$(docker inspect "$worker" --format '{{.State.Health.Status}}')" = healthy ]; then
    echo 'Worker saudável e readiness 200'
    trap - EXIT
    exit 0
  fi
  sleep 1
done
exit 1
