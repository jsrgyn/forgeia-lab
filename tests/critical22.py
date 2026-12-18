from jobs import *
import catalog,memories
from scheduler import claim,verify_package,scheduler
from fixtures import ticket
with connect() as db, db.transaction(force_rollback=True):
    c=db.cursor(row_factory=dict_row)
    c.execute('SELECT pg_advisory_xact_lock(51005)')
    b.context(c,'Aurora','Lia')
    code=next(f'D{i}' for i in range(900000,999999) if f'D{i}' not in b.history(c))
    b.execute(c,'Aurora','Lia',b.Command(action='Cadastrar',code=code,key=code,
        reason='Teste',evidence='Exemplo',content=ticket('Help','Clientes','Filtrar ativos',None)))
    manage(c,'Aurora','Lia',Order(code=code,version=1,action='solicitar',specialty='Analista'))
    j=claim(c)
    assert j['code']==code and verify_package(c,j)
    doc=catalog.run(c,'Aurora','Ana',catalog.Action(op='draft',text='123',critical=True))
    catalog.run(c,'Aurora','Carla',catalog.Action(op='approve',id=doc['id'],text='Revisão crítica fictícia'))
    assert not verify_package(c,j)
    row=c.execute('SELECT state,payload FROM jobs WHERE id=%s',(j['id'],)).fetchone()
    assert row['payload']==j['payload'] and row['state']=='pausado'
    print('DNA crítico suspendeu reserva sem mudar pacote')
