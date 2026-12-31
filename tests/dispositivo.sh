#!/bin/sh
# Prova que a raiz e o local da máquina virtual são descobertos em qualquer pasta. Usa pastas temporárias e não chama contêiner.
# Uso: sh tests/dispositivo.sh
set -eu
fonte=$(cd "$(dirname "$0")/.." && pwd -P)
base=$(cd "$(mktemp -d /tmp/fl.XXXXXX)" && pwd -P)
trap 'rm -rf "$base"' EXIT
casa=$(eval echo "~$(id -un)")
novo() { mkdir -p "$1/apps/api"; for f in env.sh lab32 alvo.py compose.yaml apps/api/environment32.py; do cp "$fonte/$f" "$1/$f"; done; }
vm() { mkdir -p "$1/forgeia-lab"; printf 'mounts:\n  - location: %s/.local/share\n    writable: true\n' "$2" > "$1/forgeia-lab/colima.yaml"; }
onde() { (cd "$1" && sh -c '. ./env.sh; printf %s "$COLIMA_HOME"'); }
igual() { [ "$2" = "$3" ] || { echo "FALHOU $1: esperado $3, veio $2"; exit 1; }; echo "ok $1"; }
recusa() { if saida=$(onde "$2" 2>&1); then echo "FALHOU $1: aceitou $saida"; exit 1; fi; case "$saida" in *"$3"*) echo "ok $1" ;; *) echo "FALHOU $1: $saida"; exit 1 ;; esac; }

novo "$base/a"; igual 'caminho curto' "$(onde "$base/a")" "$base/a/.l/.colima"
novo "$base/com espaço"; igual 'caminho com espaço e acento' "$(onde "$base/com espaço")" "$base/com espaço/.l/.colima"
longo="$base/projetos/de/uma/pessoa/com/caminho/bem/comprido/forgeia-lab"; novo "$longo"
marca=$(printf %s "$longo" | shasum -a 256 | cut -c1-8)
igual 'caminho longo vai para a pasta do usuário' "$(onde "$longo")" "$casa/.forgeia/$marca"
igual 'carregar duas vezes dá o mesmo local' "$(cd "$longo" && sh -c '. ./env.sh; . ./env.sh; printf %s "$COLIMA_HOME"')" "$casa/.forgeia/$marca"
vm "$base/.forgeia" "$longo"; igual 'máquina já existente em pasta acima' "$(onde "$longo")" "$base/.forgeia"
igual 'máquina de outro projeto não é usada' "$(onde "$base/a")" "$base/a/.l/.colima"
mkdir "$longo/.local"; echo "$base/.forgeia" > "$longo/.local/vm-local"
cp -R "$longo" "$base/copia"; recusa 'cópia no mesmo computador é recusada' "$base/copia" 'é do projeto em'
mv "$longo" "$base/movida"; igual 'pasta movida mantém a máquina' "$(onde "$base/movida")" "$base/.forgeia"
rm -r "$base/.forgeia"; igual 'registro de outro computador é ignorado' "$(onde "$base/movida")" "$base/movida/.l/.colima"
vm "$base/a/.l/.colima" /antiga; igual 'máquina que veio dentro da pasta' "$(onde "$base/a")" "$base/a/.l/.colima"
mkdir "$base/outro"; cp "$fonte/env.sh" "$base/outro"; recusa 'outro projeto é recusado' "$base/outro" 'não é a raiz'
novo "$base/x:y"; recusa 'dois-pontos no caminho' "$base/x:y" 'dois-pontos'
( cd "$fonte" && python3 -B -c 'import alvo,git46,os;assert str(alvo.ROOT)==str(git46.ROOT)==os.getcwd()' ); echo 'ok raiz nos programas Python'
if (cd "$fonte" && git grep -nE '/Volumes/[A-Za-z]+/' -- '*.py' '*.sh' '*.mjs' 'lab*' 'prepare*' start-vm dispositivo recovery38 instancia); then echo 'FALHOU caminho fixo em comando'; exit 1; fi
echo 'dispositivo OK'
