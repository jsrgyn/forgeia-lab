set -eu
. ./engine.sh
cycle25(){
 docker compose -p forgeia-ciclo-src --env-file /dev/null -f compose.yaml -f compose.ciclo.yaml "$@"
}
cycle25 stop worker
trap 'cycle25 start --wait worker' EXIT
rc=0
cycle25 run --rm -T --no-deps worker python -B - < tests/crash25.py || rc=$?
test "$rc" = 73
echo "Worker descartável interrompido com saída $rc"
cycle25 start --wait worker
trap - EXIT
sh lab-ciclo test recover25
