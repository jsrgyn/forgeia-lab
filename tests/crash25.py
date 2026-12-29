import os
from worker.main import process
from scheduler import claim,scheduler
from fixtures import ticket
from jobs import *
import admin,durable
with connect() as db:
    c=db.cursor(row_factory=dict_row)
    scheduler(c)
    assert not c.execute("SELECT 1 FROM jobs WHERE state IN ('fila','executando')").fetchone()
    b.context(c,'Aurora','Lia')
    existing=b.history(c);usados=set()
    assert durable.config(c)=='fila'
    def change(engine):
        v=admin.manage(c,'Aurora','Davi',admin.Operation(area=durable.AREA))['version']
        admin.manage(c,'Aurora','Davi',admin.Operation(area=durable.AREA,op='switch',expected=v,args={'engine':engine,'reason':'Ensaio 25'}))
    def create(engine):
        code=next(f'D{i}' for i in range(700000,799999) if f'D{i}' not in existing and f'D{i}' not in usados)
        usados.add(code)
        b.execute(c,'Aurora','Lia',b.Command(code=code,key=code,action='Cadastrar',reason='Ensaio 25',evidence='Fictícia',
            content=ticket('Ensaio de recuperação','Verificar efeito','Exigir ativo')))
        manage(c,'Aurora','Lia',Order(code=code,version=1,action='solicitar',specialty='Analista'))
        assert c.execute('SELECT engine FROM jobs WHERE code=%s',(code,)).fetchone()['engine']==engine
        return code
    change('durável')
    first=create('durável')
    change('fila')
    second=create('fila')
    j=claim(c)
    assert j['code']==first and j['engine']=='durável'
output=process(j)
assert output and durable.recover(j)==output
print('Efeito persistido antes da confirmação',j['id'],first,second,flush=True)
os._exit(73)
