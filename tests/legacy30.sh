#!/bin/sh
set -eu
. ./engine.sh
legacy30(){
 project="forgeia-t12-bf63e0269687-$1"
 shift
 docker compose -p "$project" --env-file /dev/null -f compose.yaml -f compose.12.yaml "$@"
}
for kind in copy src; do
 project="forgeia-t12-bf63e0269687-$kind"
 for service in db api;do
  test "$(docker inspect "$project-$service-1" --format '{{index .Config.Labels "com.docker.compose.project"}}')" = "$project"
 done
done
trap 'legacy30 copy stop api db; legacy30 src stop api db' EXIT
legacy30 copy start --wait db api
legacy30 copy exec -T api python -B - <tests/check12.py >.local/ciclo/copy12-final.log
grep 'Aurora .*False' .local/ciclo/copy12-final.log
legacy30 copy stop api db
legacy30 src start --wait db api
legacy30 src exec -T api python -B - <tests/check12.py >.local/ciclo/src12-final.log
legacy30 src exec -T api python -B - <tests/selection12.py
