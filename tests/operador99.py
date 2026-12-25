"""Etapas 99 e 100 no host · Compose real autorizado, desvio e destruição; canário entre dois serviços reais com retorno."""
import json,subprocess,sys,time
sys.path.insert(0,'.')
import efemero95 as E
def api(code):return json.loads(E.docker('exec','-i',E.API,'python','-B','-c','import json,uuid,evo,ci93,env95,iac99,dep100\ncall=lambda w,a,o,**k:evo.call("Aurora",w,a,o,k)\n'+code).split('T99')[-1])
run=lambda *a:subprocess.run(['sh','iac99',*a],capture_output=True,text=True)
assert 'válida' in run('validate').stdout and 'observados' in run('inventory').stdout
S='real'+hex(int(time.time()))[-5:];Y=f'services:\n  painel:\n    image: {"laboratorio-python"}\n    command: ["python", "-c", "import time; time.sleep(600)"]\n    mem_limit: 64m\n'
p=api(f"p=call('Rui',iac99.AREA,'plan',stack={S!r},source={Y!r});print('T99'+json.dumps(p))");r=run('apply',p['id']);assert r.returncode and 'autorização' in r.stderr,r
try:
    api(f"call('Davi',iac99.AREA,'authorize',id={p['id']!r},plan={p['plano']!r});print('T99'+json.dumps(1))");r=run('apply',p['id']);assert 'Aplicado' in r.stdout,r
    i=json.loads(E.docker('inspect',f'forgeia99-{S}-painel-1'))[0]['HostConfig'];assert i['ReadonlyRootfs'] and i['CapDrop']==['ALL'] and i['Memory']==64<<20 and not i['PortBindings'];assert 'Sem desvio' in run('drift',S).stdout
    E.docker('update','--memory','48m','--memory-swap','48m',f'forgeia99-{S}-painel-1');assert 'memória 48m, plano 64m' in run('drift',S).stdout
finally:print(run('destroy',S).stdout.strip())
assert not E.docker('ps','-aq','--filter','label=forgeia.step=99')
# Canário: versão estável e candidata em contêineres separados; a candidata falha em parte dos pedidos.
v=api('''
for e in evo.within('Aurora','Davi',env95.AREA,lambda x:[e for e in x.items('ambiente').values() if e['state'] in ('Solicitado','Ativo')]):call('Davi',env95.AREA,'end',id=e['id'])
p=call('Rui',ci93.AREA,'project',name='Canário real')['id'];out=[]
for b,c in (('estavel',lambda s:s),('candidata',lambda s:s.replace('if peso <= 0','if peso <= 0 or peso % 3 == 0'))):
    f=dict(ci93.SAMPLE);f['frete.py']=c(f['frete.py']);i=call('Rui',ci93.AREA,'push',id=p,type='pr',branch=b,files=f)['execucao'];out.append(call('Rui',env95.AREA,'request',run=i,minutes=10))
def make(x):
    r=dict(name='canario-real-'+uuid.uuid4().hex[:4],version='1.1.0',artifact='-',digest='candidata',previous=dict(artifact='-',digest='estavel',version='1.0.0'),stage='laboratório',strategy='canário',steps=[25,100],demands=['ensaio'],excluded=[],migration=[],risk='nenhuma',recovery='',backup='',flags=[],step=-1,percent=0,state='Autorizada',metrics={},history=[]);h=dep100.plan_hash(r);return x.save('publicacao',dict(r,hash=h,authorization=dict(by='Davi',hash=h,at=evo.now())))['id']
i=evo.within('Aurora','Davi',dep100.AREA,make);call('Davi',dep100.AREA,'advance',id=i);print('T99'+json.dumps(dict(env=out,id=i)))''')
res={e['nome']:e['estado'] for e in E.sync()};A,B=v['env'];assert res[A['nome']]==res[B['nome']]=='Ativo',res
key=lambda e:json.loads((E.HOME/f"forgeia95-{e['nome']}.json").read_text());K={'estável':key(A),'candidato':key(B)};I=v['id'];names=[f'sessao-{n}' for n in range(160)]
route=lambda:api(f"r=evo.within('Aurora','Davi',dep100.AREA,lambda x:x.get('publicacao',{I!r}));print('T99'+json.dumps([dep100.variant(r,u) for u in {names!r}]))")
def hit(kind,n):
    t=time.perf_counter()
    try:E.get(K[kind]['port'],K[kind]['token'],f'/chamar?modulo=frete&funcao=frete&args=[{n%7+1},10]');bad=False
    except OSError:bad=True
    return [kind,dict(ms=(time.perf_counter()-t)*1000,error=bad,cost=.001)]
before=E.get(K['estável']['port'],K['estável']['token'])['dados'];w=route();assert w==route() and 20<w.count('candidato')<60;out=[hit(k,n) for n,k in enumerate(w)]
r=api(f"r=evo.within('Aurora','Davi',dep100.AREA,lambda x:dep100.record(x,{I!r},json.loads({json.dumps(out)!r})));print('T99'+json.dumps(r))");print(r);assert r['estado']=='Interrompida' and 'erro' in r['motivo'];w=route();assert set(w)=={'estável'} and not any(hit(k,n)[1]['error'] for n,k in enumerate(w[:40]));assert E.get(K['estável']['port'],K['estável']['token'])['dados']==before
api(f"[call('Rui',env95.AREA,'end',id=i) for i in {[A['id'],B['id']]!r}];print('T99'+json.dumps(1))");E.sync();print('operador99 OK')
