#!/bin/sh
set -eu
. ./engine.sh
run30(){
 echo "Executando $*"
 "$@"
}
run30 sh lab-ciclo status
run30 sh lab-ciclo test check12
run30 sh lab-ciclo test checkcore
run30 sh lab-ciclo test painel131
for suite in rls backlog jobs structure13 access14 roster17 local19 critical22 wait25; do
 run30 sh lab-ciclo test "$suite"
done
for i in 13 14 15 16 17 18 19 20 21 22 23 24 26 28; do
 run30 python3 -B "tests/ciclo$i.py"
done
run30 sh lab-ciclo test vault15
run30 sh lab-ciclo test live24
run30 node tests/tela-ciclo.mjs 13
for i in 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 30; do
 run30 node "tests/tela$i.mjs"
done
echo 'Regressão integrada OK'
