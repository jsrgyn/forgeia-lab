#!/bin/sh
set -eu
. ./engine.sh
[ "$(docker info --format '{{.Name}}')" = colima-forgeia-lab ] || exit 1
python3 -B - <<'PY' | docker exec -i forgeia33-simulation-api-1 python -Bu -c "$(cat tests/campaign79.py)"
from pathlib import Path
import json
def source(name):return Path('tests',name+'.py').read_text()+'\n'
tests={'Marketing':'marketing70','Design':'design69','Social & Conteúdo':'social71',
       'Vendas':'sales72','Dados':'data73','Finanças':'finance74','Jurídico':'legal76','Operações':'ops75','Direção':'ceo77'}
print(json.dumps({area:('' if int(name[-2:])<72 else source('area_kit'))+source(name) for area,name in tests.items()}))
PY
