"""Create a private Compose project from the existing lab definition."""
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import sys
from apps.api.environment32 import PORTS, validate

action, = sys.argv[1:]
name = os.environ.get('FORGEIA_ENV')
if name not in PORTS or action not in ('prepare','validate','up','health','stop','portal'):
    sys.exit('Informe FORGEIA_ENV e prepare, validate, up, health, portal ou stop')
if any(k for k in os.environ if (k.startswith('FORGEIA_') and k != 'FORGEIA_ENV') or k == 'DEBUG'):
    sys.exit('Configuração ambígua')
root = Path.cwd() / '.local/share/32'
folder = root / name
project = 'forgeia32-' + name
os.umask(0o077)
if action == 'prepare':
    folder.mkdir(exist_ok=False)
    target = name + '-' + secrets.token_hex(16)
    (folder/'target').write_text(target)
    for key in ('app','admin','library_Aurora','library_Boreal'):
        data = secrets.token_bytes(32)
        path = folder/key
        path.write_bytes(data if key.startswith('library') else data.hex().encode())
        # The parent directory is private. Non-root container users need read access.
        path.chmod(0o444)
    sql = Path('apps/api/init.sql').read_text() + f"""
CREATE SCHEMA forgeia_guard AUTHORIZATION postgres;
CREATE TABLE forgeia_guard.destination(target text PRIMARY KEY);
INSERT INTO forgeia_guard.destination VALUES ('{target}');
GRANT USAGE ON SCHEMA forgeia_guard TO app;
GRANT SELECT ON forgeia_guard.destination TO app;
"""
    (folder/'init.sql').write_text(sql)
    (folder/'init.sql').chmod(0o444)
    sys.exit(0)

env = dict(FORGEIA_ENV=name, FORGEIA_PORT=str(PORTS[name]), FORGEIA_ENSAIO='ciclo',
           FORGEIA_NETWORK='internal', FORGEIA_TARGET=(folder/'target').read_text(),
           FORGEIA_SIMULATION='local' if name == 'simulation' else '')
validate(env)
if action == 'portal':
    import socketserver

    class Forward(socketserver.BaseRequestHandler):
        def handle(self):
            script = """
            const socket = require('net').connect(4173, '127.0.0.1')
            process.stdin.pipe(socket).pipe(process.stdout)
            process.stdin.on('end',()=>socket.destroy())
            socket.on('close',()=>process.exit())
            """
            subprocess.run(['docker','exec','-i',project+'-web-1','node','-e',script],
                           stdin=self.request, stdout=self.request, timeout=180)

    with socketserver.ThreadingTCPServer(('127.0.0.1',PORTS[name]),Forward) as server:
        server.serve_forever()

base = ['docker','compose','--env-file','/dev/null','-p',project]
config = json.loads(subprocess.check_output(base+['-f','compose.yaml','config','--format','json']))
config['networks'] = {'default': {'internal':True}}
config['volumes'] = {'pgdata':{}}
services = config['services']
services['db']['volumes'][1]['source'] = str(folder/'init.sql')
for key in ('admin','app','library_Aurora','library_Boreal'):
    path = folder/key
    if path.is_symlink() or path.stat().st_size != (32 if key.startswith('library') else 64):
        sys.exit('Chave inválida')
    config['secrets'][key] = {'file':str(path)}
services['api']['secrets'] = ['app','library_Aurora','library_Boreal']
services['migrate']['command'] = ['sh','-ec','alembic upgrade head && python fixtures.py && python backfill.py']
for service, spec in services.items():
    spec['pull_policy'] = 'never'
    if service != 'db':
        image = (root/('web.id' if service=='web' else 'python.id')).read_text().strip()
        if not re.fullmatch('sha256:[a-f0-9]{64}', image):
            sys.exit('Imagem inválida')
        spec.update(image=image, environment=env)
    if 'healthcheck' in spec:
        spec['healthcheck']['interval']='2s'
services['web']['ports'] = [f'127.0.0.1:{PORTS[name]}:4173']
args = {'validate':['config','-q'],'up':['up','-d','--wait','--wait-timeout','120'],
        'health':['ps'],'stop':['stop']}[action]
subprocess.run(base+['-f','-']+args, input=json.dumps(config).encode(), check=True)
