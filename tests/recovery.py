"""Ensaio único nas fixtures iniciais, executar com engine.sh carregado."""
from pathlib import Path
import os
import subprocess
root=Path.cwd().resolve()
assert str(root)=='/Volumes/Dados/johnathansilvaresende/projetos/my/forgeia-lab'
assert os.environ.get('DOCKER_CONFIG')==str(root/'.local/docker')
assert os.environ.get('DOCKER_CONTEXT')=='colima-forgeia-lab' and not os.environ.get('DOCKER_HOST')
assert subprocess.check_output(['docker','context','inspect','colima-forgeia-lab','--format','{{.Endpoints.docker.Host}}'],text=True).strip()=='unix://'+'/Volumes/Dados/johnathansilvaresende/.forgeia/forgeia-lab/docker.sock'
import time
from queue_http import post,session
lia=session('Lia')

def job(code,action='listar'):
    data=post('jobs/Aurora',dict(action=action,code=code,version=2 if code=='D01' else 1,
              specialty='Analista'),headers=lia)[0]
    return [x for x in data['jobs'] if x['specialty']=='Analista']

def wait(code,state,seconds=40):
    for _ in range(seconds*4):
        row=job(code)[0]
        if row['state']==state:
            return row
        time.sleep(.25)
    raise AssertionError((state,row['state']))

if not job('D01'):
    job('D01','solicitar')
    running=wait('D01','executando')
    print('D01 reserva',running['id'],running['attempts'],running['lease'],flush=True)
    try:
        subprocess.run(['docker','compose','stop','worker'],check=True)
        assert job('D01')[0]['state']=='executando'
    finally:
        subprocess.run(['docker','compose','start','worker'],check=True)
job('D04','solicitar')
done=wait('D01','concluído')
assert done['attempts']>=2 and done['result'] and any(x.get('erro')=='Prazo de posse expirado' for x in done['audit'])
assert job('D01','solicitar')==[done]
print('D01 entrega única',done['id'],done['attempts'],done['result']['duracao_ms'])
waiting=wait('D04','aguardando')
assert not waiting['lease'] and not waiting['result']
print('D04 sem posse',waiting['audit'][-1]['saida'])
