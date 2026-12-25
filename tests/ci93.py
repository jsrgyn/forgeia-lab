"""Etapa 93 · evento assinado e idempotente, testes reais isolados, promoção bloqueada e contrato de regressão de IA."""
import copy,uuid
import evo,ci93 as M
go,no=caller(M.AREA);tag=uuid.uuid4().hex[:5]
p=go('project','Rui',name='Frete '+tag,branches='main, feature/*')['id']
run=lambda i:go('detail','Rui',id=i)
def send(type,branch='main',files=None,who='Rui',delivery=None):
    s=go('sign',who,id=p,type=type,branch=branch,**({'files':files} if files else {}),**({'delivery':delivery} if delivery else {}));return go('receive',who,**s)['execucao'],s
i,s=send('commit');r=run(i);print({k:(v['status'],v['log'][:60]) for k,v in r['stages'].items()},r['seconds']);assert r['state']=='Aguardando aprovação' and r['stages']['testes']['count']['passou']==3 and r['stages']['cobertura']['project']==100.0,r
n=len(go('list')['sections'][0]['cards']);again=go('receive','Rui',**s);assert again=={'execucao':i,'repetido':True} and len(go('list')['sections'][0]['cards'])==n
bad=copy.deepcopy(s);bad['event']['branch']='outra';no(403,'Assinatura','receive','Rui',**bad)
t=go('sign','Rui',id=p,type='pr',branch='feature/x',delivery=s['event']['delivery']);no(409,'conteúdo diferente','receive','Rui',**t)
assert go('receive','Rui',**go('sign','Rui',id=p,type='commit',branch='experimento'))['execucao'] is None
# Teste vermelho impede promoção; correção gera outra revisão.
f=copy.deepcopy(M.SAMPLE);f['frete.py']=f['frete.py'].replace('20 + peso','30 + peso');i2,_=send('commit','feature/x',f);r2=run(i2);assert r2['state']=='Reprovada' and r2['failed']==['testes'] and r2['stages']['pacote']['status']=='bloqueada' and not r2['digest'],r2;no(409,'sem evidência completa','decide','Carla',id=i2,result='aprovar',note='tentar')
# PR com código novo sem teste cai na cobertura do código alterado, embora o projeto passe.
g=copy.deepcopy(M.SAMPLE);g['frete.py']+='\n\ndef desconto(valor):\n    if valor > 100:\n        return valor * 0.9\n    return valor\n';i3,_=send('pr','feature/y',g);r3=run(i3);c=r3['stages']['cobertura'];print(c['log']);assert r3['state']=='Reprovada' and 'código alterado' in c['log'] and c['missing'],r3
q=copy.deepcopy(M.SAMPLE);q['frete.py']='def frete(:\n';assert run(send('commit',files=q)[0])['failed']==['compilar']
q=copy.deepcopy(M.SAMPLE);q['test_frete.py']='import unittest\n';assert run(send('commit',files=q)[0])['stages']['testes']['status']=='sem teste'
q=copy.deepcopy(M.SAMPLE);q['frete.py']+='\n\ndef x():\n    try:\n        frete(1, 1)\n    except:\n        pass\n';q['test_frete.py']=q['test_frete.py'].replace('from frete import frete','from frete import frete, x').replace('def test_perto(self):','def test_x(self):\n        x()\n\n    def test_perto(self):');assert 'qualidade' in run(send('commit',files=q)[0])['failed']
# Sem rede e sem credencial dentro do executor.
q=copy.deepcopy(M.SAMPLE);q['test_frete.py']+='\n    def test_isolado(self):\n        import os, socket\n        self.assertFalse([k for k in os.environ if "SECRET" in k or "KEY" in k])\n        self.assertFalse(os.path.exists("/run/secrets") and os.listdir("/run/secrets"))\n        with self.assertRaises(OSError):\n            socket.create_connection(("192.0.2.1", 80), 1)\n';z=run(send('commit',files=q)[0]);assert z['stages']['testes']['count']['passou']==4,z
# Promoção independente, digest reproduzível e cancelamento.
no(403,'','decide','Rui',id=i,result='aprovar',note='eu mesmo');a=go('decide','Carla',id=i,result='aprovar',note='Evidência completa');d=go('download','Rui',id=i);assert d['info']['digest']==a['pacote']==M.package(M.SAMPLE,'Frete '+tag,r['sha'][:12])[0]
j,_=send('commit');go('cancel','Rui',id=j);no(409,'','decide','Carla',id=j,result='aprovar',note='cancelada')
# Executor fora do ar não aprova.
import tech67
old=tech67.sidecar;tech67.sidecar=lambda *a,**k:(_ for _ in ()).throw(OSError('fora'))
try:u=run(send('commit')[0])
finally:tech67.sidecar=old
assert u['state']=='Indisponível' and u['stages']['testes']['status']=='indisponível',u
# IA: candidato pendente bloqueia o projeto até existir resultado da mesma revisão.
sc='resumo-'+tag;c1=go('candidate','Lia',scope=sc,target=p,parts={'prompt':'Resuma com fonte','modelo':'local-pequeno'});assert run(send('commit')[0])['failed']==['regressao_ia']
no(409,'Sem resultado','activate','Ana',scope=sc);assert go('preview','Lia',scope=sc)['ativo'] is False;no(403,'','fixture','Lia',scope=sc,score=.95)
assert go('fixture','Carla',scope=sc,score=.5)['decisao']=='reprovado';no(409,'mínimo','activate','Ana',scope=sc);assert go('fixture','Carla',scope=sc,status='indisponível')['decisao']=='indisponível';no(409,'indisponível','activate','Ana',scope=sc)
go('fixture','Carla',scope=sc,score=.95);w=send('commit')[0];assert run(w)['state']=='Aguardando aprovação'
for part in M.PARTS:
    n=go('candidate','Lia',scope=sc,parts={part:'mudança '+part});assert n['mudou']==[part] and n['situacao']=='Resultado é de outra revisão',n
no(409,'deixou de valer','decide','Carla',id=w,result='aprovar',note='revisão antiga');go('fixture','Carla',scope=sc,score=.99,revision=c1['revisao']);no(409,'outra revisão','activate','Ana',scope=sc)
go('fixture','Carla',scope=sc,score=.99,days=-1);no(409,'vencido','activate','Ana',scope=sc);go('fixture','Carla',scope=sc,score=.99);no(403,'','activate','Lia',scope=sc);assert 'ensaio' in go('activate','Ana',scope=sc)['estado']
# Conectores.
gh=go('event',connector='GitHub Actions',payload={'pull_request':{'head':{'ref':'f','sha':'a'*40},'base':{'ref':'main'}}});gl=go('event',connector='GitLab CI/CD',payload={'object_kind':'merge_request','object_attributes':{'source_branch':'f','last_commit':{'id':'a'*40},'target_branch':'main'}});assert gh==gl;no(422,'não envia','event',connector='Argo CD',payload={})
assert len(M.CONNECTORS)==8 and go('contract',connector='Jenkins',operation='cancelar')['pedido']['path'].endswith('/stop');no(409,'sem interface','contract',connector='Flux CD',operation='ler logs')
no(404,'','detail','Bruno','Boreal',id=i);no(404,'','cancel','Bruno','Boreal',id=i)
print('ci93 OK')
