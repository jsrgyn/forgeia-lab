import uuid,time,random
from fastapi import HTTPException
from admin import manage,Operation
from catalog import connect,dict_row
import backlog,webhooks41 as w

def send(op='list',who='Lia',**args):
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        view=manage(c,'Aurora',who,Operation(area=w.AREA))
        if op=='list':return view
        return manage(c,'Aurora',who,Operation(area=w.AREA,op=op,args=args,expected=view['version']))

def create(rollback):
    with connect() as db,db.transaction(force_rollback=rollback):
        c=db.cursor(row_factory=dict_row)
        event=backlog.execute(c,'Aurora','Lia',backlog.Command(action='Cadastrar',code='D'+str(random.randint(100000,999999)),
          key=uuid.uuid4().hex,reason='Ensaio',evidence='Local',content=backlog.Ticket(problema='Exemplo',
          objetivo='Revisar',perfis='Operador',fluxo='Triagem',regras='Teste',referencias='DNA',prioridade='Alta',responsavel='Lia')))
        ident=w.digest([sub,event['hash']])
        assert ident in w.records(c)[1]
        w.enqueue(c,event)
        w.enqueue(c,event,origin=sub,correlation='loop')
        w.enqueue(c,event,correlation='excesso',hops=3)
        assert not any(w.digest([sub,k]) in w.records(c)[1] for k in ('loop','excesso'))
        return ident

args=dict(action='Cadastrar',sector='Técnico',priority='Alta',destination='local:reference',fields=['code'])
sub=send('subscribe',**args)['id']
def jobs():return {x['id']:x for x in send()['jobs'] if x['sub']==sub}
def test():
    send('test',id=sub)
    return next(iter(jobs()))
def run(ident,transport=w.deliver):
    send('dispatch',id=ident)
    return w.dispatch('Aurora','Lia',ident,transport)

try:
    assert create(True) not in jobs()
    ident=create(False)
    assert len(jobs())==1 and list(jobs()[ident]['event']['data'])==['codigo']
    print('Rollback, confirmação, campos e ciclos OK')
    keys=[]
    def capture(key,job):
        keys.append(key)
        raw=b'{"id":"local"}'
        h=w.headers(key,'local',raw)
        assert w.receive(key,h,raw+b' ',sub)==401
        assert w.receive(key,w.headers(key,'local',raw,1),raw,sub)==401
        assert w.deliver(key,job)[0]==202
        return w.deliver(key,job)
    assert run(ident,capture)['code']==200
    send('rotate',id=sub)
    assert run(test(),capture)['code']==200 and keys[0]!=keys[1]
    print('Assinatura, duplicação HTTP e rotação OK')
    ident=test()
    assert run(ident,lambda k,j:w.deliver(k,j,400))['status']=='Falha'
    try:send('retry','Ana',id=ident)
    except HTTPException as e:assert e.status_code==403
    else:raise AssertionError
    send('retry',id=ident)
    assert run(ident)['status']=='Entregue'
    print('Rejeição e reenvio autorizado OK')
    ident=test()
    def offline(*args):raise ConnectionRefusedError
    for failure in [offline,lambda k,j:w.deliver(k,j,429),offline]:
        result=run(ident,failure)
        if result['status']=='Fila':
            try:send('dispatch',id=ident)
            except HTTPException as e:assert e.status_code==409
            else:raise AssertionError
            time.sleep(max(0,jobs()[ident]['due']-time.time()+.1))
    assert jobs()[ident]['tries']==3 and result['status']=='Falha'
    print('Indisponibilidade, 429, espera, limite e fila de falhas OK')
finally:send('pause',id=sub)
