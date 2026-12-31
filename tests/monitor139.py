"""Etapa 139 · monitor de agentes. Em instância descartável de homologação, sem dado de verdade.
Execuções preparadas com sucesso, devolução, erro, laço e dúvida; números contra contagem direta na origem; reinício do executor; nomes iguais; segredo plantado; alcance; alertas; 10.000 execuções.
Uso: . ./engine.sh; python3 -B tests/monitor139.py <instância>"""
import sys
from pathlib import Path
from apoio123 import *
from ensaio139 import ENSAIO
PREPARO=(Path(__file__).parent/'atividades137.py').read_text().split("INSIDE=r'''")[1].split('# 1 ·')[0]
COMUM=r'''
import fatos,monitor,scheduler,re
from collections import Counter
def mon(who,o='lista',**k):return http(who,dict(op=o,**k),None,'monitor')
def ve(who,o='lista',**k):
    s,b=mon(who,o,**k);assert s==200,(who,o,k,s,b);return b
num=lambda who,a,**k:{x['chave']:x for x in ve(who,'ver',id=a,**k)['numeros']}
F_=lambda a=None:tx(lambda c:c.execute('SELECT * FROM agent_facts WHERE %s::text IS NULL OR agente=%s ORDER BY n',(a,a)).fetchall(),A,OWNER)
def last(code):return tx(lambda c:c.execute('SELECT version v,event FROM demand_events WHERE code=%s ORDER BY version DESC LIMIT 1',(code,)).fetchone(),A,OWNER)
def move(code,action,who,**k):
    e=last(code);tx(lambda c:backlog.execute(c,A,P[who],backlog.Command(action=action,code=code,key=uuid.uuid4().hex,expected=e['v'],reason='Motivo da mudança',evidence='Evidência',**k)),A,P[who]);return last(code)['v']
def works(code):run(code,'Analista',last(code)['v']);return until(code,'concluído','aguardando')
'''
INSIDE=r'''
# 1 · Sucesso, devolução com correção, dúvida e trabalho normal parecido.
for k in ('D01','D02','D04','D05','D06','D07'):demand(k)
demand('D03',regras='')
works('D01');move('D01','Especificar','Íris');move('D01','Aprovar','Ada')
works('D02');move('D02','Especificar','Íris');move('D02','Devolver','Ada');works('D02');assert works('D03')['state']=='aguardando'
for k in ('D05','D06','D07'):works(k)
def of(code):return [f for f in F_() if f['demanda']==code]
seq=[f['fato'] for f in of('D01') if f['marca']!='fim'];assert seq==['atribuída','iniciada','motor','produção','entregue','aguarda decisão','aceita'],seq
seq=[(f['fato'],f['fase']) for f in of('D02') if f['marca']!='fim'];assert seq==[('atribuída','Recebendo'),('iniciada','Lendo'),('motor','Pensando'),('produção','Trabalhando'),('entregue','Passando'),('aguarda decisão','Aguardando aprovação'),('aceita','Concluindo'),('devolvida','Ocioso'),('atribuída','Recebendo'),('iniciada','Lendo'),('motor','Pensando'),('produção','Revisando'),('entregue','Passando'),('aguarda decisão','Aguardando aprovação')],seq
seq=[f['fato'] for f in of('D03')];assert seq[-1]=='pergunta' and of('D03')[-1]['fase']=='Com dúvida',seq
who=[G['Mudas'],G['Compras']];rep=lambda:[a for k in who for a in ve('dono','ver',id=k)['alertas'] if a['tipo']=='Repetição'];assert not rep(),rep()
ns=[f['n'] for f in F_()];assert ns==list(range(1,len(ns)+1));ok('Cada passo vira um fato, em ordem e sem buraco; três demandas iguais não disparam o alerta')

# 2 · Laço plantado: a mesma demanda volta três vezes com a mesma entrada e o mesmo resultado.
works('D04')
for _ in range(2):move('D04','Especificar','Íris') if last('D04')['event']['state']==backlog.A else None;move('D04','Devolver','Ada');works('D04');move('D04','Retomar','Íris')
R=[f for f in of('D04') if f['fato']=='entregue'];per=Counter(f['agente'] for f in R);top=per.most_common(1)[0]
if top[1]<3:
    # O trabalho foi dividido entre os dois agentes: mais voltas até um deles repetir três vezes.
    while Counter(f['agente'] for f in of('D04') if f['fato']=='entregue').most_common(1)[0][1]<3:works('D04');move('D04','Especificar','Íris');move('D04','Devolver','Ada');works('D04');move('D04','Retomar','Íris')
got=rep();assert got and got[0]['regra']=='Mesma entrada, mesmo resultado' and 'D04' in got[0]['fatos'][0] and got[0]['limite']=='3 vezes em 24 hora(s)' and all('D05' not in json.dumps(a,default=str) for a in got),got
assert len({(f['info']['entrada'],f['info']['resultado']) for f in of('D04') if f['fato']=='entregue'})==1;ok('Laço plantado dispara com os fatos e o limite')

# 3 · Erro, segredo no texto, tentativas esgotadas e posse perdida.
SEGREDO='Girassol-9921';BAD=f'ValueError: conexão recusada senha={SEGREDO} token: ghp_abcdefghij0123456789 fulana@example.invalid'
def aside(code):
    def fn(c):
        c.execute("SELECT pg_advisory_xact_lock(51005)");jobs.manage(c,A,P['Íris'],jobs.Order(code=code,version=last(code)['v'],action='solicitar',specialty='Analista'));c.execute("UPDATE jobs SET available=now()+interval '1 day' WHERE code=%s AND state='fila'",(code,));return c.execute("SELECT id FROM jobs WHERE code=%s ORDER BY id DESC LIMIT 1",(code,)).fetchone()['id']
    return tx(fn,A,P['Íris'])
def take(id):
    def fn(c):
        scheduler.scheduler(c);c.execute("SELECT pg_advisory_xact_lock(51005)")
        return c.execute("UPDATE jobs SET state='executando',attempts=attempts+1,slot=(SELECT min(s) FROM generate_series(1,2) s WHERE NOT EXISTS(SELECT 1 FROM jobs b WHERE b.slot=s)),token=gen_random_uuid(),beat=now(),lease=now()+interval '8 seconds' WHERE id=%s RETURNING *",(id,)).fetchone()
    return tx(fn)
def fail(j,text):
    def fn(c):scheduler.scheduler(c);scheduler.release_error(c,j,text);c.execute("UPDATE jobs SET available=now()+interval '1 day' WHERE id=%s AND state='fila'",(j['id'],))
    tx(fn)
demand('D08');i8=aside('D08')
for _ in range(3):fail(take(i8),BAD)
a8=next(f['agente'] for f in of('D08'));seq=[f['fato'] for f in of('D08')];assert seq==['atribuída','iniciada','falhou','iniciada','falhou','iniciada','esgotada'],seq
e=ve('dono','erros',id=a8);assert e['total']==3 and e['itens'][0]['depois']=='Nada foi feito ainda' and e['itens'][1]['depois']=='Nova tentativa 3' and any(x['regra']=='Tentativas esgotadas' for x in e['lacos']),e
# Reinício do executor: quem tinha a posse some no meio; outro pega de novo.
demand('D09');i9=aside('D09');take(i9);time.sleep(9);n0=num('dono',next(f['agente'] for f in of('D09')))
for _ in range(60):
    j=job('D09')
    if j['state']=='fila':break
    time.sleep(.5)
tx(lambda c:(scheduler.scheduler(c),c.execute("UPDATE jobs SET available=now() WHERE id=%s",(i9,))));until('D09','concluído');seq=[f['fato'] for f in of('D09') if f['marca']!='fim'];assert seq==['atribuída','iniciada','falhou','iniciada','motor','produção','entregue','aguarda decisão'],seq
a9=of('D09')[0]['agente'];n1=num('dono',a9);assert n1['recebidas']['valor']==n0['recebidas']['valor'] and n1['falhas']['valor']==n0['falhas']['valor'],'volume duplicado';e=ve('dono','erros',id=a9);x=next(x for x in e['itens'] if x['demanda']=='D09');assert 'parou ou reiniciou' in x['causa'] and x['depois']=='Nova tentativa 2',x;ok('Falha com causa e o que foi feito; reinício vira nova tentativa sem duplicar o volume')

# 4 · Segredo plantado: nem no banco, nem na tela, nem na busca, nem na exportação.
def nowhere(v,w):t=json.dumps(v,ensure_ascii=False,default=str);assert SEGREDO not in t and 'ghp_abc' not in t and 'fulana@' not in t,(w,t[:300])
nowhere(F_(),'banco');L=ve('dono','registros',id=a8,nivel='Erro');nowhere(L,'tela');assert 'senha=[oculto]' in json.dumps(L,ensure_ascii=False)
for q in (SEGREDO,'girassol','ghp_abcdefghij','fulana'):assert not ve('dono','registros',id=a8,texto=q)['itens'],q
s,x=mon('dono','exportar',id=a8);assert s==200 and x['linhas']>=7,x;nowhere(x,'exportação');nowhere([ve('dono',o,id=a8) for o in ('ver','erros','atividades','qualidade')]+[ve('dono','passos',id=a8,atividade=f'execucao-{i8}')],'abas');assert tx(lambda c:c.execute("SELECT 1 FROM admin_log WHERE area='Monitor de agentes' AND action='exportar registros'").fetchone(),A,OWNER)
r=ve('dono','registros',id=a8,execucao='D08');assert {x['demanda'] for x in r['itens']}=={'D08'} and len(r['itens'])==7 and ve('dono','registros',id=a8,execucao=str(i8),nivel='Erro')['itens'][0]['fato']=='esgotada';ok('Segredo plantado não aparece em lugar nenhum; registros filtram por nível, execução e texto')

# 5 · Os números batem com uma contagem direta na origem, escrita à parte.
def origin(c):
    out={k:Counter() for k in who}
    for j in c.execute('SELECT * FROM jobs').fetchall():
        a=next(x['agent'] for x in j['audit'] if 'agent' in x);o=out[a];o['recebidas']+=1;o['concluidas']+=j['state']=='concluído';o['falhas']+=sum(1 for x in j['audit'] if x.get('erro'))
        ev=c.execute("SELECT version,event->>'action' k FROM demand_events WHERE code=%s AND version>%s ORDER BY version",(j['code'],j['version'])).fetchall();later=c.execute("SELECT min(version) v FROM jobs WHERE code=%s AND version>%s AND state='concluído'",(j['code'],j['version'])).fetchone()['v'] or 10**6
        if j['state']=='concluído':
            mine=[e['k'] for e in ev if e['version']<=later];back=mine.count('Devolver');o['devolucoes']+=back;good=bool(mine) and mine[0] in ('Especificar','Aprovar');o['decididas']+=bool(back or good);o['voltou']+=bool(back)
    return out
W=tx(origin,A,OWNER)
for a in who:
    n=num('dono',a);w=W[a]
    for k in ('recebidas','concluidas','falhas','devolucoes'):
        if n[k]['amostra']:assert n[k]['valor']==w[k],(a,k,n[k],w)
        else:assert n[k]['valor'] is None and not w[k],(k,n[k],w)
    assert n['primeira']['amostra']==w['decididas'] and (not w['decididas'] or abs(n['primeira']['valor']-(w['decididas']-w['voltou'])/w['decididas'])<1e-9),(n['primeira'],w)
# "Passando" é um sinal breve, de 10 s: a situação que fica só aparece depois dele.
time.sleep(10.5)
assert all(x['formula'] for x in n.values()) and n['custo']['valor'] is None;row={x['id']:x for x in ve('dono',tamanho=100)['itens']};assert row[a8]['situacao']==('Com dúvida' if of('D03')[0]['agente']==a8 else 'Falha') and row[a8]['alertas']>=1 and row[G['Mudas0']]['concluidas'] is None and row[G['Mudas0']]['situacao']=='Ocioso',row
idle=ve('dono','ver',id=G['Mudas0']);assert all(x['valor'] is None for x in idle['numeros']),idle['numeros'];ok('Números iguais à contagem direta; sem caso não há zero')

# 6 · Passos, atividades, qualidade por versão e comparação.
i2=next(f['atividade'] for f in of('D02') if f['fato']=='devolvida');a2=next(f['agente'] for f in of('D02') if f['fato']=='devolvida');p=ve('dono','passos',id=a2,atividade=i2);assert [x['fato'] for x in p['passos']][-1]=='devolvida' and p['passos'][-1]['de'].startswith('Ada') and p['demanda']=='D02' and p['titulo']==T0['problema'],p['passos'][-1]
l=ve('dono','atividades',id=a2,filtros=dict(resultado='devolvida'));assert any(x['id']==i2 and x['decisao']=='Devolvida' and x['quem'].startswith('Ada') for x in l['itens']),l;q=ve('dono','qualidade',id=a2);assert q['devolucoes'] and q['devolucoes'][0]['motivo']=='Motivo da mudança' and q['versoes'][0]['versao']==1,q
c2=ve('dono','comparar',id=who[0],com=who[1]);assert [x['chave'] for x in c2['lados'][0]['numeros']]==[x['chave'] for x in c2['lados'][1]['numeros']];no(409,'mesma função',mon('dono','comparar',id=who[0],com=G['Mudas0']));no(422,'diferentes',mon('dono','comparar',id=who[0],com='versao:1:1'));no(404,'',mon('dono','passos',id=G['Mudas0'],atividade=i2));ok('Passo a passo, filtro, motivo da devolução e comparação')

# 7 · Mesmo nome, históricos separados.
g=op('create',AG,name='Analista Mudas',profession='analista-requisitos',human=P['Íris'],superior=G['Mudas0'],node=N['Mudas'],ativar=True)['id'];who.append(g);assert not ve('dono','registros',id=g)['itens'] and ve('dono','registros',id=G['Mudas'])['itens'];labels=[x['nome'] for x in ve('dono',busca='Analista Mudas')['itens']];assert len(labels)==2 and len(set(labels))==2,labels
for k in ('D20','D21','D22'):demand(k);aside(k)
tx(lambda c:(scheduler.scheduler(c),c.execute("UPDATE jobs SET available=now() WHERE state='fila'")))
for k in ('D20','D21','D22'):until(k,'concluído')
A3={f['agente'] for k in ('D20','D21','D22') for f in of(k)};assert g in A3,A3
for a in (g,G['Mudas']):assert {x['atividade'] for x in ve('dono','registros',id=a,execucao='')['itens']}<={f['atividade'] for f in F_(a)}
ok('Dois agentes de mesmo nome têm históricos separados')

# 8 · Alcance: cada responsável vê os seus; outra fábrica e quem só consulta.
def see_(w):return {x['id'] for x in ve(w,tamanho=100)['itens']}
assert see_('Ada')=={G['Mudas'],G['Mudas0'],g} and see_('Beto')=={G['Compras'],G['Compras0']},(see_('Ada'),see_('Beto'));no(404,'não encontrado',mon('Beto','ver',id=G['Mudas']))
for o in ('atividades','erros','qualidade','registros'):no(404,'não encontrado',mon('Beto',o,id=G['Mudas']))
no(404,'',mon('Beto','passos',id=G['Mudas'],atividade=i2));s,b=http('dono',dict(op='lista'),B,'monitor');assert s in (403,404) or not b.get('itens'),b
no(403,'Exportar',mon('Mila','exportar',id=G['Mudas']));v=ve('Mila','ver',id=G['Mudas']);assert not any(x['pode'] for x in v['acoes']) and v['acoes'][0]['motivo'];no(403,'',mon('Mila','definir',**{k:v[2] for k,v in monitor.LIMITES.items()}));ok('Cada pessoa vê só os agentes do seu alcance')

# 9 · Limite que se muda, aviso ao responsável com intervalo, falhas seguidas, fila parada, queda e tempo.
tell=lambda:tx(lambda c:monitor.avisa(c,A),A,OWNER);notes=lambda p:tx(lambda c:c.execute("SELECT person,ref,note FROM activity_notices WHERE kind='Alerta de agente' AND person=%s",(p,)).fetchall(),A,OWNER)
tell();n=notes(P['Íris']);assert n and not notes(P['Ada']) and SEGREDO not in json.dumps(n,default=str) and len({x['ref'] for x in n})==len(n),n;assert tell()==0 and len(notes(P['Íris']))==len(n);s,b=http('Íris',dict(op='avisos'));assert any(x['tipo']=='Alerta de agente' for x in b['itens']),b
lim={k:v[2] for k,v in monitor.LIMITES.items()};s,b=mon('Gil','definir',**dict(lim,falhas=99));assert s==422 and 'falhas' in json.dumps(b),b;assert mon('Gil','definir',**dict(lim,falhas=2,fila=1,minutos=1,amostra=3))[0]==200 and next(x for x in ve('Mila','limites')['itens'] if x['chave']=='falhas')['valor']==2
def plant(rows):
    def fn(c):
        org=D.org_of(c)
        for a,ativ,fato,fase,ago,info in rows:c.execute("WITH k AS (UPDATE live_clock SET f=f+1 RETURNING f) INSERT INTO agent_facts(org,n,utc,agente,tipo,atividade,fato,fase,info,tentativa) SELECT %s,f,now()-make_interval(mins=>%s),%s,'Execução',%s,%s,%s,%s,1 FROM k",(org,ago,a,ativ,fato,fase,Jsonb(info)))
    tx(fn,A,OWNER)
plant([(g,'execucao-x1','iniciada','Lendo',9,{}),(g,'execucao-x1','falhou','Falha',8,{}),(g,'execucao-x2','iniciada','Lendo',7,{}),(g,'execucao-x2','falhou','Falha',6,{}),(g,'execucao-x3','atribuída','Recebendo',5,{}),(g,'execucao-x4','iniciada','Lendo',4,{})]);kinds={a['tipo']+'|'+a['regra'] for a in ve('dono','ver',id=g)['alertas']}
assert {'Falhas seguidas|Falhas sem nenhuma entrega no meio','Fila parada|Espera para começar','Repetição|Tempo além do limite'}<=kinds,kinds
o0=G['Compras0'];plant([(o0,f'execucao-q{n}','aceita' if n<4 else 'devolvida','Concluindo' if n<4 else 'Ocioso',60-n,{}) for n in range(1,7)]);al=ve('dono','ver',id=o0)['alertas'];assert al[0]['tipo']=='Queda de qualidade' and '0%' in al[0]['fatos'][0] and '100%' in al[0]['fatos'][1],al;ok('Avisos internos sem repetir; falhas, fila, tempo e queda com fatos e limite')

# 10 · Plano: orquestrador, tarefa, revisão, laço e interrupção contam os mesmos fatos.
import providers,ambiente
providers.engine=lambda *a:dict(name='Ensaio',kind='simulado',model='',apt=True,reason='');ambiente.trial=lambda *a:True;ambiente.only_trial=lambda *a:None
elenco({'Marketing':G['Mudas'],'Design':G['Compras']})
p=orq('Íris','request',title='Lançamento de ensaio',request='Escrever a proposta e o anúncio do pomar',areas=['Marketing','Design'],simulate=dict(fail={'Design':1}));orq('Noé','approve_plan',plan=p['id'])
tf=lambda area:[(f['fato'],f['fase']) for f in F_() if f['atividade']==f"tarefa-{p['id']}.{tarefa(p,area)['id']}"];rev=lambda area,d,**k:orq('Nair','review',plan=p['id'],task=tarefa(p,area)['id'],reviewer=tarefa(p,area)['reviewer'],decision=d,**k)
orq('Gil','tick',plan=p['id']);assert tf('Marketing')==[('atribuída','Recebendo'),('iniciada','Lendo'),('ferramenta','Trabalhando'),('entregue','Passando'),('aguarda decisão','Aguardando aprovação')],tf('Marketing');rev('Marketing','devolver',reason='Tom mais formal');orq('Gil','tick',plan=p['id']);assert tf('Marketing')[5:]==[('devolvida','Revisando'),('iniciada','Lendo'),('ferramenta','Revisando'),('entregue','Passando'),('aguarda decisão','Aguardando aprovação')],tf('Marketing');rev('Marketing','aprovar')
orq('Gil','tick',plan=p['id']);assert tf('Design')[-1]==('falhou','Falha');time.sleep(2.3);orq('Gil','tick',plan=p['id'],interrupt=True);assert tf('Design')[-1]==('falhou','Falha') and len(tf('Design'))==7,tf('Design');orq('Gil','tick',plan=p['id']);assert tf('Design')[-3:]==[('iniciada','Lendo'),('entregue','Passando'),('aguarda decisão','Aguardando aprovação')],tf('Design')
k=0
while plano(p['id'])['status']=='Executando' and k<9:rev('Design','devolver',reason='De novo');k+=1;plano(p['id'])['status']=='Executando' and orq('Gil','tick',plan=p['id'])
assert tf('Design')[-2:]==[('devolvida','Revisando'),('laço','Bloqueado')],tf('Design');al=[a for a in ve('dono','ver',id=G['Compras'])['alertas'] if a['regra']=='Devoluções seguidas'];assert al and str(orch58.MAX_REWORK) in al[0]['limite'],al
s1=ve('dono','passos',id=G['Compras'],atividade=f"tarefa-{p['id']}.{tarefa(p,'Design')['id']}");assert s1['passos'][0]['de']=='Orquestrador' and s1['tipo']=='Tarefa de plano',s1['passos'][0];orq('Gil','cancel',plan=p['id'],reason='Fim do ensaio');assert tf('Design')[-1]==('cancelada','Ocioso');ok('Plano: entrega, devolução, correção, falha, interrupção, laço e cancelamento viram fatos')
# Delegação que volta para quem já passou por ela, e ajuste de arquivo.
def deleg(status,asked,owner,before,id_=[]):
    r=dict(id=id_[0] if id_ else uuid.uuid4().hex,owner=owner,code='D05',function='Analista',status=status)
    if not id_:id_.append(r['id'])
    tx(lambda c:fatos.de_delegacao(c,D.org_of(c),r,asked,before,P['Íris']),A,OWNER)
deleg('Executando','claim',G['Mudas'],None);deleg('Executando','delegate',G['Compras'],G['Mudas']);deleg('Ciclo interrompido','delegate',G['Compras'],G['Compras']);d=[f for f in F_() if f['tipo']=='Delegação'];assert [f['fato'] for f in d]==['atribuída','iniciada','transferida','atribuída','iniciada','laço'],[f['fato'] for f in d]
al=[a for a in ve('dono','ver',id=G['Compras'])['alertas'] if a['regra']=='Delegação circular'];assert al and al[0]['limite']=='Nenhuma volta permitida',al
demand('D30');works('D30');import base64;s,r=http('Íris',dict(op='guardar',execucao=str(job('D30')['id'])),None,'arquivos');assert s==200,r;fid=r['id'];h=http('Noé',dict(op='ver',id=fid),None,'arquivos')[1]['hash'];s,r=http('Gil',dict(op='decidir',id=fid,decisao='ajustes',hash=h,texto='Deixe mais claro no formato lista',chave=uuid.uuid4().hex),None,'arquivos');assert s==200,r
for _ in range(60):
    aj=[f for f in F_() if f['tipo']=='Ajuste de arquivo']
    if aj and aj[-1]['fato'] in ('aguarda decisão','pergunta'):break
    time.sleep(.5)
assert [f['fato'] for f in aj][:3]==['atribuída','iniciada','produção'] and aj[2]['fase']=='Revisando',[f['fato'] for f in aj];ok('Delegação circular e ajuste de arquivo aparecem como fatos')
# 11 · 10.000 execuções.
def many(c):
    c.execute("SET LOCAL statement_timeout='60s'");org=D.org_of(c);k=c.execute('SELECT f FROM live_clock').fetchone()['f']
    c.execute("""INSERT INTO agent_facts(org,n,utc,agente,node,versao,tipo,atividade,demanda,execucao,tentativa,fato,fase,marca,texto,info) SELECT %s,%s+row_number() OVER(ORDER BY i,x.p),now()-make_interval(secs=>(10000-i)*50-x.p*4),%s,%s,1+i%%3,'Execução','execucao-9'||i,'D'||(100+i%%5000),900000+i,1,x.f,x.s,'fato','Ensaio',CASE WHEN x.f='entregue' THEN jsonb_build_object('entrada',md5(i::text),'resultado',md5(i::text)) ELSE '{}' END
        FROM generate_series(1,10000) i CROSS JOIN (VALUES (1,'atribuída','Recebendo'),(2,'iniciada','Lendo'),(3,'motor','Pensando'),(4,'produção','Trabalhando'),(5,'entregue','Passando'),(6,'aguarda decisão','Aguardando aprovação'),(7,'aceita','Concluindo')) x(p,f,s)""",(org,k,G['Compras'],N['Compras']));c.execute('UPDATE live_clock SET f=%s',(k+70000,))
t=time.time();tx(many,A,OWNER);print('gravar',round(time.time()-t,1));T=[]
for w,o,k in (('dono','lista',{}),('dono','ver',dict(id=G['Compras'],periodo='7')),('dono','ver',dict(id=G['Compras'],periodo='90')),('Beto','lista',{}),('Beto','ver',dict(id=G['Compras'])),('dono','atividades',dict(id=G['Compras'])),('dono','erros',dict(id=G['Compras'])),('dono','qualidade',dict(id=G['Compras'])),('dono','registros',dict(id=G['Compras'],texto='ensaio')),('dono','comparar',dict(id=G['Compras'],com=G['Mudas'])),('dono','exportar',dict(id=G['Compras']))):
    best=[]
    for _ in range(3):s=time.time();ve(w,o,**k);best.append(time.time()-s)
    T.append((w,o,round(sorted(best)[1],2),round(max(best),2)))
print(T);assert num('dono',G['Compras'])['concluidas']['valor']>=9900;assert max(x[2] for x in T)<=2,T;t=time.time();tell();print('alertas',round(time.time()-t,2));ok('10.000 execuções: resumo em até dois segundos')
print('monitor139 OK')
'''
i=Instance(sys.argv[1])
if i.sql('select count(*) from people where owner')=='0':i.sql("insert into people(person,name,login,owner) values('Pdonoinstancia','Marta Reis','marta',true)")
r=i.python(PREPARO+COMUM+ENSAIO+INSIDE,O=i.sql('select person from people where owner'),prazo=400);print(r);assert 'monitor139 OK' in r
