. ./env.sh
export DOCKER_CONTEXT=colima-forgeia-lab
sock="$COLIMA_HOME/forgeia-lab/docker.sock"
[ -S "$sock" ] && [ "$(docker context inspect "$DOCKER_CONTEXT" --format '{{.Endpoints.docker.Host}}')" = "unix://$sock" ] || { echo 'Socket exclusivo indisponível'; exit 1; }
