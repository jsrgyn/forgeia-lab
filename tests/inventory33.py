"""Generate the component inventory from local metadata, without registry queries."""
import json
import subprocess
from pathlib import Path

def run(service,*args):
    return subprocess.check_output(['docker','exec','forgeia33-simulation-'+service+'-1',*args], text=True)

python = json.loads(run('api','python','-c',"""
import importlib.metadata as m,json
print(json.dumps([[d.name,d.version,(d.metadata.get('License-Expression') or
  next((x.split(' :: ')[-1] for x in d.metadata.get_all('Classifier',[]) if x.startswith('License :: OSI Approved ::')),None)
  or d.metadata.get('License') or 'sem declaração').splitlines()[0][:100]] for d in m.distributions()]))
"""))
packages=json.loads(Path('apps/web/package-lock.json').read_text())['packages']
print('# Componentes da etapa 33\n')
print('Metadados declarados. O lock inclui dependências opcionais para outras arquiteturas. Não representa parecer jurídico nem varredura de vulnerabilidades.\n')
print('|Origem|Componente|Versão|Licença|\n|---|---|---|---|')
for name,version,license in sorted(python):
    print(f'|Python|{name}|{version}|{license}|')
for name,meta in packages.items():
    if name:
        assert meta.get('integrity','').startswith('sha512-')
        print(f"|npm lock|{name}|{meta['version']}|{meta.get('license','sem declaração')}|")
print('|Runtime|Node.js|'+run('web','node','-v').strip()+'|MIT e componentes de terceiros|')
print('|Banco|PostgreSQL|'+run('db','postgres','--version').strip()+'|PostgreSQL|')
