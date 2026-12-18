from jobs import *
from scheduler import claim,finish,scheduler
from fixtures import ticket
from agents import simulate
import admin,roster
from fastapi import HTTPException
with connect() as db, db.transaction(force_rollback=True):
    c=db.cursor(row_factory=dict_row)
    c.execute('SELECT pg_advisory_xact_lock(51005)')
    def command(op='list',**args):
        v=command()['version'] if op!='list' else 0
        return admin.manage(c,'Aurora','Ana',admin.Operation(area=roster.AREA,op=op,args=args,expected=v))
    def find(name):
        return next(x for x in command()['records'] if x['name']==name)
    def deny(op,key):
        try:
            command(op,id=key)
        except HTTPException as e:
            assert e.status_code==409
        else:
            raise AssertionError(op)
    joao,rosa=find('João'),find('Rosa')
    code=next(f'D{i}' for i in range(900000,999999) if f'D{i}' not in b.history(c))
    for n,(person,action) in enumerate([('Lia','Cadastrar'),('Lia','Especificar'),('Ana','Aprovar'),('Lia','Planejar'),('Rui','Aprovar')]):
        b.execute(c,'Aurora',person,b.Command(action=action,code=code,key=code+str(n),expected=n,
            reason='Teste',evidence='Exemplo',content=ticket('Help','Clientes','Filtrar ativos',None) if not n else None))
    manage(c,'Aurora','Lia',Order(code=code,version=5,action='solicitar',specialty='Programador'))
    j=claim(c)
    assert j['code']==code and roster.owner(j)==joao['id']
    deny('disable',joao['id'])
    command('disable',id=joao['id'],target=rosa['id'])
    assert find('João')['service'] is None and not find('João')['git']['reference']
    assert find('Rosa')==rosa
    assert roster.dispatch(c,'Aurora','Programador')[0]['agent']==rosa['id']
    scheduler(c)
    assert not finish(c,j,simulate(j['payload']).model_dump())
    new=claim(c)
    assert new['id']==j['id'] and new['token']!=j['token']
    assert roster.owner(new)==rosa['id'] and new['audit'][0]['author']=='João'
    assert finish(c,new,simulate(new['payload']).model_dump())
    deny('disable',rosa['id'])
    deny('activate',joao['id'])
    command('validate',id=joao['id'])
    command('activate',id=joao['id'])
    assert find('João')['service']!=joao['service']
    print('João → Rosa, reserva antiga recusada, autoria mantida, último responsável protegido e revalidação OK')
