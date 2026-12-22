from admin import Operation,manage
from catalog import connect,dict_row
import backlog,notify45 as n,time,uuid,random
from unittest.mock import patch
from fastapi import HTTPException

with connect() as db,db.transaction(force_rollback=True):
    c=db.cursor(row_factory=dict_row)
    now=time.time()
    pref=dict(channel='SMS',account='local',event='Aprovação',severity='Todas',language='pt-BR',
        zone='UTC',start=0,end=0,minutes=1,budget=80,consent=True,summary=False,reminder=True,fallback='Interna')
    def send(op='list',**d):
        v=manage(c,'Aurora','Ana',Operation(area=n.AREA))
        if op=='list':return v
        return manage(c,'Aurora','Ana',Operation(area=n.AREA,op=op,expected=v['version'],args=d))
    def change(code,action,expected):
        ticket=backlog.Ticket(problema='Aviso',objetivo='Aviso',perfis='Produto',fluxo='Triagem',regras='Manual',
           referencias='Teste',prioridade='Média',responsavel='Lia') if not expected else None
        return backlog.execute(c,'Aurora','Ana' if action=='Aprovar' else 'Lia',backlog.Command(code=code,action=action,
           reason='Ensaio',evidence='Local',expected=expected,content=ticket,key=uuid.uuid4().hex))
    def request(**d):
        send('save',**{**pref,**d})
        code='D'+str(random.randint(100000,899999))
        change(code,'Cadastrar',0)
        change(code,'Especificar',1)
        return code
    def jobs(code):return sorted([x for x in send()['jobs'] if x['code']==code],key=lambda x:x['level'])
    def process(scenario='normal'):
        global now
        now+=70
        with patch('time.time',return_value=now):send('process',scenario=scenario)
    code=request()
    process()
    assert [x['state'] for x in jobs(code)]==['Entregue','Fila']
    process()
    assert [x['state'] for x in jobs(code)]==['Entregue','Entregue','Fila']
    change(code,'Aprovar',2)
    assert jobs(code)[2]['state']=='Cancelado'
    print('Ana recebeu aviso e lembrete, aprovação cancelou escalonamento OK')
    code=request(consent=False)
    assert jobs(code)[0]['reason']=='Sem consentimento'
    hour=time.gmtime(now+70).tm_hour
    code=request(start=hour,end=(hour+1)%24)
    process()
    assert jobs(code)[0]['reason']=='Horário de silêncio'
    send('save',**{**pref,'consent':False})
    assert jobs(code)[0]['state']=='Cancelado'
    print('Ausência de consentimento, silêncio e opt-out OK')
    code=request()
    process('falha')
    process()
    assert jobs(code)[1]['channel']=='Interna' and jobs(code)[1]['state']=='Entregue'
    send('read',id=jobs(code)[1]['id'])
    assert jobs(code)[1]['state']=='Lido'
    code=request()
    process('incerto')
    used=send()['records'][0]['used']
    process()
    assert len(jobs(code))==1 and jobs(code)[0]['state']=='Incerto' and used==send()['records'][0]['used']
    print('Falha, alternativa, leitura comprovada e incerteza sem cobrança repetida OK')
    for channel,scenario,state in [('WhatsApp','modelo ausente','Falha'),('Web Push','revogada','Falha'),('Equipe','normal','Entregue'),('E-mail','normal','Entregue')]:
        code=request(channel=channel,reminder=False)
        process(scenario)
        assert jobs(code)[0]['state']==state
    a=request(summary=True,reminder=False)
    b=request(summary=True,reminder=False)
    process()
    assert jobs(a)[0]['count']==2 and jobs(b)[0]['reason'].startswith('Resumo')
    code=request(budget=0)
    process()
    assert jobs(code)[0]['reason']=='Orçamento esgotado'
    try:n.callback(jobs(code)[0],b'local',b'{}',{'webhook-timestamp':str(int(time.time()))})
    except HTTPException as e:assert e.status_code==401
    else:raise AssertionError
    print('Modelos, revogação, resumo, orçamento, assinatura e seis canais OK')
