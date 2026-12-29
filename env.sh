set -eu
root=$(pwd -P)
[ "$root" = /Volumes/Dados/johnathansilvaresende/projetos/my/forgeia-lab ] || exit 1
export PATH="/opt/homebrew/opt/docker/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin:$root/.local/bin"
export HOME="$root/.l" DOCKER_CONFIG="$root/.local/docker" COLIMA_HOME=/Volumes/Dados/johnathansilvaresende/.forgeia TMPDIR="$root/.local/tmp/"
unset DOCKER_HOST DOCKER_CONTEXT DOCKER_TLS_VERIFY DOCKER_CERT_PATH SSH_AUTH_SOCK
