"""Etapa 117 · Fluxo A: requisito do ERP → cronograma → código → PR → CI → QA reprova → correção → pacote semanal → homologação → produção local → canário → retorno."""
import datetime as dt,json,time,uuid
import evo,plan92,ci93,qual96,sec97,art98,dep100 as M,impact109,obs103
go,no=caller(M.AREA);P,C,Q,S,A,I=plan92.AREA,ci93.AREA,qual96.AREA,sec97.AREA,art98.AREA,impact109.AREA;t=uuid.uuid4().hex[:5];code='REQ-'+t;erp='ERP '+t;t0=time.perf_counter();trail=[]
def step(n,v):trail.append(n);print(f'{len(trail):02} {n}: {v}')
# 1. Requisito e cronograma, com quem cada tarefa depende.
plan=go('new_plan','Lia',area_=P,name='Frete '+t,start='2027-01-04')['id'];E=go('save_item','Lia',area_=P,plan=plan,type='Épico',title='Frete do ERP',criteria='Pedido com frete calculado')['uid'];R=go('save_item','Lia',area_=P,plan=plan,type='Requisito',title='Calcular frete '+code,parent=E,points=3,criteria='Calcula perto\nRecusa peso inválido')['uid']
T=go('breakdown','Lia',area_=P,plan=plan,uid=R,tasks='Programar | 2 | Rui\nTestar | 1 | Carla | 1')['tarefas'];go('baseline','Ana',area_=P,plan=plan,reason='Acordo inicial');assert go('deviation',area_=P,plan=plan)['linha_de_base'];step('requisito e cronograma',f'{len(T)} tarefas com linha de base')
# 2. Impacto no ERP antes de programar.
for f,n,x in (('esquema','base','CREATE TABLE pedido (id INT PRIMARY KEY, peso DECIMAL(9,2));'),('consulta SQL','Q-frete','SELECT p.peso FROM pedido p')):go('register','Rui',area_=I,system=erp,form=f,name=n,text=x)
r=go('propose','Lia',area_=I,system=erp,table='pedido',field='peso',change='tamanho',new='12',reason='Cargas maiores');assert any(k['consumidor']=='Q-frete' for k in r['impactos']);step('impacto no ERP',f"{len(r['impactos'])} pontos")
# 3. Critérios viram casos; o código entra por PR.
go('requirement','Ana',area_=Q,code=code,title='Calcular frete',criteria='Calcula perto\nRecusa peso inválido')
for k,n,c in (('CA1','test_perto','positivo'),('CA2','test_invalido','negativo'),('CA1','test_longe','positivo')):go('case','Carla',area_=Q,requirement=code,criterion=k,name=n,scenario=c,steps='abc',expected='abc')
name='frete-'+t;proj=go('project','Rui',area_=C,name=name,branches='main, feature/*')['id'];files=lambda v,bad=False:{**ci93.SAMPLE,'frete.py':(ci93.SAMPLE['frete.py'].replace('20 + peso','30 + peso') if bad else ci93.SAMPLE['frete.py'])+f'\n\nLOTE = "{t}{v}"\n'}
def push(kind,branch,f):
    s=go('sign','Rui',area_=C,id=proj,type=kind,branch=branch,files=f);i=go('receive','Rui',area_=C,**s)['execucao'];assert go('receive','Rui',area_=C,**s)=={'execucao':i,'repetido':True};return i,go('detail','Rui',area_=C,id=i)
bad,r=push('pr','feature/frete',files('a',True));assert r['state']=='Reprovada' and r['failed']==['testes'] and not r['digest'];step('PR com erro','CI reprovou os testes; evento repetido não criou outra execução')
e=go('from_ci','Carla',area_=Q,run=bad);D=[d for d in evo.within('Aurora','Carla',Q,lambda x:list(x.items('defeito').values())) if d['requirement']==code];assert D and all(d['state']=='Aberto' for d in D);no(409,'sem evidência completa','decide','Carla',area_=C,id=bad,result='aprovar',note='tentativa');step('QA reprovado',f'{len(D)} defeito aberto pela execução')
# 4. Correção: nova revisão, reteste e decisão por outra pessoa.
fix,r=push('pr','feature/frete',files('b'));assert r['state']=='Aguardando aprovação';e=go('from_ci','Carla',area_=Q,run=fix)
for d in D:no(403,'','retest','Rui',area_=Q,id=d['id']);go('fix','Rui',area_=Q,id=d['id'],run=fix);assert go('retest','Carla',area_=Q,id=d['id'])['estado']=='Fechado'
no(403,'','decide','Rui',area_=C,id=fix,result='aprovar',note='eu mesmo');step('correção e reteste','defeito fechado na revisão nova')
def package(run,version):
    go('decide','Carla',area_=C,id=run,result='aprovar',note='Evidência completa');a=go('from_ci','Rui',area_=A,run=run,name=name,version=version);e=go('from_ci','Carla',area_=Q,run=run);go('decide','Carla',area_=Q,requirement=code,sha=e['sha'],digest=e['digest'],result='aprovar',note='Critérios atendidos')
    no(409,'Promoção bloqueada','promote','Davi',area_=A,id=a['id'],demands=code)
    for k,fm,x in (('código','sarif',{'runs':[{'results':[]}]}),('dependências','osv',{'results':[]})):go('scan','Rui',area_=S,kind=k,digest=a['digest'],format=fm,content=json.dumps(x))
    go('sign','Davi',area_=S,digest=a['digest']);go('promote','Davi',area_=A,id=a['id'],demands=code);return a
one=package(push('commit','main',files('c'))[0],'1.0.0');two=package(push('commit','main',files('d'))[0],'1.1.0');step('pacote semanal','duas versões assinadas, com o mesmo arquivo do teste')
# 5. Homologação e produção local. Autoriza quem não preparou; na janela semanal.
d0=dt.datetime(2026,12,21,12);wd=evo.within('Aurora','Davi',M.AREA,lambda x:M.policy(x,'produção'));clk=(d0+dt.timedelta(wd['weekday'])).timestamp();get=lambda i:evo.within('Aurora','Davi',M.AREA,lambda x:x.get('publicacao',i))
def release(a,env):
    p=go('prepare','Rui',artifact=a['id'],env=env,demands=code);no(403,'','authorize','Rui',id=p['id'],plan=p['plano']);no(409,'não está autorizada','advance','Davi',id=p['id'])
    if env=='produção':no(409,'janela semanal','authorize','Davi',id=p['id'],plan=p['plano'],clock=clk+86400)
    go('authorize','Davi',id=p['id'],plan=p['plano'],**({'clock':clk} if env=='produção' else {}));return p['id']
def skip(i):evo.within('Aurora','Davi',M.AREA,lambda x:x.save('publicacao',dict(x.get('publicacao',i),since=time.time()-wd['window']-1),'relógio do ensaio'))
def whole(i,env):
    for _ in M.STEPS:
        go('advance','Davi',id=i);go('traffic','Davi',id=i,requests=2000)
        while go('compare',id=i)['avaliacao']=='aguardando' and 'Amostra' in go('compare',id=i)['motivo']:go('traffic','Davi',id=i,requests=2000)
        if env=='produção':skip(i)
    assert go('advance','Davi',id=i)['estado']=='Ativa'
for env in ('homologação','produção'):whole(release(one,env),env)
hom=release(two,'homologação');whole(hom,'homologação');step('homologação e autorização','1.0.0 ativa nos dois ambientes; 1.1.0 ativa em homologação')
can=release(two,'produção');go('advance','Davi',id=can);assert get(can)['percent']==5
r=dict(estado='')
while r['estado']!='Interrompida':r=go('traffic','Davi',id=can,requests=2000,fault='erros')
b=go('revert','Davi',id=can,note='Erro acima do limite');live=evo.within('Aurora','Davi',M.AREA,lambda x:M.live(x,name,'produção'));assert b['ativo']==one['digest']==live['digest'];step('canário e retorno',r['motivo']+' → 1.0.0 ativa')
# 6. A história toda é recuperável por uma chave, e outra organização não vê nada.
f=go('follow','Carla',area_=obs103.AREA,key=code);assert {'requisito','build e teste','commit','defeito','versão','publicação'}<=set(f['tipos']),f['tipos'];no(404,'','compare','Teo','Boreal',id=can);assert t not in str(go('list','Teo','Boreal'));step('rastreio',', '.join(f['tipos']))
print(f'fluxoA117 OK · {len(trail)} passagens em {time.perf_counter()-t0:.1f} s')
