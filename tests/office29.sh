#!/bin/sh
set -eu
. ./engine.sh
project="forgeia-ciclo-office$(date +%s)"
echo "$project"
office29(){
 docker compose -p "$project" --env-file /dev/null -f compose.yaml -f compose.ciclo.yaml -f compose.test29.yaml "$@"
}
original29(){
 docker compose -p forgeia-ciclo-src --env-file /dev/null -f compose.yaml -f compose.ciclo.yaml "$@"
}
restore29(){
 office29 stop
 original29 start --wait web
}
test -z "$(docker volume ls -q --filter name="${project}_pgdata")"
office29 up -d --wait db
office29 run --rm --no-deps migrate
trap restore29 EXIT
original29 stop web
office29 up -d --wait web api worker
node tests/tela29.mjs
