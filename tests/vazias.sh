#!/bin/sh
# Roda cada teste em uma homologação descartável nova e a remove no fim. Uso: sh tests/vazias.sh monitor139.py vazio121.py,listas128.py ...
# Vírgula encadeia testes na mesma instância: o primeiro prepara a fábrica que o seguinte usa.
# AMBIENTE=production troca o ambiente; NOME troca o nome da instância.
set -eu
. ./engine.sh
nome=${NOME:-regressao}; falhou=
for t in $(echo "$@" | tr , " "); do [ -f "tests/$t" ] || { echo "Teste inexistente: $t" >&2; exit 2; }; done
out=$(mktemp -d "$root/.local/tmp/vazias.XXXXXX")
for t in "$@"; do
  s=$(date +%s)
  sh instancia criar "${AMBIENTE:-staging}" "$nome" >"$out/$t.criar" 2>&1 || { tail -5 "$out/$t.criar"; exit 1; }
  r=OK
  for parte in $(echo "$t" | tr , ' '); do
    case "$parte" in *.mjs) com=node;; *) com="python3 -B";; esac
    $com "tests/$parte" "$nome" >>"$out/$t.log" 2>&1 || { r=FALHA; falhou="$falhou $t"; break; }
  done
  sh instancia remover "$nome" >/dev/null 2>&1
  echo "$t $r $(($(date +%s)-s))s"
done
for t in $falhou; do echo "== $t"; tail -12 "$out/$t.log" | cut -c1-400; done
[ -z "$falhou" ]
