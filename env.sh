set -eu
# A raiz é a pasta deste projeto, em qualquer disco. Os arquivos abaixo provam que não é outro projeto.
root=$(pwd -P)
for marca in env.sh lab32 alvo.py compose.yaml apps/api/environment32.py; do
  [ -f "$root/$marca" ] || { echo "Esta pasta não é a raiz do ForgeIA Lab: $root. Entre na pasta do projeto e repita." >&2; exit 1; }
done
case "$root" in *:*|*,*) echo "O caminho da pasta não pode ter dois-pontos nem vírgula: $root" >&2; exit 1 ;; esac

# Onde fica a máquina virtual deste projeto. O macOS recusa endereço de socket com 104 caracteres ou mais.
vm_cabe() { vm_sock="$1/_lima/colima-forgeia-lab/ssh.sock.1234567890123456"; [ "${#vm_sock}" -lt 104 ]; }
vm_desta() { grep -Fq "location: $root/.local/share" "$1/forgeia-lab/colima.yaml" 2>/dev/null; }
vm_local=
# 1. A que start-vm registrou aqui.
if [ -s "$root/.local/vm-local" ]; then
  vm_local=$(cat "$root/.local/vm-local")
  [ -d "$vm_local/forgeia-lab" ] || vm_local=
fi
# 2. Uma .forgeia em pasta acima, desde que monte esta raiz.
if [ -z "$vm_local" ]; then
  vm_acima=$root
  while [ "$vm_acima" != / ]; do
    vm_acima=$(dirname "$vm_acima")
    if vm_desta "${vm_acima%/}/.forgeia"; then vm_local="${vm_acima%/}/.forgeia"; break; fi
  done
fi
# 3. Dentro do projeto, se já existe ou se o endereço cabe. 4. Senão, na pasta do usuário, uma por projeto.
if [ -z "$vm_local" ]; then
  vm_local="$root/.l/.colima"
  if [ ! -d "$vm_local/forgeia-lab" ] && ! vm_cabe "$vm_local"; then
    vm_local="$(eval echo "~$(id -un)")/.forgeia/$(printf %s "$root" | shasum -a 256 | cut -c1-8)"
  fi
fi
vm_cabe "$vm_local" || { echo "Caminho longo demais para a máquina virtual: $vm_local. Mova o projeto para uma pasta de caminho mais curto." >&2; exit 1; }
# Pasta copiada no mesmo computador: a máquina virtual continua sendo da original.
if [ -f "$vm_local/forgeia-lab/colima.yaml" ] && ! vm_desta "$vm_local"; then
  vm_dona=$(sed -n 's|^ *- location: \(.*\)/\.local/share/*$|\1|p' "$vm_local/forgeia-lab/colima.yaml" | head -1)
  case "$vm_local" in "$root"/*) ;; *)
    [ ! -f "$vm_dona/env.sh" ] || { echo "A máquina virtual em $vm_local é do projeto em $vm_dona. Nesta cópia, apague só o arquivo .local/vm-local para criar outra." >&2; exit 1; } ;;
  esac
fi

export PATH="/opt/homebrew/opt/docker/bin:/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin:$root/.local/bin"
export HOME="$root/.l" DOCKER_CONFIG="$root/.local/docker" COLIMA_HOME="$vm_local" TMPDIR="$root/.local/tmp/"
unset DOCKER_HOST DOCKER_CONTEXT DOCKER_TLS_VERIFY DOCKER_CERT_PATH SSH_AUTH_SOCK
