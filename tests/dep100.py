"""Etapa 100 · seleção sem demanda reprovada, autorização presa ao plano, canário com degradação e retorno, sombra sem efeito."""
import datetime as dt,json,uuid
import evo,ci93,qual96,sec97,art98,dep100 as M
go,no=caller(M.AREA);C,Q,S,A=ci93.AREA,qual96.AREA,sec97.AREA,art98.AREA;tag=uuid.uuid4().hex[:5];n='app-'+tag
p=go('project','Rui',area_=C,name=n)['id'];good,bad='REQ-'+tag,'RUIM-'+tag
for c in (good,bad):go('requirement','Ana',area_=Q,code=c,title='Frete',criteria='Calcula perto\nRecusa peso inválido');[go('case','Carla',area_=Q,requirement=c,criterion=k,name=t,scenario=s,steps='abc',expected='abc') for k,t,s in (('CA1','test_perto','positivo'),('CA2','test_invalido','negativo'),('CA1','test_longe','positivo'))]
def art(v):
    f=dict(ci93.SAMPLE);f['frete.py']+=f'\n\nLOTE = "{tag}{v}"\n';r=go('push','Rui',area_=C,id=p,type='commit',branch='main',files=f)['execucao'];go('decide','Carla',area_=C,id=r,result='aprovar',note='Evidência completa');a=go('from_ci','Rui',area_=A,run=r,name=n,version=v);e=go('from_ci','Carla',area_=Q,run=r);go('decide','Carla',area_=Q,requirement=good,sha=e['sha'],digest=e['digest'],result='aprovar',note='Completo');go('decide','Carla',area_=Q,requirement=bad,sha=e['sha'],digest=e['digest'],result='recusar',note='Texto confuso')
    for k,fm,t in (('código','sarif',{'runs':[{'results':[]}]}),('dependências','osv',{'results':[]})):go('scan','Rui',area_=S,kind=k,digest=a['digest'],format=fm,content=json.dumps(t))
    go('sign','Davi',area_=S,digest=a['digest']);go('promote','Carla',area_=A,id=a['id'],demands=good);return a
a1,a2=art('1.0.0'),art('1.1.0');H='homologação';prep=lambda a,**k:go('prepare','Rui',artifact=a['id'],env=k.pop('env',H),demands=k.pop('demands',good),**k)
r1=prep(a1,demands=f'{good}, {bad}');assert r1['demandas']==[good] and 'Texto confuso' in r1['fora'][0];no(409,'Nenhuma demanda','prepare','Rui',artifact=a1['id'],env=H,demands=bad)
no(409,'não está autorizada','advance','Davi',id=r1['id']);no(403,'','authorize','Rui',id=r1['id'],plan=r1['plano']);go('authorize','Davi',id=r1['id'],plan=r1['plano']);assert 'invalidada' in go('edit','Rui',id=r1['id'],backup='copia-001')['autorizacao'];no(409,'não está autorizada','advance','Davi',id=r1['id']);no(409,'plano mudou','authorize','Davi',id=r1['id'],plan=r1['plano'])
get=lambda i:evo.within('Aurora','Davi',M.AREA,lambda x:x.get('publicacao',i));go('authorize','Davi',id=r1['id'],plan=get(r1['id'])['hash'])
for _ in range(4):go('advance','Davi',id=r1['id']);go('traffic','Davi',id=r1['id'],requests=2000)
assert go('advance','Davi',id=r1['id'])['estado']=='Ativa'
r2=prep(a2);go('authorize','Davi',id=r2['id'],plan=r2['plano']);assert go('advance','Davi',id=r2['id'])['percentual']==5;no(409,'Amostra insuficiente','advance','Davi',id=r2['id']);assert go('compare',id=r2['id'])['variantes']=='sem amostra'
t=go('traffic','Davi',id=r2['id'],requests=100);print(t);assert t['avaliacao']=='aguardando';no(409,'Amostra insuficiente','advance','Davi',id=r2['id']);go('traffic','Davi',id=r2['id'],requests=2000)
u=[f'sessao-{i}' for i in range(3000)];cand=lambda:(lambda R:{k for k in u if M.variant(R,k)=='candidato'})(get(r2['id']));v5=cand();go('advance','Davi',id=r2['id']);v25=cand();print(len(v5),len(v25));assert v5<v25 and 100<len(v5)<200 and 650<len(v25)<850   # ninguém volta para a versão antiga
t=go('traffic','Davi',id=r2['id'],requests=800,fault='erros');print(t['motivo']);assert t['estado']=='Interrompida' and not cand();no(409,'','advance','Davi',id=r2['id']);b=go('revert','Davi',id=r2['id'],note='Erro acima do limite');assert b['ativo']==a1['digest'] and get(r1['id'])['state']=='Ativa'
for f in ('lentidão','qualidade','vazamento'):
    k=prep(a2);go('authorize','Davi',id=k['id'],plan=k['plano']);go('advance','Davi',id=k['id']);t=go('traffic','Davi',id=k['id'],requests=2000,fault=f);assert t['estado']=='Interrompida',(f,t);go('revert','Davi',id=k['id'],note='ensaio')
# Migração.
mg=lambda *s:[dict(fase=a,sql=b) for a,b in s];no(422,'publicação própria','prepare','Rui',artifact=a2['id'],env=H,demands=good,migration=mg(('expandir','ALTER TABLE t ADD c int'),('contrair','ALTER TABLE t DROP d')));no(422,'só na fase','prepare','Rui',artifact=a2['id'],env=H,demands=good,migration=mg(('expandir','DROP TABLE t')));no(409,'cópia','prepare','Rui',artifact=a2['id'],env=H,demands=good,migration=mg(('expandir','ALTER TABLE t ADD c int')));no(409,'irreversível','prepare','Rui',artifact=a2['id'],env=H,demands=good,backup='copia-002',migration=mg(('contrair','ALTER TABLE t DROP d')))
# Produção: autorização humana e janela semanal.
no(403,'Produção','set_policy','Davi',env='produção',mode='automática de baixo risco',sample=1,window=0);z=prep(a2,env='produção');assert z['estado']=='Preparada';d0=dt.datetime(2026,12,21,12);clk=lambda w:(d0+dt.timedelta(w)).timestamp();no(409,'janela semanal','authorize','Davi',id=z['id'],plan=z['plano'],clock=clk(0));go('authorize','Davi',id=z['id'],plan=z['plano'],clock=clk(3));go('advance','Davi',id=z['id']);assert 'aguardando'==go('traffic','Davi',id=z['id'],requests=2000)['avaliacao']
# Flags.
far=(dt.date.today()+dt.timedelta(5)).isoformat();go('flag','Rui',key='nova-'+tag,percent=50,until=far,owner='Rui',purpose='ensaio');F=lambda:go('flag_test',key='nova-'+tag,units=[f'u{i}' for i in range(20)]);assert 0<sum(F().values())<20 and F()==F();evo.within('Aurora','Rui',M.AREA,lambda x:x.save('flag',dict(x.get('flag','nova-'+tag),until='2026-01-01')));assert not any(F().values())
# IA: regressão → sombra sem efeito → canário degradado → retorno.
sc='chat-'+tag;W=lambda f:evo.within('Aurora','Davi',M.AREA,f);go('candidate','Lia',area_=C,scope=sc,parts={'prompt':'v1'});assert go('ai_release','Davi',scope=sc)['estado']=='candidato';no(409,'Regressão','ai_next','Davi',scope=sc);go('fixture','Carla',area_=C,scope=sc,score=.95);go('ai_next','Davi',scope=sc,fraction=50);sent=[]
def old(t,tools):return 'resposta estável'
def new(t,tools):
    assert 'exemplo.invalid' not in t if tools else True
    if tools:tools.call('enviar:email',t)
    sent.append(t);return 'resposta nova'
def shadow(x):
    out=[M.ai_answer(x,sc,f'p{i}',f's{i%40}','Contato a@exemplo.invalid',old,new) for i in range(130)];dup=M.ai_answer(x,sc,'p1','s1','Contato a@exemplo.invalid',old,new);return out,dup
out,dup=W(shadow);s=W(lambda x:x.get('ia',sc))['shadow'];print(s);assert all(o['resposta']=='resposta estável' for o in out) and dup['repetida'] and not sent and s['blocked']==s['n']>=50 and s['cost']>0 and s['agree']==0
go('ai_next','Davi',scope=sc,percent=20);R=W(lambda x:x.get('ia',sc));units=[f's{i}' for i in range(500)];va=[M.ai_variant(R,k) for k in units];assert va==[M.ai_variant(R,k) for k in units] and 60<va.count('candidato')<140
no(409,'Amostra','ai_next','Davi',scope=sc);k=W(lambda x:M.ai_record(x,sc,[(v,dict(ms=30,cost=.001,quality=.95)) for v in va]));assert k['avaliacao']=='apto';assert go('ai_next','Davi',scope=sc)['estado']=='ativo';one=W(lambda x:x.get('ia',sc))['active_revision']
go('candidate','Lia',area_=C,scope=sc,parts={'prompt':'v2','embeddings':'e2'});go('fixture','Carla',area_=C,scope=sc,score=.95);go('ai_release','Davi',scope=sc);go('ai_next','Davi',scope=sc,fraction=50);W(shadow);go('ai_next','Davi',scope=sc,percent=40);R=W(lambda x:x.get('ia',sc));k=W(lambda x:M.ai_record(x,sc,[(M.ai_variant(R,q),dict(ms=30,cost=.001,quality=.6 if M.ai_variant(R,q)=='candidato' else .95)) for q in units]));print(k);assert k['estado']=='revertido' and k['ativa']==one and W(lambda x:x.get('ia',sc))['active_parts']['prompt']=='v1'
no(404,'','compare','Teo','Boreal',id=r1['id']);print('dep100 OK')
