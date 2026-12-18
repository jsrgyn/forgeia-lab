#!/bin/sh
set -eu
. ./engine.sh
project="forgeia-ciclo-units$(date +%s)"
echo "$project"
unit30(){
 docker compose -p "$project" --env-file /dev/null -f compose.yaml -f compose.ciclo.yaml "$@"
}
original29(){
 docker compose -p forgeia-ciclo-src --env-file /dev/null -f compose.yaml -f compose.ciclo.yaml "$@"
}
restore29(){
 unit30 stop
 original29 start --wait web
}
test -z "$(docker volume ls -q --filter name="${project}_pgdata")"
unit30 up -d --wait db
unit30 run --rm --no-deps migrate
trap restore29 EXIT
original29 stop web
unit30 up -d --wait web api worker
python3 -B tests/ciclo30.py
node tests/tela30.mjs
