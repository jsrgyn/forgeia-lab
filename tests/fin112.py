"""Etapa 112 · conciliação com valores conhecidos, disputa de saldo, tentativa após tempo esgotado, tarifa ausente e cache por escopo."""
import threading,time,uuid
import evo,fin112 as M,obs103,motor103 as motor
from fastapi import HTTPException
go,no=caller(M.AREA);t=uuid.uuid4().hex[:6];W=lambda f,w='Davi',p='Aurora':evo.within(p,w,M.AREA,f);n='Fornecedor '+t;d='D-'+t
go('tariff','Davi',provider=n,item='ferramenta',unit='chamada',value=.25,source='Tabela fictícia');go('tariff','Davi',provider=n,item='servidor',unit='hora',value=2.0,source='Tabela fictícia');no(403,'','tariff','Lia',provider=n,item='x',unit='hora',value=1,source='abc');no(422,'retroativa','tariff','Davi',provider=n,item='servidor',unit='hora',value=9,source='abc',since='2020-01-01')
H=lambda item,key,sec=0,kind='ferramenta',who='Rui',**k:go('reserve',who,kind=kind,provider=n,item=item,seconds=sec,key=key+t,demanda=d,**k)
# Cinco execuções conhecidas, uma repetição e uma sem tarifa: 0,25 + 0,25 + 0,25 + 1,00 + 3,00 = 4,75.
ids=[H('ferramenta',k)['id'] for k in 'abc']+[H('servidor','d',3600,'infraestrutura')['id'],H('servidor','e',3600,'infraestrutura')['id']]
for i,s in zip(ids,(0,0,0,1800,5400)):go('settle','Rui',id=i,seconds=s)
again=H('ferramenta','a');assert again['repetida'] and again['id']==ids[0];assert go('settle','Rui',id=ids[3],seconds=1800)['situacao']=='Já conciliada';no(409,'outros números','settle','Rui',id=ids[3],seconds=99);no(404,'','settle','Lia',id=ids[3],seconds=1)
u=H('sem preço','u');assert 'desconhecido' in u['estimado'];go('settle','Rui',id=u['id'],seconds=1)
R=lambda:[r for r in W(M.ledger) if r['provider']==n];T=M.totals(R());assert T==dict(registros=6,medido='BRL 4.750000',estimado='—',sem_tarifa=1),T
for k in M.DIMS:assert abs(sum(sum(g['medido'].values()) for g in M.by(R(),M.DIMS[k]).values())-4.75)<1e-9,k
# Preço novo não altera o que já aconteceu; a diferença para a fatura fica visível.
W(lambda x:x.save('preco',dict(provider=n,item='ferramenta',unit='chamada',value=9.0,currency='BRL',since=time.time(),source='nova')));assert M.totals(R())['medido']=='BRL 4.750000';z=H('ferramenta','f');assert z['estimado']=='BRL 9';assert go('settle','Rui',id=z['id'],charged=9.5)['diferenca_da_fatura']==.5
# Disputa: saldo para uma só. As duas pedem ao mesmo tempo e uma é recusada antes da chamada.
W(lambda x:x.save('preco',dict(provider=n,item='par',unit='chamada',value=1.0,currency='BRL',since=time.time(),source='nova')));ag='Agente '+t;lim=go('limit','Davi',scope='Agente',key=ag,period='total',money=1.5)['id'];res=[]
def race(i):
    for _ in range(20):
        try:res.append(H('par','r'+str(i),agente=ag)['situacao']);return
        except HTTPException as e:
            if 'Orçamento' in str(e.detail):res.append('recusada');return
            time.sleep(.05)
th=[threading.Thread(target=race,args=(i,)) for i in range(2)];[k.start() for k in th];[k.join() for k in th];assert sorted(res)==['Reservada','recusada'],res
# Tempo esgotado mantém o valor e impede a nova tentativa; liberar só vale quando não houve chamada.
r=next(r for r in W(lambda x:list(x.items('reserva').values())) if r['scope'].get('Agente')==ag);go('lose','Rui',id=r['id']);no(409,'passaria do teto','reserve','Rui',kind='ferramenta',provider=n,item='par',agente=ag);no(409,'','release','Rui',id=r['id'],note='não chamou');go('limit','Davi',scope='Agente',key=ag,period='total',money=2.5);q=H('par','n',agente=ag);go('release','Rui',id=q['id'],note='não chamou');assert W(lambda x:M.used(x.get('limite',lim),M.ledger(x),dict(Agente=ag)))['money']==1.0
no(409,'desconhecido','reserve','Rui',kind='ferramenta',provider=n,item='sem preço',agente=ag);H('par','v',agente=ag);assert any(a['limit']==lim and a['pct']>=80 for a in W(lambda x:list(x.items('alerta').values())))
# Requisição de modelo: o saldo é conferido antes de cada tentativa e a saída fica limitada.
ask=lambda refs,q='Qual o prazo?',fault='',who='Rui',feature='ensaio',docs=None:evo.within('Aurora',who,obs103.AREA,lambda x:obs103.ask(x,q,feature=feature,refs=refs,fault=fault,docs=docs)[:2]);D=[dict(id='f'+t,title='Prazo',text='O prazo é de dez dias.',klass='Pública',version=1)]
b='Teto '+t;go('limit','Davi',scope='Agente',key=b,period='total',calls=1);r,a=ask(dict(agente=b),fault='timeout',docs=D);assert r['status']=='recusada' and r['http']==402 and 'tentativa 2' in r['reason'] and r['usage']['chamadas']==1 and a is None,r
r,_=ask(dict(agente=b),docs=D);assert r['status']=='recusada' and r['usage']['chamadas']==0
# Herança: cada sessão tem seu próprio saldo, e o agente sem limite próprio ainda obedece ao da demanda.
s='S'+t;go('limit','Davi',scope='Tarefa',key=s,period='total',calls=1);assert ask(dict(agente='Livre '+t,demanda=s),docs=D)[0]['status']=='ok';assert 'Tarefa '+s in ask(dict(agente='Outro '+t,demanda=s),docs=D)[0]['reason']
l=go('limit','Davi',scope='Sessão',key='*',period='total',calls=1)['id'];assert ask(dict(sessao='1'+t),docs=D)[0]['status']=='ok' and ask(dict(sessao='2'+t),docs=D)[0]['status']=='ok' and ask(dict(sessao='1'+t),docs=D)[0]['status']=='recusada';go('unlimit','Davi',id=l)
# Cache: acerto, permissão, fonte nova, prompt, organização, classe sensível, prazo e expurgo.
no(409,'sensível','cache_policy','Davi',on=True,classes=['Sensível']);old=W(lambda x:x.items('cache').get('politica'));go('cache_policy','Davi',on=True,minutes=30,classes=['Pública','Interna'],features=['ensaio'])
hit=lambda who='Rui',docs=D,p='Aurora',q='Qual o prazo '+t+'?',cfg=None:(lambda r:(r['cached'],r['usage']['chamadas']))(evo.within(p,who,obs103.AREA,lambda x:obs103.ask(x,q,cfg,docs=docs)[0]))
assert hit()==(False,1) and hit()==(True,0) and hit('Lia')==(True,0);assert hit('Carla')==(False,1),'classes diferentes';N=[dict(D[0],text='O prazo é de vinte dias.',version=2)];assert hit(docs=N)==(False,1);assert hit(cfg=motor.config(prompt_version=2))==(False,1);assert hit('Bruno',p='Boreal')==(False,1)
S=[*D,dict(id='p'+t,title='Contato',text='O prazo do contato é outro.',klass='Pessoal',version=1)];assert hit('Carla',S)==(False,1) and hit('Carla',S)==(False,1);assert hit('Rui',S)==(True,0)
r=ask({},'Qual o prazo '+t+'?',docs=D)[1];assert 'dez dias' in r['text'];W(lambda x:x.c.execute("UPDATE conteudo107 SET expires=clock_timestamp()-interval '1 minute' WHERE kind='cache' AND project='Aurora'"));assert hit()==(False,1);assert go('purge','Davi')['apagadas']>=1 and hit()==(False,1)
def deny(x):
    x.job='Autoria';x.check=lambda a:(_ for _ in ()).throw(PermissionError());return obs103.ask(x,'Qual o prazo '+t+'?',docs=D)[0]
r=evo.within('Aurora','Rui',obs103.AREA,deny);assert r['status']=='recusada' and not r['cached']
go('cache_policy','Davi',on=False);W(lambda x:old and old['on'] and x.save('cache',old))
# Previsão exige três dias; comparação mostra premissas.
now=M.month()+10*86400;E=lambda k:dict(ts=M.month()+k*86400,money=dict(BRL=1.0),unknown=0);assert W(lambda x:M.forecast(x,[E(1),E(2)],now))[0] is None;import calendar;g=time.localtime(now);assert W(lambda x:M.forecast(x,[E(1),E(2),E(3)],now))[0]['BRL']==round(3*calendar.monthrange(g.tm_year,g.tm_mon)[1]/10,6)
c=go('compare','Lia',volume=10,hourly=60.0,manual=30.0,assisted=10.0,rework=10.0,ai_cost=1.0);assert (c['manual'],c['assistida'],c['diferenca'])==('BRL 300.00','BRL 120.00','BRL 180.00')
for l in W(lambda x:[l['id'] for l in x.items('limite').values() if l['active'] and t in l['key']]):go('unlimit','Davi',id=l)
assert go('report','Ana',dimension='fornecedor')['total']['registros']>0;go('list','Eva','Boreal');print('fin112 OK')
