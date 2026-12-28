#!/bin/sh
set -eu
. ./engine.sh
test "$(docker inspect forgeia-ciclo-src-api-1 --format '{{index .Config.Labels "com.docker.compose.project"}}')" = 'forgeia-ciclo-src'
docker exec forgeia-ciclo-src-api-1 python -B -c 'import json,importlib.metadata as m; print(json.dumps(sorted((x.metadata["Name"],x.version,x.metadata.get("License-Expression") or x.metadata.get("License") or "pendente") for x in m.distributions())))' >.local/ciclo/deps30.json
python3 -IB - <<'PY'
from pathlib import Path
import json
py=json.loads(Path('.local/ciclo/deps30.json').read_text())
packages=json.loads(Path('apps/web/package-lock.json').read_text())['packages']
js=[(k.split('node_modules/')[-1],x['version'],x.get('license','pendente')) for k,x in packages.items() if k]
browser=json.loads(Path('.local/browser/node_modules/playwright/package.json').read_text())
test=[(browser['name'],browser['version'],browser['license'])]
out=['# Inventário do laboratório','', 'Python instalado na imagem da API, pacotes declarados no lock web incluindo variantes opcionais e Playwright local. Licenças conforme metadados. Não substitui análise jurídica de distribuição.','','| Ambiente | Componente | Versão | Licença |','|---|---|---|---|']
for env,group in [('API',py),('Web',js),('Teste',test)]:
 for name,v,license in group:
    out.append(f'| {env} | {name} | {v} | {license} |')
print('Python',len(py),'JS',len(js),'Teste',len(test),'licença pendente',sum(x[2]=='pendente' for x in py+js+test))
Path('docs/historico/refatoracao/inventario.md').write_text('\n'.join(out)+'\n')
PY
