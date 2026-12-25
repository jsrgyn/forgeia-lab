#!/bin/sh
# Etapa 118: monta uma cópia só com os arquivos do Git (índice), compila as imagens sem rede a partir dela
# e aplica todas as migrações em um banco vazio, sem rede e descartável. Não altera nenhum perfil.
# Uso: sh tests/limpa118.sh   (antes, `git add` do que deve entrar na conferência)
set -eu
. ./engine.sh
[ "$(docker info --format '{{.Name}}')" = colima-forgeia-lab ] || exit 1
mkdir -p .local/tmp; work=$(mktemp -d "$PWD/.local/tmp/limpa118.XXXXXX"); pg=forgeia118-vazio-$(date +%s)
end(){ docker stop "$pg" >/dev/null 2>&1 || true; rm -rf "$work"; }
trap end EXIT
git checkout-index -a --prefix="$work/"
echo "Cópia limpa: $(find "$work" -type f | wc -l | tr -d ' ') arquivos do Git"
python3 -B "$work/tests/docs118.py"
python3 -B - "$work" <<'P'
import ast,sys
from pathlib import Path
n=0
for p in Path(sys.argv[1]).rglob('*.py'):
    if 'fixtures' in p.parts:continue   # há exemplos quebrados de propósito
    ast.parse(p.read_text(),str(p));n+=1
print(n,'arquivos Python com sintaxe válida')
P
mkdir -p "$work/.local"                       # pacotes baixados por prepare43, 63, 64 e 69: ficam fora do Git
for d in deps40 deps43 deps63 deps64 deps69; do cp -R ".local/$d" "$work/.local/"; done
(cd "$work" && docker build -q --network none -f apps/api/Dockerfile --iidfile "$work/api.id" . >/dev/null && docker build -q --network none --iidfile "$work/web.id" apps/web >/dev/null)
api=$(cat "$work/api.id"); echo "Imagens compiladas sem rede a partir da cópia"
files(){ docker run --rm --network none --read-only --entrypoint sh "$1" -c 'cd "$PWD" && find . -type f ! -path "*/__pycache__/*" -exec sha256sum {} + | sort -k2'; }
files "$api" >"$work/a.txt"; files "$(docker inspect forgeia33-simulation-api-1 --format '{{.Image}}')" >"$work/b.txt"
[ -s "$work/a.txt" ] && cmp -s "$work/a.txt" "$work/b.txt" && echo "API: $(wc -l <"$work/a.txt" | tr -d ' ') arquivos do aplicativo iguais aos da imagem em uso" || { echo "API: conteúdo diferente da imagem em uso"; diff "$work/a.txt" "$work/b.txt" | head; exit 1; }
[ "$(cat "$work/web.id")" = "$(docker inspect forgeia33-simulation-web-1 --format '{{.Image}}')" ] && echo "Imagem do portal igual à que está em uso" || echo "Imagem do portal diferente da que está em uso"
folder="$PWD/.local/share/33/simulation"
docker run -d --rm --name "$pg" --network none --tmpfs /var/lib/postgresql/data:rw,size=512m -e POSTGRES_HOST_AUTH_METHOD=trust -e POSTGRES_DB=lab \
  -v "$folder/app:/run/secrets/app:ro" -v "$folder/admin:/run/secrets/admin:ro" -v "$folder/init.sql:/docker-entrypoint-initdb.d/init.sql:ro" "$(docker inspect forgeia33-simulation-db-1 --format '{{.Image}}')" >/dev/null
i=0; until docker exec "$pg" pg_isready -U postgres -h 127.0.0.1 >/dev/null 2>&1; do i=$((i+1)); [ $i -lt 40 ] || exit 1; sleep 1; done
echo "Tabelas antes: $(docker exec "$pg" psql -U postgres lab -Atc "select count(*) from pg_tables where schemaname='public'")"
docker run --rm --network "container:$pg" --read-only --tmpfs /tmp --cap-drop ALL --security-opt no-new-privileges \
  -v "$folder/app:/run/secrets/app:ro" -v "$folder/library_Aurora:/run/secrets/library_Aurora:ro" -v "$folder/library_Boreal:/run/secrets/library_Boreal:ro" \
  -e PGHOSTADDR=127.0.0.1 -e FORGEIA_ENV=simulation -e FORGEIA_TARGET="$(cat "$folder/target")" -e FORGEIA_PORT=4232 -e FORGEIA_SIMULATION=local -e FORGEIA_NETWORK=internal -e FORGEIA_ENSAIO=ciclo \
  "$api" sh -ec 'alembic upgrade head 2>&1 | tail -3; alembic current'
echo "Tabelas depois: $(docker exec "$pg" psql -U postgres lab -Atc "select count(*) from pg_tables where schemaname='public'")"
echo "Cópia limpa OK"
