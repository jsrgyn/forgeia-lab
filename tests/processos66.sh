#!/bin/sh
set -eu
. ./engine.sh
test "$(docker info --format '{{.Name}}')" = colima-forgeia-lab
office=forgeia33-simulation-office66-1
test "$(docker inspect -f '{{.HostConfig.Init}} {{.HostConfig.NetworkMode}} {{.HostConfig.PidsLimit}}' "$office")" = 'true none 96'
docker exec -i forgeia33-simulation-api-1 python -B - <<'PY'
import documents66
for i in range(1,7):
    assert documents66.generate(dict(format='XLSX',values=[i]))['checks']['cached']==2*i
PY
docker exec "$office" sh -ec '
  for i in 1 2 3 4 5; do
    if ! grep -h "^State:" /proc/[0-9]*/status | grep -q zombie; then
      echo "Seis planilhas recalculadas, nenhum processo zumbi"
      exit 0
    fi
    sleep 1
  done
  exit 1'
