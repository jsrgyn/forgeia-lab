"""Synthetic failure from logs to webhook, ticket and technical queue. Runs inside the simulation API container."""
import asyncio,json,time,uuid
from http.client import HTTPConnection
import httpx2
from mcp.client import ClientSession
from mcp.client.streamable_http import streamable_http_client
from admin import manage,Operation
from catalog import connect,dict_row
import inbox42,webhooks41,notify45,support51 as s

SECRETS=('segredo-de-teste','sk_live_FICTICIO','abc.def.ghi','lab@example.invalid','otlp-senha-secreta')
origin='http://127.0.0.1:4232'
base={'Host':'127.0.0.1:4232','Origin':origin,'Content-Type':'application/json','X-Lab':'1'}

def http(path,data,h=base,raw=None):
    conn=HTTPConnection('web',4173,timeout=12)
    try:
        conn.request('POST',path,raw if raw is not None else json.dumps(data).encode(),h)
        r=conn.getresponse();body=r.read()
        return r.status,(json.loads(body) if body else {}),r.getheader('set-cookie','').split(';')[0]
    finally:conn.close()

def portal(actor):
    status,auth,cookie=http('/api/session/'+actor,{})
    assert status==200,status
    def run(area,op='list',status=200,**args):
        expected=run(area)['version'] if op!='list' else 0
        code,body,_=http('/api/admin/'+auth['project'],dict(area=area,op=op,args=args,expected=expected),{**base,'Cookie':cookie,'X-CSRF':auth['csrf']})
        assert code==status,(actor,area,op,code,body)
        return body
    return run

def clean(value):
    text=json.dumps(value,ensure_ascii=False)
    for x in SECRETS:assert x not in text,('segredo exposto',x)
    return value

def local(area,actor,op='list',**args):
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        view=manage(c,'Aurora',actor,Operation(area=area))
        if op=='list':return view
        return manage(c,'Aurora',actor,Operation(area=area,op=op,args=args,expected=view['version']))

lia,davi,carla,ana=portal('Lia'),portal('Davi'),portal('Carla'),portal('Ana')
pref=dict(channel='Interna',account='local',event='Incidente',severity='Todas',language='pt-BR',zone='UTC',start=0,end=0,
          minutes=1,budget=80,consent=True,summary=False,reminder=False,fallback='')
local(notify45.AREA,'Lia','save',**pref)
source=local(inbox42.AREA,'Lia','register',auto=True,agent='')['id']
A=s.AREA
try:
    trace=lia(A,'inject')['trace']
    window=dict(trace=trace,start=time.time()-600,end=time.time()+600)
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        org,_=inbox42.context(c,'Aurora','Lia')
        key=inbox42.secret(org,'Aurora',inbox42.config(c)[0][source])
    raw=json.dumps(dict(component='pagamento',category='error',message='ERR_PAGAMENTO_TIMEOUT')).encode()
    status,tracking,_=http('/api/inbox/v1/'+source+'/events',None,{**webhooks41.headers(key,trace,raw),'Host':base['Host'],'Content-Type':'application/json'},raw)
    assert status==202,status
    for _ in range(20):
        result=clean(lia(A,'query',filters=window))
        if result['incidents'] and result['incidents'][0]['code']:break
        time.sleep(.2)
    incident=result['incidents'][0]
    code=incident['code']
    assert code.startswith('D9') and incident['state'] and incident['queue'].startswith('Técnico') and incident['tracking']==tracking['tracking']
    rows=result['rows']
    assert len(rows)==4 and {r['sector'] for r in rows}=={'Técnico'} and all(r['trace']==trace for r in rows)
    assert any('[oculto]' in r['message'] for r in rows) and any(r['instruction'] for r in rows)
    assert result['alerts'] and result['alerts'][0]['count']==3 and result['groups']
    assert result['spans'] and result['spans'][0]['trace']==trace and result['metrics']['errors']['ERR_PAGAMENTO_TIMEOUT']==3
    assert result['contracts']['loki']['params']['query'].endswith(f'|= "{trace}"')
    print('Falha',trace[:8],'→ webhook',tracking['tracking'][:8],'→ chamado',code,'→',incident['queue'],'com logs, spans, grupo e alerta OK')
    assert len(clean(davi(A,'query',filters=window))['rows'])==5
    carla(A,'query',status=403,filters=dict(window,sector='Técnico'))
    lia(A,'query',status=422,filters=dict(window,start=time.time()-90000))
    lia(A,'query',status=403,filters=dict(window,env='production'))
    print('Escopo por setor, Operações amplo, janela e ambiente OK')
    ids={r['id'] for r in rows}
    proposal=None
    for skill in s.SKILLS:
        out=clean(lia(A,'analyze',filters=window,skill=skill))
        assert out['evidence'] and set(out['evidence'])<=ids and out['uncertainties'] and out['executed'] is False
        assert out['ignored_instructions'] and any('instrução' in u for u in out['uncertainties'])
        assert 'rollback' not in out['summary'].casefold()
        if out['proposal']:proposal=out['proposal']
    assert proposal and proposal['status'].startswith('Requer autorização') and not proposal['executed']
    lia(A,'authorize',status=403,proposal=proposal['id'],reason='tentativa')
    assert davi(A,'authorize',proposal=proposal['id'],reason='Reproduzir em simulação')['executed'] is False
    lia(A,'execute',status=404,proposal=proposal['id'])
    print('Cinco skills citam evidências, declaram incertezas, ignoram instrução no log e não executam. Autorização só de Operações OK')
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        inbox42.context(c,'Aurora','Lia')
        jobs=[j for j in notify45.records(c)[1].values() if j['code']==code]
        assert jobs and jobs[0]['event']=='Incidente'
        clean(jobs)
        clean(c.execute("SELECT info FROM admin_log WHERE area=%s",(A,)).fetchall())
    print('Notificação do incidente',jobs[0]['state'],'e auditoria sem segredo OK')
    otlp=dict(resourceLogs=[dict(resource={},scopeLogs=[dict(scope={},logRecords=[dict(timeUnixNano=str(time.time_ns()),severityText='ERROR',
        traceId=trace.upper(),body=dict(stringValue='conexão postgres://app:otlp-senha-secreta@db/x falhou'),
        attributes=[dict(key='error.code',value=dict(stringValue='ERR_BANCO')),dict(key='service.name',value=dict(stringValue='api'))])])])])
    assert lia(A,'otlp',payload=otlp)['count']==1
    assert any(r['code']=='ERR_BANCO' for r in clean(lia(A,'query',filters=window))['rows'])
    clean(lia(A,'export',filters=window))
    run=davi
    grant=run('Clientes da API','issue',name='suporte-mcp',ttl=120,aud='forgeia-mcp',scopes=['read','logs'])
    async def mcp():
        async with httpx2.AsyncClient(headers={'Host':base['Host'],'Authorization':'Bearer '+grant['bearer'],'Origin':origin},trust_env=False) as h:
            async with streamable_http_client('http://web:4173/mcp/',http_client=h) as streams:
                async with ClientSession(*streams) as session:
                    await session.initialize()
                    text=(await session.read_resource('forgeia://suporte/'+trace)).contents[0].text
                    return json.loads(text)
    try:
        data=clean(asyncio.run(mcp()))
        assert data['untrusted']['incidents'][0]['code']==code and len(data['untrusted']['rows'])==6
        assert any('[oculto]' in r['message'] for r in data['untrusted']['rows'])
        print('MCP forgeia://suporte com',len(data['untrusted']['rows']),'registro(s) no escopo de Davi, chamado',code,'e segredos ocultos OK')
    finally:run('Clientes da API','revoke',client=grant['client'])
    lia(A,'purge',status=403,hours=0)
    assert davi(A,'purge',hours=0)['removed']>=6
    assert not lia(A,'query',filters=window)['rows']
    print('OTLP mascarado, exportação Loki, expurgo por Operações OK')
finally:
    local(inbox42.AREA,'Lia','revoke',id=source)
    local(notify45.AREA,'Lia','save',**dict(pref,consent=False))
