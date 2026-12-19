"""Run with sh after sourcing engine.sh, with all three local portals open."""
import json
import ssl
from pathlib import Path
import subprocess
from urllib.request import Request, urlopen
from urllib.error import HTTPError

def docker(*args):
    return subprocess.check_output(['docker',*args],text=True).strip()

images, identities = set(), set()
for port, name in enumerate(('simulation','staging','production'),4232):
    project = 'forgeia33-'+name
    api = project+'-api-1'
    folder=Path('.local/share/33')/name
    if (folder/'certificate').exists():
        folder=folder/(folder/'certificate').read_text()
    tls = None if name=='simulation' else ssl.create_default_context(cafile=folder/'tls_cert')
    url = ('https' if tls else 'http')+f'://127.0.0.1:{port}'
    assert docker('network','inspect',project+'_default','--format','{{.Internal}}')=='true'
    images.add(tuple(docker('inspect','--format','{{.Image}}',project+'-'+service+'-1')
                     for service in ('api','worker','web')))
    assert set(json.load(urlopen(url+'/api/health',context=tls,timeout=5)).values())=={'ok'}
    assert url in urlopen(url,context=tls,timeout=5).read().decode()
    req = Request(url+'/api/session/Ana',data=b'{}', headers={
        'Content-Type':'application/json','Origin':url,'X-Lab':'1'})
    try:
        with urlopen(req,context=tls,timeout=5) as response:
            assert name=='simulation' and response.status==200
    except HTTPError as e:
        assert name!='simulation' and e.code==403
    identities.add(docker('exec',api,'python','-c',"""
from db import connect, target, verify
with connect() as c:
    from backlog import context, dict_row
    if not target.startswith('production-'):
        context(c.cursor(row_factory=dict_row),'Aurora','Ana')
    assert c.execute("select count(*) from projects where project='Aurora'").fetchone()==(int(not target.startswith("production-")),)
    assert c.execute("select count(*) from projects where project='Boreal'").fetchone()==(0,)
    print(c.execute('select id from heartbeat').fetchone()[0])
    try:
        verify(c,target+'wrong')
    except ValueError:
        pass
    else:
        raise AssertionError()
"""))
    for change in ['FORGEIA_ENV=', 'FORGEIA_ENV=wrong','FORGEIA_DEBUG=1','FORGEIA_CALLBACK=http://invalid']:
        p=subprocess.run(['docker','exec','-e',change,api,'python','-c','import db'],
                         capture_output=True)
        assert p.returncode and b'ValueError' in p.stderr
    print(name,'saúde, rede interna, faixa, acesso e recusas OK')
assert len(images)==1 and len(identities)==3
print('Mesmas imagens, três bancos distintos, Aurora apenas nos ensaios com dados')
# A committed synthetic marker must stay in the simulation database.
import uuid
marker = 'probe_' + uuid.uuid4().hex
for profile in ('simulation','staging','production'):
    container = 'forgeia33-'+profile+'-api-1'
    docker('exec',container,'python','-c',f"""
from db import connect
from catalog import scope, dict_row, run, Action
with connect() as db:
    c=db.cursor(row_factory=dict_row)
    if '{profile}'!='production': scope(c,'Aurora','Ana')
    if '{profile}'=='simulation':
        run(c,'Aurora','Ana',Action(op='search',text='{marker}'))
    assert c.execute("SELECT count(*) n FROM ledger WHERE data->>'term'='{marker}'").fetchone()['n']==int('{profile}'=='simulation')
""")
print('Marcador exclusivo de simulation OK')
