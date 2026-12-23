#!/bin/sh
# Etapa 68: retorno e reaplicação da migração 0012 (memory68) em banco descartável.
# Copia o banco da simulação com pg_dumpall (sem parar o serviço) para um Postgres sem rede,
# com dados em tmpfs, roda tests/migracao57.py com a imagem atual da API e descarta tudo ao sair.
set -eu
. ./engine.sh
project=forgeia33-simulation
db=$project-db-1
api=$project-api-1
test "$(docker inspect "$db" --format '{{index .Config.Labels "com.docker.compose.project"}}')" = "$project"
pg=$(docker inspect "$db" --format '{{.Image}}')
image=$(docker inspect "$api" --format '{{.Image}}')
copy=forgeia68-descartavel-$(date +%s)
folder="$root/.local/share/33/simulation"
docker run -d --rm --name "$copy" --network none --tmpfs /var/lib/postgresql/data:rw,size=1g \
  -e POSTGRES_HOST_AUTH_METHOD=trust -e POSTGRES_DB=postgres "$pg" >/dev/null
trap 'docker stop "$copy" >/dev/null' EXIT
for i in $(seq 1 30); do
  if docker exec "$copy" pg_isready -U postgres -h 127.0.0.1 >/dev/null 2>&1; then break; fi
  sleep 1
done
docker exec "$db" pg_dumpall -U postgres | grep -v -E '^(CREATE|ALTER) ROLE postgres( |;)' \
  | docker exec -i "$copy" psql -q -U postgres -d postgres -v ON_ERROR_STOP=1 >/dev/null
echo "Cópia descartável $copy restaurada a partir de $db"
docker run --rm -i --network "container:$copy" --read-only --cap-drop ALL --security-opt no-new-privileges \
  -v "$folder/app:/run/secrets/app:ro" -v "$folder/library_Aurora:/run/secrets/library_Aurora:ro" \
  -v "$folder/library_Boreal:/run/secrets/library_Boreal:ro" \
  -e PGHOSTADDR=127.0.0.1 -e FORGEIA68_DESCARTAVEL=1 -e FORGEIA_ENV=simulation \
  -e FORGEIA_TARGET="$(cat "$folder/target")" -e FORGEIA_PORT=4232 -e FORGEIA_SIMULATION=local \
  -e FORGEIA_NETWORK=internal -e FORGEIA_ENSAIO=ciclo "$image" sh -ec 'alembic current; alembic downgrade 0011; alembic current; alembic upgrade head; alembic current'
echo "Banco descartável encerrado; a simulação não foi alterada"
