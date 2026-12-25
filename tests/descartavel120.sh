#!/bin/sh
# Banco descartável com o código da árvore de trabalho montado por cima da imagem: prova migração e regras sem tocar em perfil.
# Uso: sh tests/descartavel120.sh abrir [copia|vazio] | rodar <instância> <arquivo.py> | sql <instância> "<consulta>" | fechar <instância>
set -eu
. ./engine.sh
[ "$(docker info --format '{{.Name}}')" = colima-forgeia-lab ] || exit 1
umask 077; mkdir -p "$root/.local/share/120"
src=forgeia33-simulation; folder="$root/.local/share/33/simulation"
own(){ [ "$(docker inspect "$1" --format '{{index .Config.Labels "forgeia.descartavel"}}')" = 120 ] || { echo 'Instância não é descartável' >&2; exit 1; }; }
history(){ # contagem e resumo de cada tabela imutável
  for t in demand_events ledger org_events admin_log jobs; do docker exec "$1" psql -XAt -U postgres -d lab -c "select '$t',count(*),md5(coalesce(string_agg(md5(t::text),'' order by md5(t::text)),'')) from $t t"; done
}
srv(){ # instância, argumentos do docker run...
  pg=$1; shift; code="$root/.local/share/120/$pg.src"
  # A máquina virtual só enxerga `.local/share`: o código vai por cópia, refeita a cada execução.
  mkdir -p "$code"; rsync -a --delete --exclude __pycache__ --exclude node_modules --exclude /apps/web "$root/apps" "$root/tests" "$code/"; chmod -R go+rX "$code"
  docker run --rm -i --network "container:$pg" --read-only --tmpfs /tmp --cap-drop ALL --security-opt no-new-privileges \
    -v "$code/apps/api:/srv:ro" -v "$code/apps:/apps:ro" -v "$code/tests:/tests:ro" -v "$folder/app:/run/secrets/app:ro" \
    -v "$folder/library_Aurora:/run/secrets/library_Aurora:ro" -v "$folder/library_Boreal:/run/secrets/library_Boreal:ro" -v "$root/.local/share/120/$pg.key:/run/secrets/factory_master:ro" \
    -e PYTHONDONTWRITEBYTECODE=1 -e PYTHONPATH=/srv:/apps:/tests -e PGHOSTADDR=127.0.0.1 -e FORGEIA_ENV="${ENVIRONMENT:-simulation}" -e FORGEIA_TARGET="$(cat "$folder/target")" -e FORGEIA_PORT=4232 \
    -e FORGEIA_SIMULATION=local -e FORGEIA_NETWORK=internal -e FORGEIA_ENSAIO=ciclo "$(docker inspect $src-api-1 --format '{{.Image}}')" "$@"
}
case "$1" in
 abrir)
  pg=forgeia120-$(date +%s)-$$
  head -c 32 /dev/urandom >"$root/.local/share/120/$pg.key"; chmod 444 "$root/.local/share/120/$pg.key"
  set -- "${2:-copia}"
  extra=; [ "$1" = copia ] || extra="-v $folder/app:/run/secrets/app:ro -v $folder/init.sql:/docker-entrypoint-initdb.d/01.sql:ro"
  docker run -d --rm --name "$pg" --label forgeia.descartavel=120 --network none --memory 900m --tmpfs /var/lib/postgresql/data:rw,size=1g \
    -e POSTGRES_HOST_AUTH_METHOD=trust -e POSTGRES_DB="$([ "$1" = copia ] && echo postgres || echo lab)" $extra "$(docker inspect $src-db-1 --format '{{.Image}}')" >/dev/null
  i=0; until docker exec "$pg" pg_isready -U postgres -h 127.0.0.1 >/dev/null 2>&1; do i=$((i+1)); [ $i -lt 40 ] || exit 1; sleep 1; done
  [ "$1" = vazio ] || docker exec "$src-db-1" pg_dumpall -U postgres | grep -v -E '^(CREATE|ALTER) ROLE postgres( |;)' | docker exec -i "$pg" psql -q -U postgres -d postgres -v ON_ERROR_STOP=1 >/dev/null
  before=; [ "$1" = vazio ] || before=$(history "$pg")
  srv "$pg" sh -ec 'alembic upgrade head 2>&1 | tail -4' >&2
  [ "$1" = vazio ] || { [ "$before" = "$(history "$pg")" ] && echo "Histórico idêntico antes e depois da migração: $(echo "$before" | tr '\n' ' ')" >&2 || { echo 'A migração alterou o histórico' >&2; exit 1; }; }
  echo "$pg" ;;
 rodar) own "$2"; srv "$2" python -Bu - <"$3" ;;
 sql) own "$2"; docker exec "$2" psql -XAt -U postgres -d lab -c "$3" ;;
 fechar) own "$2"; docker stop "$2" >/dev/null; rm -rf "$root/.local/share/120/$2.key" "$root/.local/share/120/$2.src"; echo "Encerrada $2" ;;
 *) exit 2 ;;
esac
