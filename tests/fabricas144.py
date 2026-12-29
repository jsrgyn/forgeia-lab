"""Etapa 144 · vinte fábricas gravando ao mesmo tempo. Em instância descartável de homologação.
1) Com uma gravação aberta em uma fábrica, as outras gravam sem esperar, em cada tipo de cadastro, e o executor segue.
2) Tempo do meio de cada gravação: uma fábrica sozinha e vinte juntas, no mesmo ritmo por fábrica. O mesmo, sem pausa, sai só como número.
Uso: . ./engine.sh; python3 -B tests/fabricas144.py <instância>"""
import sys
sys.path.insert(0,'tests')
from apoio123 import Instance
INSIDE=r'''
import json,os,random,statistics,threading,time,uuid
from psycopg.types.json import Jsonb
import psycopg
import access,admin,arquivos,backlog,escopos as E,mem107,people,scheduler
from catalog import connect,dict_row
S=uuid.uuid4().hex[:5];ok=lambda t:print('·',t,flush=True);OWNER=os.environ['O'];N=20;PACE=1.0
def tx(fn,p=None,w=None,wait=None):
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        if wait:c.execute(f"SET LOCAL lock_timeout='{wait}ms'")
        if p:people.enter(c,p,w)
        return fn(c)
def run(c,F,who,o,area,**a):return admin.manage(c,F,who,admin.Operation(area=area,op=o,args=a,expected=access.version(c)))
def build(i):
    """Uma fábrica com três setores, dois orquestradores e seis agentes."""
    def crew(c):
        F=people.create_factory(c,OWNER,f'Fábrica {i:02d} {S}','Geral','Produto');R=[]
        for n,f in (('Íris','Autoria'),('Noé','Engenharia')):k=people.add_person(c,F,f'{n} {i:02d} {S}');people.link(c,F,k,f,lead=True,roles=['operador','curador']);R.append(k)
        return F,R
    F,R=tx(crew)
    def rest(c):
        unit=run(c,F,OWNER,'create','Estrutura',kind='Unidade',name='Sede',owner=OWNER)['id'];sec=[run(c,F,OWNER,'create','Estrutura',kind='Setor',name=n,parent=unit,owner=R[k%2])['id'] for k,n in enumerate(('Entrada','Produção','Saída'))]
        orq=[run(c,F,OWNER,'create','Pessoas e agentes',name=f'Orquestra {k}',function='Líder técnico',level='Orquestrador',human=R[1],node=sec[k],ativar=True)['id'] for k in range(2)];ag=[run(c,F,OWNER,'create','Pessoas e agentes',name=f'Agente {k}',function='Analista',human=R[0],superior=orq[k%2],node=sec[k%3],ativar=True)['id'] for k in range(6)]
        return dict(F=F,R=R,unit=unit,sec=sec,orq=orq,ag=ag)
    with connect() as db:
        db.execute("SET LOCAL statement_timeout='30s'");c=db.cursor(row_factory=dict_row);people.enter(c,F,OWNER);return rest(c)
t=time.time();D=[build(i) for i in range(1,N+1)];n=tx(lambda c:people.system(c) and c.execute("SELECT count(*) n FROM factories WHERE name LIKE %s",('%'+S,)).fetchone()['n']);assert n==N
ok(f'{N} fábricas, cada uma com três setores, dois orquestradores e seis agentes, em {time.time()-t:.0f} s')
uid=lambda:uuid.uuid4().hex[:6]
def cfg(c,d):v=run(c,d['F'],OWNER,'ver',E.AREA,tipo='lugar',id=d['sec'][1])['versao'];run(c,d['F'],OWNER,'definir',E.AREA,tipo='lugar',id=d['sec'][1],param='temperatura',versao=v,valor=random.randint(0,20)/10)
def doc(c,d):raw=uid().encode();org=E.org_of(c);h=arquivos.guarda(c,org,raw);arquivos.registra(c,org,nome='nota.txt',formato='TXT',tamanho=6,hash=h,origem=dict(de='envio'),chave=uid(),autor=OWNER,node=d['sec'][0])
KINDS={'lugar':lambda c,d:run(c,d['F'],OWNER,'create','Estrutura',kind='Setor',name='Setor '+uid(),parent=d['unit'],owner=OWNER),
 'agente':lambda c,d:run(c,d['F'],OWNER,'create','Pessoas e agentes',name='Novo '+''.join(random.choices('abcdefghijklmnop',k=7)),function='Analista',human=d['R'][0],superior=d['orq'][0]),
 'memória':lambda c,d:run(c,d['F'],OWNER,'propose',mem107.AREA,kind='longo prazo',scope='Projeto',subject='Assunto '+uid(),text='Texto de ensaio sobre '+uid(),origin='Ensaio',reviewer=d['R'][0],setor=d['sec'][0]),
 'configuração':cfg,'limite de custo':lambda c,d:run(c,d['F'],OWNER,'limit','Custos e orçamento',scope='Agente',key=uid(),money=10),
 'demanda':lambda c,d:backlog.execute(c,d['F'],d['R'][0],backlog.Command(action='Cadastrar',code='D'+str(random.randint(100,99999)),key=uid(),reason='Ensaio',evidence='Local',content=backlog.Ticket(problema='x',objetivo='x',perfis='x',fluxo='x',regras='x',referencias='x',prioridade='Média',responsavel='x'))),
 'arquivo':doc}

# 1 · Uma transação aberta na primeira fábrica, com uma gravação de cada tipo. As outras têm 100 ms de paciência com trava.
hold=connect();c=hold.cursor(row_factory=dict_row);c.execute("SET LOCAL statement_timeout='0'");people.enter(c,D[0]['F'],OWNER)
for k,f in KINDS.items():f(c,D[0])
try:tx(lambda c:KINDS['lugar'](c,D[0]),D[0]['F'],OWNER,100)
except (psycopg.errors.LockNotAvailable,psycopg.errors.QueryCanceled):pass
else:raise AssertionError('a trava da própria fábrica não segurou: o ensaio não prova nada')
bad=[]
for d in D[1:]:
    for k,f in KINDS.items():
        try:tx(lambda c:f(c,d),d['F'],OWNER,100)
        except psycopg.errors.LockNotAvailable:bad.append((d['F'],k))
assert not bad,bad[:5];ok(f'Com a fábrica 1 gravando, {(N-1)*len(KINDS)} gravações de {len(KINDS)} tipos nas outras {N-1} não esperaram')
# O executor: trabalho da fábrica ocupada fica para depois, e o da outra começa logo.
def queue(c,d,pri):
    code='D'+str(random.randint(100000,999999));KEY=uid();c.execute('INSERT INTO demand_events VALUES(%s,%s,1,%s,%s,%s,%s)',(d['F'],code,OWNER,KEY,'f',Jsonb(dict(code=code,version=1,state='Rascunho',role='Produto',actor=OWNER,project=d['F'],hash='h'))))
    return c.execute("INSERT INTO jobs(project,code,version,specialty,emergency,priority,requested_by,payload,audit) VALUES(%s,%s,1,'Analista',false,%s,%s,%s,'[]') RETURNING id",(d['F'],code,pri,OWNER,Jsonb(dict(setor=d['F'])))).fetchone()['id']
with connect() as db:
    c2=db.cursor(row_factory=dict_row);scheduler.scheduler(c2);c2.execute('SELECT pg_advisory_xact_lock(51005)')  # o executor de verdade espera enquanto o ensaio usa a fila
    people.enter(c2,D[1]['F'],OWNER);b=queue(c2,D[1],1)
    # O trabalho da fábrica ocupada já existia e tem prioridade maior.
    scheduler.scheduler(c2);t=time.time();people.enter(c,D[0]['F'],OWNER)
    got=scheduler.claim(c2);spent=time.time()-t;assert got and got['id']==b and spent<1,(got and got['project'],spent);db.rollback()
hold.rollback();hold.close()
a=tx(lambda c:queue(c,D[0],9),D[0]['F'],OWNER)
with connect() as h,connect() as db:
    ch=h.cursor(row_factory=dict_row);people.enter(ch,D[0]['F'],OWNER);access.lock(ch,E.org_of(ch));c2=db.cursor(row_factory=dict_row);scheduler.scheduler(c2);c2.execute('SELECT pg_advisory_xact_lock(51005)');c2.execute("UPDATE jobs SET slot=NULL,state='fila',attempts=0,available=now() WHERE id=%s",(a,))
    people.enter(c2,D[1]['F'],OWNER);b=queue(c2,D[1],1);t=time.time();got=scheduler.claim(c2);spent=time.time()-t;assert got and got['id']==b and spent<1,(got and got['project'],spent);db.rollback();h.rollback()
# Dezenove fábricas ocupadas: a volta do executor tem teto, e não perde a posse do que está em curso.
with connect() as h,connect() as db:
    ch=h.cursor(row_factory=dict_row);ch.execute("SET LOCAL statement_timeout='0'");people.system(ch)
    for r in ch.execute('SELECT org_id FROM lab_orgs WHERE project=ANY(%s) ORDER BY org_id',([d['F'] for d in D[1:]],)).fetchall():access.lock(ch,r['org_id'])
    c2=db.cursor(row_factory=dict_row);scheduler.scheduler(c2);t=time.time();free=scheduler.primeiro(c2,[d['F'] for d in D]);many=time.time()-t;assert free=={D[0]['F']} and many<1.2,(free,many);db.rollback();h.rollback()
ok(f'Executor: com 19 fábricas ocupadas, a procura termina em {many*1000:.0f} ms')
tx(lambda c:(scheduler.scheduler(c),c.execute("UPDATE jobs SET state='cancelado',slot=NULL,token=NULL,lease=NULL WHERE id=%s",(a,))));ok(f'Executor: com a fábrica 1 ocupada, o trabalho da outra começou em {spent*1000:.0f} ms')

# 2 · Tempo do meio. O ritmo é o mesmo por fábrica: uma gravação por segundo, em instantes sorteados.
def load(group,each,pace):
    T=[];errors=[];lock=threading.Lock();go=threading.Event()
    def worker(d,seed):
        rnd=random.Random(seed);go.wait();time.sleep(rnd.random()*pace);names=list(KINDS)
        for i in range(each):
            t=time.perf_counter()
            try:tx(lambda c:KINDS[names[i%len(names)]](c,d),d['F'],OWNER)
            except Exception as e:errors.append(repr(e)[:200])
            t=time.perf_counter()-t
            with lock:T.append(t)
            if pace:time.sleep(max(0,pace-t+rnd.uniform(-.2,.2)*pace))
    th=[threading.Thread(target=worker,args=(d,k)) for k,d in enumerate(group)];[x.start() for x in th];s=time.time();go.set();[x.join() for x in th];assert not errors,(len(errors),errors[:3]);T.sort();return dict(gravacoes=len(T),meio=round(statistics.median(T)*1000,1),p95=round(T[int(len(T)*.95)]*1000,1),por_segundo=round(len(T)/(time.time()-s),1))
load(D[:3],7,0)  # aquece
one=load(D[:1],14,PACE);all_=load(D,14,PACE);one2=load(D[:1],14,PACE);base=statistics.mean((one['meio'],one2['meio']));print('NUMEROS',json.dumps(dict(uma=one,uma_depois=one2,vinte=all_)))
s1,s20=load(D[:1],35,0),load(D,7,0);print('SEM PAUSA',json.dumps(dict(uma=s1,vinte=s20)))
assert all_['meio']<=2*base,(base,all_);ok(f"Tempo do meio: {base:.1f} ms com uma fábrica, {all_['meio']} ms com {N} no mesmo ritmo ({all_['meio']/base:.2f} vezes)")
# 3 · Cada fábrica só vê o que é dela.
def own(c):return c.execute('SELECT count(*) n FROM lab_orgs').fetchone()['n'],{str(r['org']) for r in c.execute('SELECT DISTINCT org FROM scope_settings UNION SELECT DISTINCT org FROM item_homes UNION SELECT DISTINCT org FROM files UNION SELECT DISTINCT org FROM nodes')}
seen=[tx(own,d['F'],OWNER) for d in D];assert all(a==1 and len(b)==1 for a,b in seen) and len({next(iter(b)) for _,b in seen})==N;print('fabricas144 OK')
'''
t=Instance(sys.argv[1])
if t.sql('select count(*) from people where owner')=='0':t.sql("insert into people(person,name,login,owner) values('Pdonoinstancia','Marta Reis','marta',true)")
r=t.python(INSIDE,prazo=300,O=t.sql('select person from people where owner'));print(r);assert 'fabricas144 OK' in r
