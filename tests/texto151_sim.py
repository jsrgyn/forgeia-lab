"""Etapa 151 · a mesma suíte com o Simulador, na simulação. Uso: sh tests/suite.sh host:texto151_sim"""
import subprocess
from pathlib import Path
CODE=r'''
import json,os,uuid
from pathlib import Path
import access,admin,chamada,connections,conversa,evo
from catalog import connect,dict_row
A,OWNER,S='Aurora','Ana',uuid.uuid4().hex[:5];ok=lambda t:print('·',t,flush=True)
def op(o,**a):
    with connect() as db:c=db.cursor(row_factory=dict_row);access.people.enter(c,A,OWNER);r=admin.manage(c,A,OWNER,admin.Operation(area=connections.AREA,op=o,args=a,expected=access.version(c)))
    return evo.finish(r)
CASOS_AQUI
i=op('create',provider='Simulador',account='texto '+S,teto=5,expires='2099-01-01')['id'];op('liberar',id=i,modelo='ensaio-completo',trabalhos=['Análise']);op('conferir',id=i);suite([('Simulador',i,'ensaio-completo')])
for caso in ('saldo','limite','tempo','conteudo'):
    op('ensaio',id=i,caso=caso)
    try:chamada.chamar(A,OWNER,i,conversa.Pedido('ensaio-completo','',[fala('oi')]),dormir=lambda s:None);raise SystemExit('não falhou')
    except conversa.Falha as e:assert e.tipo==caso
    op('ensaio',id=i,caso='ok');op('conferir',id=i)
op('revoke',id=i);print('Simulador com o mesmo contrato: OK')
'''
r=subprocess.run(['docker','exec','-i','forgeia33-simulation-api-1','python','-B','-'],input=CODE.replace('CASOS_AQUI',Path('tests/texto151_casos.py').read_text()),text=True,timeout=120)
raise SystemExit(r.returncode)
