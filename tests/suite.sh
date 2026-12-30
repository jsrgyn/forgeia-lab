#!/bin/sh
# Executor da simulação: suítes de serviço em paralelo (uma transação com trava por chamada) e telas e testes HTTP em série
# (a versão otimista do módulo é global e clientes HTTP simultâneos gerariam 409 falsos).
# Uso: sh tests/suite.sh rag81 host:service40 tela84.mjs ...  (JOBS=3 por padrão)
set -eu
. ./engine.sh
[ "$(docker info --format '{{.Name}}')" = colima-forgeia-lab ] || exit 1
out=$(mktemp -d "$root/.local/tmp/suite.XXXXXX")
one(){
  name=$1; start=$(date +%s); code=0
  case "$name" in
    tela82.mjs) # usa a base criada pela tela81 da mesma rodada
      node tests/tela82.mjs "$(grep -oE 'jardim-[a-z0-9]+' "$out/tela81.mjs.log" | tail -1)" >"$out/$name.log" 2>&1 || code=$? ;;
    *.mjs) node "tests/$name" >"$out/$name.log" 2>&1 || code=$? ;;
    host:*) python3 -B "tests/${name#host:}.py" >"$out/$name.log" 2>&1 || code=$? ;;
    library83) { echo "DOC='$(base64 < fixtures/library83/legado.doc | tr -d '\n')'"; cat tests/library83.py; } | docker exec -i forgeia33-simulation-api-1 python -Bu - >"$out/$name.log" 2>&1 || code=$? ;;
    *) cat tests/lib88.py "tests/$name.py" | docker exec -i forgeia33-simulation-api-1 python -Bu - >"$out/$name.log" 2>&1 || code=$? ;;
  esac
  [ $code = 0 ] && r=OK || r=FALHA
  [ $code = 0 ] || echo "código de saída $code$([ $code = 137 ] && echo ': processo morto, quase sempre por falta de memória')" >>"$out/$name.log"
  echo "$name $r $(($(date +%s)-start))s" | tee -a "$out/results"
}
# Nome errado não pode virar OK: confere todos os arquivos antes de começar.
for name in "$@"; do
  f=${name#host:}; case "$f" in *.mjs) ;; *) f=$f.py ;; esac
  [ -f "tests/$f" ] || { echo "Suíte inexistente: $name" >&2; exit 2; }
done
screens=; n=0
for name in "$@"; do
  case "$name" in
    *.mjs|host:*) screens="$screens $name"; continue ;;
    # Leem a versão numa transação (ou por HTTP) e gravam em outra: ao lado de outras suítes dariam 409 legítimo.
    google83|rag81|mcp43|mcp165|central60|kits57|orch58|webhooks41|api59|gateway61|comp106|obs103|gov116) screens="$screens $name"; continue ;;
  esac
  one "$name" & n=$((n+1))
  if [ $n -ge "${JOBS:-3}" ]; then wait; n=0; fi
done
wait
for name in $screens; do one "$name"; done
echo "$out"
if grep -q FALHA "$out/results"; then
  for f in $(awk '/FALHA/{print $1}' "$out/results"); do echo "== $f"; tail -15 "$out/$f.log"; done
  exit 1
fi
