#!/bin/sh
# Ensaio completo em uma rodada, com imagens construídas do commit atual. Cada ambiente nasce vazio e descartável; a homologação do usuário só é lida.
# Uso: sh tests/ensaio141.sh [homologacao] [producao] [anterior] [copias] [simulacao]   (sem nada, todas as partes, nesta ordem)
# ANTERIOR e ANTERIOR_SIM: referências das cópias feitas pela versão anterior, em .local/recovery/staging e .local/recovery/simulation.
set -eu
. ./engine.sh
[ "$(docker info --format '{{.Name}}')" = colima-forgeia-lab ] || exit 1
ANTERIOR=${ANTERIOR:-1798220683942275000}; ANTERIOR_SIM=${ANTERIOR_SIM:-1798220668040730000}
git diff --quiet HEAD -- apps compose.yaml '*.py' ':!tests' || { echo 'Há mudança sem commit no produto. O ensaio vale só para o commit atual.' >&2; exit 1; }
out=$(mktemp -d "$root/.local/tmp/ensaio141.XXXXXX")
echo "Ensaio de $(git rev-parse --short HEAD) · $(date '+%Y-%m-%d %H:%M') · registros em $out"
sh lab32 build >"$out/imagens.log" 2>&1 || { tail -20 "$out/imagens.log"; exit 1; }
echo "imagens: api $(cut -c8-19 "$root/.local/share/33/python.id") web $(cut -c8-19 "$root/.local/share/33/web.id")"
passo(){ # nome, comando...
  n=$1; shift; s=$(date +%s)
  if "$@" >"$out/$n.log" 2>&1; then echo "$n OK $(($(date +%s)-s))s"; else echo "$n FALHA $(($(date +%s)-s))s"; echo " $n" >>"$out/falhas"; tail -15 "$out/$n.log" | cut -c1-400; fi
}
nova(){ sh instancia listar | grep -q "^$2 " && sh instancia remover "$2" >/dev/null; sh instancia criar "$1" "$2" >"$out/criar-$2.log" 2>&1 || { tail -5 "$out/criar-$2.log"; exit 1; }; }
restaura(){ # ambiente, referência: restaura em banco novo e isolado, confere e apaga só o que esta função criou
  volta=$(FORGEIA_ENV=$1 sh recovery38 restore "$2") || return 1
  echo "$volta"; v=$(echo "$volta" | sed -n 's/.*"volume": "\(forgeia38-[0-9a-f]\{12\}\)".*/\1/p'); [ -n "$v" ] || return 1
  docker rm "$v" >/dev/null && docker volume rm "$v" >/dev/null
}
copia(){ ref=$(FORGEIA_ENV=$1 sh recovery38 backup | sed -n 's/.*"ref": "\([0-9]\{19\}\)".*/\1/p'); [ -n "$ref" ] && FORGEIA_ENV=$1 sh recovery38 test "$ref" && restaura "$1" "$ref"; }
ambiente(){ # ambiente, instância: roteiros 1, 2, 3, 5, 7 e 10
  nova "$1" "$2"; passo "$1-tela" node tests/tela141.mjs "$2"; passo "$1-falhas" python3 -B tests/falhas141.py "$2"; passo "$1-copia" python3 -B tests/recupera141.py copia "$2"
}
simulacao(){ FORGEIA_ENV=simulation sh lab32 up >"$out/simulacao.log" 2>&1 || { tail -5 "$out/simulacao.log"; echo ' simulacao' >>"$out/falhas"; return 0; }; }
[ $# -gt 0 ] || set -- homologacao producao anterior copias simulacao
for parte in "$@"; do case "$parte" in homologacao|producao|anterior|copias|simulacao) ;; *) echo "Parte desconhecida: $parte" >&2; exit 2 ;; esac; done
tem(){ case " $partes " in *" $1 "*) return 0 ;; *) return 1 ;; esac; }
partes="$*"
# Uma coisa por vez: a máquina virtual tem dois processadores e, com duas filas, as consultas passam do tempo limite do banco.
if tem homologacao; then ambiente staging ensaioh; passo staging-volume python3 -B tests/volume141.py ensaioh; sh instancia remover ensaioh | tail -1; fi
if tem producao; then ambiente production ensaiop; passo production-volume python3 -B tests/volume141.py ensaiop; sh instancia remover ensaiop | tail -1; fi
if tem anterior; then nova staging antiga; passo anterior python3 -B tests/recupera141.py anterior antiga "$ANTERIOR"; sh instancia remover antiga | tail -1; fi
if tem copias || tem simulacao; then simulacao; fi
if tem copias; then passo simulacao-copia copia simulation; passo simulacao-copia-anterior restaura simulation "$ANTERIOR_SIM"; passo homologacao-copia-anterior restaura staging "$ANTERIOR"; fi
if tem simulacao; then
  export JOBS=1; passo simulacao-ferramentas sh tests/runtimes53.sh; passo simulacao-servicos sh tests/suite.sh $(sed -n 's/^servico //p' tests/simulacao141.txt); passo simulacao-telas sh tests/suite.sh $(sed -n 's/^tela //p' tests/simulacao141.txt)
fi
falhou=$(cat "$out/falhas" 2>/dev/null | tr -d '\n' || true)
[ -z "$falhou" ] && echo 'ensaio141 OK' || { echo "ensaio141 FALHOU:$falhou"; exit 1; }
