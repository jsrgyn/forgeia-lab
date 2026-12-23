#!/bin/sh
# Exercita o navegador real e verifica a coleta de processos filhos no laboratório.
set -eu
. ./engine.sh
runner=forgeia33-simulation-tools67-1
test "$(docker inspect -f '{{.HostConfig.Init}} {{.HostConfig.NetworkMode}} {{.HostConfig.PidsLimit}}' "$runner")" = 'true none 512'
docker exec -i forgeia33-simulation-api-1 python -B - <<'PY'
from io import BytesIO
from PIL import Image
from marketing70 import render
for i in range(6):
    result = render(f'<h1>Exemplo {i}</h1>', [dict(action='screenshot')])
    assert result['ok'] and Image.open(BytesIO(result['png'])).width == 390, i
PY
docker exec "$runner" sh -ec '
    for i in 1 2 3 4 5; do
        if ! grep -h "^State:" /proc/[0-9]*/status | grep -q zombie; then
            echo "Seis PNGs de 390 px, nenhum processo zumbi"
            exit 0
        fi
        sleep 1
    done
    exit 1'
