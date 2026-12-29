# Etapa 145 · na simulação não há serviço de saída, chave guardada nem envio. Uso: sh tests/suite.sh cofre145_sim
import json,os,socket
from pathlib import Path
from fastapi import HTTPException
import ambiente,cofre,connections,evo,sec97
assert ambiente.trial() and not Path('/saida/service.sock').exists() and not any(Path('/run/secrets/'+k).exists() for k in ('saida_master','saida_recibo'))
def no(part,fn):
    try:fn()
    except HTTPException as e:assert part in e.detail,e.detail;return
    raise AssertionError('não recusou')
P,W='Aurora','Ana';import access,admin,people
from catalog import connect,dict_row
def op(o,**a):
    with connect() as db:c=db.cursor(row_factory=dict_row);people.enter(c,P,W);return admin.manage(c,P,W,admin.Operation(area=connections.AREA,op=o,args=a,expected=access.version(c)))
i=op('create',provider='OpenAI',account='sem-saida',model='modelo-lab',region='local',quota=3,expires='2099-01-01')['id']
no('simulação não guarda chave',lambda:op('chave',id=i,valor='chave-de-ensaio-145'));no('Cadastre o destino',lambda:op('conferir',id=i))
v=next(r for r in op('list')['records'] if r['id']==i);assert v['credencial'] is None and op('list')['saida'].startswith('A simulação não guarda')
d=dict(esquema='https',nome='example.com',porta=443,caminhos=['/'],cabecalho='');no('simulação não guarda',lambda:cofre.ticket(None,'x',dict(destino=d,caminho='/'),'',{}));no('simulação não guarda',lambda:cofre.signed('enviar'))
for h,p in (('1.1.1.1',443),('example.com',443),('192.168.5.2',11434)):
    try:socket.create_connection((h,p),2);raise SystemExit('ABERTO '+h)
    except OSError:pass
assert cofre.halt('x','Global')==0;op('revoke',id=i);print('Simulação sem serviço de saída, sem chave e sem rede: OK')
