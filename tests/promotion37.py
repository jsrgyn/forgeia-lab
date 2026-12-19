"""Exercise two dedicated lab instances through their loopback portals."""
import base64, http.cookiejar, json, ssl, subprocess, sys, zipfile, io
from urllib.request import build_opener,HTTPCookieProcessor,HTTPSHandler,Request
from urllib.error import HTTPError
from pathlib import Path

def instance(env):
    staging=env=='staging'
    tls=None
    url='http://127.0.0.1:4232/api/'
    if staging:
        url='https://127.0.0.1:4233/api/'
        folder=Path('.local/share/33/staging')
        if (folder/'certificate').exists():folder=folder/(folder/'certificate').read_text()
        tls=ssl.create_default_context(cafile=folder/'tls_cert')
    client=build_opener(HTTPCookieProcessor(http.cookiejar.CookieJar()),HTTPSHandler(context=tls))
    headers={'Origin':url[:-5],'Content-Type':'application/json','X-Lab':'1'}
    def post(path,body,status=200):
        try:
            response=client.open(Request(url+path,data=json.dumps(body).encode(),headers=headers),timeout=12)
        except HTTPError as error:
            response=error
        result=json.load(response)
        assert response.status==status,(path,status,response.status,result.get('detail'))
        return result
    if staging:
        token=subprocess.check_output(['docker','exec','forgeia33-staging-api-1','python','-c',"""
from access import connect,dict_row,row,issue
from db import target
assert target.startswith('staging-')
with connect() as db:
    c=db.cursor(row_factory=dict_row)
    row(c,'Aurora','Ana')
    assert not c.execute("select 1 from principals where person='Ana' and deadline>now() and ticket is not null").fetchone()
    print(issue(c,'Ana')['convite'])
"""],text=True).strip()
        login=post('session/invite',dict(token=token))
    else:login=post('session/Ana',{})
    headers['X-CSRF']=login['csrf']
    return lambda op,status=200,**data:post('promotion/Aurora',dict(op=op,**data),status)


def cycle(send,zip64):
    before=send('history')['history']
    send('preview',422,zip='aW52YWxpZA==')
    plan=send('preview',zip=zip64)
    assert before==send('history')['history']
    bindings={x['id']:'alias-local' for x in plan['records'] if x['sensitive']}
    choices={x['id']:{'action':'atualizar' if x['exists'] else 'criar'} for x in plan['records']}
    args=dict(zip=zip64,choices=choices,bindings=bindings)
    p=send('preview',**args)
    assert not p['missing']
    if not before:
        send('apply',409,approval='destino-alterado',confirm=True,**args)
    result=send('apply',approval=p['approval'],confirm=True,**args)
    again=send('apply',approval=p['approval'],confirm=True,**args)
    assert again['repeated'] and again['count']==result['count']
    archive=send('export')['zip']
    rows=send('history')['history']
    if rows:
        send('restore',seq=rows[-2]['seq'],approval=rows[-2]['approval'])
        newer=send('history')['history']
        send('restore',seq=rows[-1]['seq'],approval=newer[len(rows)-1]['approval'])
    return archive


def canonical(data):
    with zipfile.ZipFile(io.BytesIO(base64.b64decode(data))) as z:
        objects={k:json.loads(z.read(k)) for k in z.namelist() if k.startswith('config/')}
        for v in objects.values():
            assert v['data'].get('enabled') is not True
            if v['data'].get('enabled') is False:v['data'].pop('enabled')
            assert 'localBinding' not in v['data']
        return objects

initial=base64.b64encode(Path(sys.argv[1]).read_bytes()).decode()
other=cycle(instance('staging'),initial)
back=cycle(instance('simulation'),other)
assert canonical(initial)==canonical(other)==canonical(back)
print('Ida e volta com',len(canonical(back)),'objetos, prévia sem escrita, recusa, idempotência e restauração OK')
