from admin import Operation,manage
from catalog import connect,dict_row
from fastapi import HTTPException
from pydantic import ValidationError
from unittest.mock import patch
import mail44 as m, inbox42,time

with connect() as db, db.transaction(force_rollback=True):
    c=db.cursor(row_factory=dict_row)
    def send(op='list',actor='Ana',area=m.AREA,**args):
        v=manage(c,'Aurora',actor,Operation(area=area))
        if op=='list':return v
        return manage(c,'Aurora',actor,Operation(area=area,op=op,expected=v['version'],args=args))
    try:send(actor='Carla')
    except HTTPException as e:assert e.status_code==403
    else:raise AssertionError
    for sector,read,protocol,kind in [('QA','IMAP','SMTP','Tarefa pronta'),('Suporte','POP3','Gmail','Incidente')]:
        alias='teste-'+sector.lower()
        send('account',alias=alias,sector=sector,read=read,send=protocol,interval=1,quota=10,reply='retorno@example.invalid')
        for mode in ('read','send'):assert send('test',alias=alias,mode=mode)['delivered']==0
        send('route',alias=alias,kind='*' if sector=='QA' else kind)
        message=dict(kind=kind,lang='pt-BR',values=dict(code='D01',version=2))
        delivery=send('deliver',sector=sector,**message)
        assert delivery['sender']==alias+'@example.invalid' and delivery['delivered']==1
        first=send('receive',alias=alias)
        assert not first['duplicate']
        with patch('time.time',return_value=time.time()+61):
            assert send('receive',alias=alias)==dict(id=first['id'],duplicate=True)
        assert any(x['id']==first['id'] and x['count']==1 for x in send()['messages'])
        ref=send('forward',message=first['id'])
        assert send('forward',message=first['id'])==ref
        view=send(actor='Lia',area=inbox42.AREA)
        assert len([x for x in view['items'] if x['id']==ref['tracking'] and x['status']=='Triagem humana'])==1
        print(sector,protocol,'rota, conexão, entrega local, repetição, quarentena e triagem OK')
    try:send('preview',alias=alias,kind=kind,lang='pt-BR',values=dict(code='D01'))
    except ValidationError:pass
    else:raise AssertionError
    send('model',kind=kind,lang='pt-BR',model=dict(subject='Teste {code}',text='v{version}',html='<script>1</script><em>{code}</em>'))
    preview=send('preview',alias=alias,**message)
    assert preview['revision']==2 and '<script>' not in preview['html'] and '<em>D01</em>' in preview['html']
    assert 'approve' not in preview['html']
    print('Permissões, variável ausente, versão e HTML OK')
