set -eu
root=$(pwd -P)
[ "$root" = /Volumes/MyDisc/Projetos/forgeia-lab ] || exit 1
export PATH="/opt/homebrew/opt/docker/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin"
export HOME="$root/.l" DOCKER_CONFIG="$root/.local/docker" COLIMA_HOME="$root/.l/.colima" TMPDIR="$root/.local/tmp/"
unset DOCKER_HOST DOCKER_CONTEXT DOCKER_TLS_VERIFY DOCKER_CERT_PATH SSH_AUTH_SOCK
