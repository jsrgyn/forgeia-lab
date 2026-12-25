"""Etapa 95 · no host: duas revisões simultâneas isoladas, falha de criação, expiração de uma e a outra em funcionamento."""
import json,subprocess,sys,urllib.error
from pathlib import Path
sys.path.insert(0,'.')
import efemero95 as M
def api(code):return json.loads(M.docker('exec','-i',M.API,'python','-B','-c','import json,copy,evo,ci93,env95\n'+code).split('T95')[-1])
r=api('''
E=env95.AREA;C=ci93.AREA;call=lambda w,a,o,**k:evo.call('Aurora',w,a,o,k)
for e in evo.within('Aurora','Davi',E,lambda x:[e for e in x.items('ambiente').values() if e['state'] in env95.OPEN]):call('Davi',E,'end',id=e['id'])
p=call('Rui',C,'project',name='Efêmero')['id'];out=[]
for branch,change in (('feature/a',lambda s:s),('feature/b',lambda s:s.replace('20 + peso','25 + peso')),('feature/falha',lambda s:s+'\\nraise RuntimeError("falha controlada")\\n')):
    f=copy.deepcopy(ci93.SAMPLE);f['frete.py']=change(f['frete.py']);i=call('Rui',C,'push',id=p,type='pr',branch=branch,files=f)['execucao'];out.append(call('Rui',E,'request',run=i,minutes=30))
print('T95'+json.dumps(out))''')
A,B,F=r;res={e['nome']:e for e in M.sync()};print(json.dumps(list(res.values()),ensure_ascii=False));assert res[A['nome']]['estado']==res[B['nome']]['estado']=='Ativo' and res[F['nome']]['estado']=='Falhou'
N=lambda e:'forgeia95-'+e['nome'];S=lambda e:json.loads((M.HOME/(N(e)+'.json')).read_text());call=lambda e:M.get(S(e)['port'],S(e)['token'],'/chamar?modulo=frete&funcao=frete&args=[2,200]')['resultado']
assert M.docker('inspect',N(F),check=False).returncode and M.docker('network','inspect',N(F),check=False).returncode,'a falha deixou recurso'
assert (call(A),call(B))==(22,27) and S(A)['sha']!=S(B)['sha']
for e in (A,B):
    try:M.get(S(e)['port'],'errado');raise AssertionError('aceitou código inválido')
    except urllib.error.HTTPError as x:assert x.code==401
try:M.get(S(B)['port'],S(A)['token']);raise AssertionError('código de A abriu B')
except urllib.error.HTTPError as x:assert x.code==401
# Isolamento: sem alcançar o outro ambiente, o banco, segredos ou o socket do motor; raiz somente leitura.
ip=lambda n:next(iter(json.loads(M.docker('inspect',n))[0]['NetworkSettings']['Networks'].values()))['IPAddress'];# GPG_KEY é a impressão digital pública que a imagem oficial do Python declara; não é credencial.
probe='''
import json,os,socket,sys
def ok(h,p):
    try:socket.create_connection((h,p),1).close();return True
    except OSError:return False
def write():
    try:open("/srv/x","w");return True
    except OSError:return False
print(json.dumps(dict(self=ok("127.0.0.1",8080),peer=ok(sys.argv[1],8080),db=ok(sys.argv[2],5432),sock=os.path.exists("/var/run/docker.sock"),secrets=os.path.exists("/run/secrets"),env=[k for k in os.environ if k!="GPG_KEY" and any(s in k for s in ("KEY","TOKEN","SECRET","PASS"))],write=write())))'''
got=json.loads(M.docker('exec',N(A),'python','-c',probe,ip(N(B)),ip('forgeia33-simulation-db-1')));print(got);assert got==dict(self=True,peer=False,db=False,sock=False,secrets=False,env=[],write=False)
h=json.loads(M.docker('inspect',N(A)))[0]['HostConfig'];assert h['Memory']==96<<20 and h['PidsLimit']==32 and h['PortBindings']['8080/tcp'][0]['HostIp']=='127.0.0.1' and not h['Privileged'] and not h['Binds']
api(f"evo.call('Aurora','Carla',env95.AREA,'expire',dict(id={A['id']!r}));print('T95'+json.dumps(1))");res=M.sync();assert res==[dict(nome=A['nome'],estado='Expirado')],res
assert M.docker('inspect',N(A),check=False).returncode and call(B)==27
v=api("v=evo.call('Aurora','Rui',env95.AREA,'list',{});print('T95'+json.dumps({c['key']:[c['badge'],c['lines']] for c in v['sections'][1]['cards']}))");assert v[A['id']][0]=='Expirado' and any('GET /chamar' in l for l in v[A['id']][1]) and 'falha controlada' in str(v[F['id']][1]),v[F['id']]
assert not any(S(B)['token'] in l for c in v.values() for l in c[1])
# Recurso alheio, ainda que com o mesmo prefixo, nunca é removido.
M.docker('network','create','--subnet','10.95.250.0/28','forgeia95-alheio')
try:
    try:M.remove('forgeia95-alheio');raise AssertionError('removeu recurso sem rótulo')
    except RuntimeError as x:assert 'não pertence' in str(x)
finally:M.docker('network','rm','forgeia95-alheio')
api(f"evo.call('Aurora','Rui',env95.AREA,'end',dict(id={B['id']!r}));print('T95'+json.dumps(1))");assert M.sync()==[dict(nome=B['nome'],estado='Encerrado')] and M.listing()==[]
print('efemero95 OK')
