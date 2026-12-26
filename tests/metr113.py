"""Etapa 113 · métricas contra conta independente, fila contra a teoria, qualidade da IA com recusa e avaliação inconclusiva."""
import statistics as st,time,uuid
from datetime import datetime,timedelta
import evo,metr113 as M,obs103,aval105
go,no=caller(M.AREA);t=uuid.uuid4().hex[:6];W=lambda f,w='Davi',p='Aurora':evo.within(p,w,M.AREA,f)
pack('113',6)
# Conta independente direto do diário.
def raw(x):
    out={}
    for r in x.c.execute("SELECT info FROM admin_log WHERE area='Produto e planejamento' AND info->>'kind'='item' AND info->>'project'='Aurora' ORDER BY seq").fetchall():out.setdefault(r['info']['id'],[]).append(r['info'])
    P=lambda s:datetime.fromisoformat(s);lead=[]
    for H in out.values():
        if H[-1]['state']!='Concluído':continue
        i=len(H)-1
        while i and H[i-1]['state']=='Concluído':i-=1
        if P(H[i]['at']).timestamp()>=time.time()-30*86400:lead.append((P(H[i]['at'])-P(H[0]['at'])).total_seconds()/3600)
    return lead
L=W(raw);V=W(lambda x:M.metric_values(x,30));assert V['lead']==(round(st.median(L),4) if L else None,len(L)) and V['throughput'][0]==len(L),(V['lead'],len(L))
# Projeto sem movimento devolve ausência, não zero.
B=evo.within('Boreal','Eva',M.AREA,lambda x:M.metric_values(x,1,datetime.now(M.people.tz())-timedelta(days=4000)));assert all(B[k][0] is None for k in ('lead','cycle','atendimento','recuperacao','falha')),B;assert {'formula','unidade','fonte','responsavel','atualizacao','fuso','amostra','periodo'}<=set(W(lambda x:M.catalog(x))[0])
# Fila de uma pessoa, 24 h: ocupação 50% e espera teórica igual à duração média (M/M/1).
S=lambda **k:dict(name='x',arrivals=12,days=365,stages=[dict(dict(name='A',people=1,mean=1.0,start=0,hours=24,limit=0),**k)]);R=[M.queue(M.scenario(S()),i) for i in range(1,9)];w=st.mean(r['etapas'][0]['espera_media_h'] for r in R);u=st.mean(r['etapas'][0]['ocupacao_pct'] for r in R);assert .85<w<1.15 and 47<u<53,(w,u);assert M.queue(M.scenario(S()),3)==M.queue(M.scenario(S()),3)
assert M.shift(17,2,8,10)==33 and M.shift(3,1,8,8)==9   # atravessa a noite; começa só no turno
two=dict(name='y',arrivals=4,days=60,stages=[dict(name='Dev',people=3,mean=2,hours=8,limit=0),dict(name='Rev',people=1,mean=3,hours=8,limit=0)]);r=go('compare','Lia',scenarios=[two,dict(two,name='z',stages=[two['stages'][0],dict(two['stages'][1],people=2)])]);a,b=r['cenarios'];assert a['gargalo']=='Rev' and b['lead_medio_h']<a['lead_medio_h'] and 'Simulado' in r['natureza']
tight=M.queue(M.scenario(dict(two,stages=[two['stages'][0],dict(two['stages'][1],limit=1)])),1);loose=M.queue(M.scenario(two),1);assert tight['etapas'][1]['espera_media_h']<=loose['etapas'][1]['espera_media_h'];no(422,'people','compare','Lia',scenarios=[dict(two,stages=[dict(name='q',mean=1)])]);N=lambda:W(lambda x:x.c.execute("SELECT count(*) n FROM admin_log WHERE area=%s OR (actor='Lia' AND area='Produto e planejamento')",(M.AREA,)).fetchone()['n']);n=N();go('quick','Lia',arrivals=4.0,dev_people=3,dev=5.0,review_people=1,review=2.0);assert N()==n,'simular não altera nada'
# Qualidade: 4 requisições de amostra com um grupo próprio: certa, errada, inconclusiva e recusada.
base=W(lambda x:dict(list(x.items('requisicao',obs103.AREA).values())[-1]));P='amostra-'+t
def seed(x):
    y=x.of(obs103.AREA);use=dict(entrada=10,saida=5,cache=0,chamadas=1,custos=dict(BRL=.5),sem_tarifa=0,estimadas=1,tarifas=[]);ids=[]
    for k,(s,ms) in enumerate((('ok',10),('ok',20),('falhou',900),('recusada',1))):ids.append(y.save('requisicao',dict({k_:v for k_,v in base.items() if k_ not in ('id','author','created')},id=evo.new(),prompt=P,prompt_version=1,status=s,ms=ms,ts=time.time(),cached=False,saved={},usage=dict(use,chamadas=0,custos={}) if s!='ok' else use),'amostra')['id'])
    x.of(aval105.AREA).save('relatorio',dict(suite_name='Amostra '+t,suite='x',rows=[dict(case='c1',ok=True,bad=[],request=ids[0]),dict(case='c2',ok=False,bad=['fidelidade'],request=ids[1]),dict(case='c3',ok=False,bad=['indisponível'],request=ids[2])]),'amostra');return ids
I=W(seed);g=next(g for g in W(lambda x:M.ai_quality(x,1,'prompt')) if g['grupo']==P+' v1');assert (g['requisicoes'],g['recusadas'],g['falhas'],g['inconclusivas'])==(4,1,1,1) and g['casos_aprovados']=='1/2 (50.0%)' and g['fundamentadas']=='1/2 (50.0%)' and g['cobertura']=='2/4 (50.0%)' and g['p95_ms']==20 and g['custo_por_requisicao']=='BRL 0.500000 em 2',g
o=go('trace','Rui',id=I[1]);assert o['caso_de_ouro']['resultado']=='reprovado' and o['rastro']['trace'];assert go('trace','Rui',id=I[2])['caso_de_ouro']['resultado']=='inconclusivo';no(403,'','trace','Lia',id=I[0]) if base['actor_ref']!=obs103.ref('Lia') else None
go('quality','Carla',by='tarefa');go('list','Eva','Boreal');W(lambda x:[x.of(aval105.AREA).save('relatorio',dict(k,rows=[]),'encerrar amostra') for k in list(x.items('relatorio',aval105.AREA).values()) if k.get('suite_name')=='Amostra '+t]);print('metr113 OK')
