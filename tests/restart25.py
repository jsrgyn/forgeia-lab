from ciclo import Client,tag
import subprocess,os
from pathlib import Path
root=Path('/Volumes/Dados/johnathansilvaresende/projetos/my/forgeia-lab')
if Path.cwd()!=root or os.getenv('DOCKER_CONTEXT')!='colima-forgeia-lab' or os.getenv('DOCKER_HOST'):
    raise SystemExit('Use . ./engine.sh na raiz exclusiva')
endpoint=subprocess.check_output(['docker','context','inspect','colima-forgeia-lab','--format','{{.Endpoints.docker.Host}}'],text=True).strip()
if endpoint!='unix://'+'/Volumes/Dados/johnathansilvaresende/.forgeia/forgeia-lab/docker.sock':
    raise SystemExit('Destino inesperado')
a,l=Client('Ana','Designer'),Client('Lia','Designer')
f=a.do('simulate',name='Espera '+tag(),nodes=[dict(id='x',kind='Decisão',owner='Ana')])
a.do('publish',id=f['id'])
a.do('activate',id=f['id'])
r=l.do('start',id=f['id'],delivery='R1')
cmd=['docker','compose','-p','forgeia-ciclo-src','--env-file','/dev/null','-f','compose.yaml','-f','compose.ciclo.yaml']
subprocess.run(cmd+['stop','worker'],check=True)
try:
    assert next(x for x in a.read()['records'] if x['id']==r['id'])==r
finally:
    subprocess.run(cmd+['start','--wait','worker'],check=True)
assert next(x for x in a.read()['records'] if x['id']==r['id'])==r
args=dict(id=r['id'],fingerprint=r['fingerprint'],node='x',evidence='Testado')
assert a.do('approve',**args)['status']=='Concluída'
a.do('approve',409,**args)
print('Espera preservada sem worker e após inicialização. Decisão única.')
