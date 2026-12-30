. ./env.sh
export DOCKER_CONTEXT=colima-forgeia-lab
sock="$COLIMA_HOME/forgeia-lab/docker.sock"
[ -S "$sock" ] && [ "$(docker context inspect "$DOCKER_CONTEXT" --format '{{.Endpoints.docker.Host}}')" = "unix://$sock" ] || { echo 'Socket exclusivo indisponível'; exit 1; }
# Banco com a busca por significado, quando já construído. As ferramentas antigas também migram até o esquema atual.
[ ! -s "$root/.local/share/33/db.id" ] || export BANCO_IMAGEM="$(cat "$root/.local/share/33/db.id")"
