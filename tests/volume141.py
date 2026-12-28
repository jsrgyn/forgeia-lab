"""Volume em instância descartável já ensaiada por tela141.mjs: 500 usuários, 200 agentes, 5.000 atividades e 10.000 execuções copiados dos registros reais do ensaio.
Mede cada tela principal pela API, com uma e com dez pessoas ao mesmo tempo, e o consumo. Uso: . ./engine.sh; python3 -B tests/volume141.py <instância>"""
import hashlib,json,re,sys,time
from datetime import datetime,timedelta,timezone
from apoio123 import *
t=Instance(sys.argv[1]);ok=lambda x:print('·',x,flush=True);A=t.sql("select project from demand_events where code='D01' limit 1");org=t.sql("select org from nodes where name='Mudas'")
def eventos():
    """Demandas com a cadeia de impressões certa, como a aplicação grava: a subida seguinte confere uma a uma."""
    base=[json.loads(x) for x in t.sql(f"select event from demand_events where code='D01' and project='{A}' order by version").splitlines()];marca=lambda e:hashlib.sha256(json.dumps(e,sort_keys=True,separators=(',',':')).encode()).hexdigest();now=datetime.now(timezone.utc);out=[]
    for i in range(1,5001):
        last=None;code=f'D9{i:05d}'
        for e in base[:18 if i%20==0 else 1+i%6]:
            e=dict(e,code=code,reviewedHash=last,utc=(now-timedelta(minutes=i*7)).isoformat());e.pop('hash');last=e['hash']=marca(e)
            out.append('\t'.join([A,code,str(e['version']),e['actor'],f"c{i}-{e['version']}",last,json.dumps(e,ensure_ascii=False).replace('\\','\\\\')]))
    t.docker('exec','-i',t.project+'-db-1','psql','-Xq','-v','ON_ERROR_STOP=1','-U','postgres','-d','lab','-c','set session_replication_role=replica','-c','copy demand_events(project,code,version,actor,request_id,fingerprint,event) from stdin',data='\n'.join(out)+'\n')
    t.sql(f"set session_replication_role=replica;insert into org_events(project,org_id,code,version,event_hash) select project,'{org}',code,version,event->>'hash' from demand_events where code like 'D9_____'")
if t.sql("select count(*) from people where person like 'Pmassa%'")=='0':
    s=time.time();eventos();t.sql(f"""begin;set local session_replication_role=replica;set local statement_timeout=0;
create temp table num on commit drop as select i,translate(to_char(i,'FM00000'),'0123456789','abcdefghij') l from generate_series(1,10000) i;
insert into people(person,name,login,email) select 'Pmassa'||l,'Pessoa Teste '||i,'massa'||i,'massa'||i||'@example.invalid' from num where i<=500;
insert into queue_members(project,person) select '{A}','Pmassa'||l from num where i<=500;
insert into principals(org,person,roles) select '{org}','Pmassa'||l,'{{operador}}' from num where i<=500;
with b as (select info from admin_log where org='{org}' and area='Pessoas e agentes' and info->'item'->>'name'='Redatora da horta' order by seq desc limit 1)
insert into admin_log(org,actor,area,action,info) select '{org}','Pmassaaaaab','Pessoas e agentes','activate',jsonb_set(jsonb_set(jsonb_set(info,'{{item,id}}',to_jsonb(md5('ag'||i)::uuid::text)),'{{item,name}}',to_jsonb('Agente de carga '||i)),'{{item,code}}',to_jsonb('AG-X'||upper(l))) from b,num where i<=200;
insert into agent_nodes(org,agent,node) select '{org}',md5('ag'||i)::uuid::text,(select id from nodes where name=(array['Mudas','Compras','Entregas'])[1+i%3]) from num where i<=200;
insert into assignments(org,code,node) select '{org}','D9'||to_char(i,'FM00000'),(select id from nodes where name=(array['Mudas','Compras','Entregas'])[1+i%3]) from num where i<=5000;
create temp table j on commit drop as select * from jobs where code='D01' and result is not null limit 1;
insert into jobs(project,code,version,specialty,emergency,priority,requested_by,payload,state,attempts,available,result,audit) select project,'D9'||to_char(1+(n.i-1)%5000,'FM00000'),1,case when n.i<=5000 then 'Analista' else 'Documentador' end,false,1,requested_by,payload,'concluído',1,now()-make_interval(mins=>n.i),jsonb_set(result,'{{saida,agente,id}}',to_jsonb(md5('ag'||(1+n.i%200))::uuid::text)),audit from j,num n;
insert into agent_facts select f.org,(select max(n) from agent_facts)+n.i*20+f.r,now()-make_interval(mins=>n.i)+make_interval(secs=>f.r),md5('ag'||(1+n.i%200))::uuid::text,(select node from agent_nodes a where a.agent=md5('ag'||(1+n.i%200))::uuid::text),f.versao,f.tipo,'carga-'||n.i,'D9'||to_char(1+(n.i-1)%5000,'FM00000'),n.i+1000000,f.tentativa,f.fato,f.fase,f.marca,f.nivel,f.de,f.para,f.texto,f.info from (select *,row_number() over(order by n) r from agent_facts where execucao=(select id from j)) f,num n where f.r<=case when n.i%20=0 then 10 else 12 end;
update live_clock set f=(select max(n) from agent_facts) where project='{A}';commit;analyze""");print('carga',round(time.time()-s,1),'s')
n=[int(x) for x in t.sql(f"select (select count(*) from people)||' '||(select count(*) from agent_nodes where org='{org}')||' '||(select count(distinct code) from demand_events)||' '||(select count(*) from jobs)||' '||(select count(*) from agent_facts)").split()];assert n[0]>=500 and n[1]>=200 and n[2]>=5000 and n[3]>=10000 and n[4]>=100000,n;ok(f'{n[0]} usuários, {n[1]} agentes, {n[2]} demandas, {n[3]} execuções e {n[4]} fatos, com 500 entregas à espera de decisão')
def entra(quem,*senhas):
    for s in senhas:
        g=t.post('account/entrar',dict(quem=quem,senha=s))
        if g[0]==200:
            jar,csrf=cookie(g),g[1]['csrf']
            if g[1]['project']!=A:g=t.post('account/trocar',dict(fabrica=A),jar,csrf);jar=cookie(g) or jar;csrf=g[1]['csrf']
            return jar,csrf
    raise AssertionError(g)
P=[entra('marta','Farol aceso na ilha'),entra('iris','Vento leve na varanda'),entra('ada','Barco azul no cais ada')]
E=lambda area,**k:('admin/'+A,dict(area=area,op='lista',args=dict(k)))
TELAS={'Atividades':('atividades/'+A,{}),'Atividades, busca':('atividades/'+A,dict(busca='mudas')),'Atividade aberta':('atividades/'+A,dict(op='ver',id='demanda-D900017')),'Contagem de decisões':('atividades/'+A,dict(op='contagem')),'Demandas':('filas/'+A,{}),
 'Agentes':E('Pessoas e agentes'),'Estrutura':E('Estrutura'),'Bases':E('Conhecimento e RAG'),'Arquivos':('arquivos/'+A,{}),'Monitor':('monitor/'+A,{}),'Fábrica ao vivo':('cena/'+A,{}),'Roteiro':('roteiro/'+A,dict(op='ver')),'Usuários':('users/lista',{})}
RUN=r'''
import json,sys,os,time,urllib.request,urllib.error
from concurrent.futures import ThreadPoolExecutor
origin='https://127.0.0.1:'+os.environ['FORGEIA_PORT']
def one(j):
    p,b,c,x=j;s=time.perf_counter();q=urllib.request.Request('http://127.0.0.1:8000/api/'+p,json.dumps(b).encode(),{'Content-Type':'application/json','Origin':origin,'X-Lab':'1','X-CSRF':x,'Cookie':c})
    try:
        with urllib.request.urlopen(q,timeout=60) as r:st,t=r.status,r.read()
    except urllib.error.HTTPError as e:st,t=e.code,e.read()
    return st,round((time.perf_counter()-s)*1000),len(t),t[:200].decode(errors='replace') if st!=200 else ''
jobs,w=json.loads(sys.stdin.readline())
with ThreadPoolExecutor(w) as p:print(json.dumps(list(p.map(one,jobs))))
'''
roda=lambda jobs,w:json.loads(t.docker('exec','-i',t.project+'-api-1','python','-B','-c',RUN,data=json.dumps([jobs,w])+'\n'))
meio=lambda v,q:sorted(v)[min(len(v)-1,int(q*len(v)))]
out,ruins={},[]
for nome,(p,b) in TELAS.items():
    r=roda([[p,b,*P[0]]]*7,1);bad=[x for x in r if x[0]!=200];assert not bad,(nome,bad[0]);ms=[x[1] for x in r];out[nome]=dict(meio=meio(ms,.5),pior=max(ms),kb=round(r[0][2]/1024));lim=2000 if nome in ('Monitor','Fábrica ao vivo') else 1000
    if out[nome]['meio']>lim:ruins.append((nome,out[nome]))
    print(f"  {nome}: {out[nome]['meio']} ms, pior {max(ms)} ms, {out[nome]['kb']} KB",flush=True)
# Gravar também: criar, especificar e pedir trabalho com a base cheia.
R=int(time.time())%90000+10000;TXT=dict(problema='Rega',objetivo='Horário',perfis='Atendimento',fluxo='Abrir',regras='Às oito horas. Exemplo de aceite: 8h.',referencias='M',prioridade='Média',responsavel='Íris Paz',dependencias=[]);K=lambda a,v,**k:['backlog/'+A,dict(action=a,code=f'D8{R}',expected=v,key=f'v{R}{v}',reason='Carga',evidence='x',**k),*P[1]]
r=roda([K('Cadastrar',0,content=TXT),['jobs/'+A,dict(action='solicitar',code=f'D8{R}',version=1,specialty='Analista'),*P[1]],K('Especificar',1)],1);assert all(x[0]==200 for x in r),r;print('  Criar, pedir trabalho e especificar:',[x[1] for x in r],'ms')
if max(x[1] for x in r)>1500:ruins.append(('gravar',r))
# Uma vez por minuto o executor confere os avisos de todas as pessoas. Quem grava nessa hora não pode esperar o passe inteiro.
TRAVA="""import json,time,threading,people,atividades,access
from catalog import connect,dict_row
with connect() as db:
    c=db.cursor(row_factory=dict_row);F=people.system(c);A=max(F,key=lambda k:len(F[k].jobs));people.enter(c,A,next(iter(F[A].jobs)));org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id']
t=threading.Thread(target=atividades.tick,args=(connect,));s=time.time();t.start();time.sleep(.05);w=[]
while t.is_alive():
    i=time.time()
    with connect() as db:access.lock(db,org)
    w.append(round((time.time()-i)*1000));time.sleep(.03)
print(json.dumps([round((time.time()-s)*1000),max(w or [0])]))"""
passe,espera=json.loads(t.docker('exec','-i',t.project+'-worker-1','python','-B','-',data=TRAVA).splitlines()[-1]);ok(f'Gravar durante o passe de avisos: passe de {passe} ms, maior espera {espera} ms');ruins+=[('passe',passe,espera)] if espera>800 else []
# Cada pessoa pede só o que o perfil dela abre.
pares=[[p,b,*q] for q in P for p,b in TELAS.values()];pares=[j for j,x in zip(pares,roda(pares,1)) if x[0]==200];assert len(pares)>25,len(pares);mix=pares*10;s=time.time();r=roda(mix,10);gasto=time.time()-s;assert all(x[0]==200 for x in r),[x for x in r if x[0]!=200][:2]
ms=[x[1] for x in r];ruins+=[('dez pessoas',meio(ms,.95))] if meio(ms,.95)>4500 else [];ok(f'Dez pessoas ao mesmo tempo: {len(r)} respostas certas em {gasto:.0f} s, metade em {meio(ms,.5)} ms e 95% em {meio(ms,.95)} ms')
# O executor precisa ter folga com a base cheia: processador usado em um minuto.
cpu=lambda:int(re.search(r'usage_usec (\d+)',t.docker('exec',t.project+'-worker-1','cat','/sys/fs/cgroup/cpu.stat'))[1])/1e6
c0=cpu();time.sleep(60);c1=cpu()-c0;ok(f'Executor em repouso: {c1:.1f} s de processador em 60 s');ruins+=[('executor',c1)] if c1>20 else []
quedas=int(t.docker('inspect',t.project+'-api-1','--format','{{.RestartCount}}'));caiu=t.docker('inspect',t.project+'-api-1','--format','{{.State.OOMKilled}}')
use=t.docker('stats','--no-stream','--format','{{.Name}} {{.MemUsage}}',*[f'{t.project}-{s}-1' for s in ('api','db','worker','web')]).splitlines();size=t.sql("select pg_size_pretty(pg_database_size('lab'))");print('consumo',[re.sub(r'^.*-(\w+)-1 ',r'\1 ',u) for u in use],'base',size)
assert caiu=='false' and not ruins,(caiu,quedas,ruins);print('volume141 OK')
