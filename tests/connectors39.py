from fastapi import HTTPException
from db import connect
from admin import manage,Operation,dict_row
from connectors import AREA,examples
from copy import deepcopy

with connect() as db, db.transaction(force_rollback=True):
    c=db.cursor(row_factory=dict_row)
    def send(op,who='Ana',**args):
        version=manage(c,'Aurora',who,Operation(area=AREA))['version']
        return manage(c,'Aurora',who,Operation(area=AREA,op=op,args=args,expected=version))
    def reject(code,op,who='Ana',**args):
        try:send(op,who,**args)
        except HTTPException as e:assert e.status_code==code,(code,e.status_code)
        else:raise AssertionError('Deveria recusar '+op)
    for i,m in enumerate(examples()):
        alias='local-'+m['name']
        d=dict(alias=alias,account='ensaio',manifest=m,destination='local:simulation',sector='Requisitos',quota=3)
        action=dict(alias=alias,operation=['listProjects','Projects','observed'][i])
        reject(403,'install',**{**d,'destination':'https://invalid.test/'})
        bad=deepcopy(m)
        bad['description']['script']='indevido'
        reject(422,'install',**{**d,'manifest':bad})
        send('install',**d)
        reject(409,'install',**{**d,'manifest':dict(m,version='2.0.0')})
        reject(403,'call',**action)
        if i==0:reject(403,'test',alias=alias,operation='addProject')
        assert 'Aurora' in str(send('test',**action))
        send('publish',**action)
        reject(403,'call','Lia',**action)
        assert 'Aurora' in str(send('call',**action))
        send('call',**action)
        reject(429,'call',**action)
        send('rotate',alias=alias)
        reject(403,'call',**action)
        send('revoke',alias=alias)
        reject(403,'test',**action)
        print(m['protocol'],'instalação, leitura, versão, setor, cota, rotação e revogação OK')
