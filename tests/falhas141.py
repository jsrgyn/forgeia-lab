"""Falhas provocadas em instância descartável já ensaiada por tela141.mjs: banco parado, worker morto, API reiniciada, espaço de arquivos no limite,
conversão indisponível, conflito simultâneo e repetição de envio. Uso: . ./engine.sh; python3 -B tests/falhas141.py <instância>"""
import base64,io,json,random,sys,threading,time,zipfile
from apoio123 import *
t=Instance(sys.argv[1]);ok=lambda x:print('·',x,flush=True);A=t.sql("select project from demand_events where code='D01' limit 1");report={}
def entra(quem,*senhas):
    for s in senhas:
        g=t.post('account/entrar',dict(quem=quem,senha=s))
        if g[0]==200:
            jar,csrf=cookie(g),g[1]['csrf']
            if g[1]['project']!=A:g=t.post('account/trocar',dict(fabrica=A),jar,csrf);assert g[0]==200,g;jar=cookie(g) or jar;csrf=g[1]['csrf']
            return jar,csrf
    raise AssertionError(g)
M=entra('marta','Farol aceso na ilha');I=entra('iris','Vento leve na varanda');lugar=t.sql("select id from nodes where name='Mudas'")
def healthy(s,limit=90):
    for _ in range(limit*2):
        if t.docker('inspect',f'{t.project}-{s}-1','--format','{{.State.Health.Status}}')=='healthy':return
        time.sleep(.5)
    raise AssertionError(s+' não voltou')
def web(path,body,who=I):
    """Pelo portal, como o navegador: mostra o que a pessoa recebe quando a API ou o banco não respondem."""
    js="const [p,b,c,x,h]=JSON.parse(process.argv[1]),d=JSON.stringify(b),fim=(...a)=>{console.log(JSON.stringify(a));process.exit()};const q=require('https').request({host:'127.0.0.1',port:4173,path:'/api/'+p,method:'POST',rejectUnauthorized:false,timeout:40000,headers:{Host:h,Origin:'https://'+h,'Content-Type':'application/json','Content-Length':Buffer.byteLength(d),'X-Lab':'1','X-CSRF':x,Cookie:c}},r=>{let t='';r.on('data',v=>t+=v);r.on('end',()=>fim(r.statusCode,t));r.on('error',e=>fim(0,e.message))});q.on('error',e=>fim(0,e.message));q.end(d)"
    return json.loads(t.docker('exec',t.project+'-web-1','node','-e',js,json.dumps([path,body,*who,'127.0.0.1:'+porta])).splitlines()[-1])
porta=(ROOT/'.local/share/33/instancias'/t.name/'porta').read_text().strip()
B=random.randint(20,900)*1000 # cada rodada usa códigos próprios
TXT=dict(problema='Aviso de rega sem horário',objetivo='Mostrar o horário',perfis='Atendimento',fluxo='Abrir o aviso',referencias='M-02',prioridade='Média',responsavel='Íris Paz',dependencias=[])
nova=lambda code,key,regras='Mostrar oito horas. Exemplo de aceite: aviso às 8h.':dict(action='Cadastrar',code=code,key=key,reason='Ensaio de falha',evidence='Pedido do atendimento',content=dict(TXT,regras=regras))
estado=lambda codes:t.sql("select string_agg(state||':'||n,' ' order by state) from (select state,count(*) n from jobs where code in ("+','.join(f"'{c}'" for c in codes)+") group by 1) x")

# 1 · Repetição de envio e conflito simultâneo.
r=t.many([['backlog/'+A,nova(f'D{B}',f'k{B}'),*I,{}]]*8);assert all(x[0]==200 for x in r) and t.sql("select count(*) from demand_events where code='D%d'"%B)=='1',[x[:2] for x in r if x[0]!=200][:2]
v=t.post('admin/'+A,dict(area='Estrutura',op='ver',args=dict(id=lugar)),*M);assert v[0]==200,v;v=v[1]
edita=lambda nome:['admin/'+A,dict(area='Estrutura',op='edit',args=dict(id=lugar,versao=v['versao'],name='Mudas',about=nome,owner=v['responsavel'])),*M,{}]
r=t.many([edita(f'Finalidade {B}'),edita(f'Outra {B}')]);assert sorted(x[0] for x in r)==[200,409],[x[:2] for x in r]
code=[x for x in r if x[0]==409][0][1]['detail'];assert 'mudou' in str(code).lower() or 'alterad' in str(code).lower(),code
r=t.many([['backlog/'+A,dict(action='Especificar',code=f'D{B}',expected=1,key=f'e{B}-{i}',reason='Prazo',evidence='x'),*I,{}] for i in range(5)]);assert sorted(x[0] for x in r)==[200,409,409,409,409],[x[:2] for x in r];ok('Repetição grava uma vez; em mudanças simultâneas uma vale e as outras são avisadas')

# 2 · Worker morto com trabalho na fila: nada se perde nem se repete.
codes=[f'D{B+1+i}' for i in range(6)]
for c in codes:assert t.post('backlog/'+A,nova(c,'k'+c),*I)[0]==200
r=t.many([['jobs/'+A,dict(action='solicitar',code=c,version=1,specialty='Analista'),*I,{}] for c in codes]);assert all(x[0]==200 for x in r),r[0][:2]
t.docker('kill','-s','KILL',t.project+'-worker-1');meio=estado(codes);time.sleep(3);assert estado(codes)==meio,'andou sem worker'
if 'executando' in meio:time.sleep(6)
# O executor pede a fábrica antes de reservar. Enquanto alguém grava nela, ele espera sem segurar nada: na ordem contrária, os dois se travavam e a pessoa recebia erro.
ordem=t.python("""import threading,time
import access,scheduler
from catalog import connect,dict_row
def executor():
    with connect() as db,db.transaction(force_rollback=True):
        c=db.cursor(row_factory=dict_row);j=scheduler.claim(c);feito.append(bool(j) and scheduler.verify_package(c,j))
feito=[]
with connect() as db,db.transaction(force_rollback=True):
    c=db.cursor(row_factory=dict_row);scheduler.scheduler(c)
    for r in c.execute('SELECT org_id FROM lab_orgs').fetchall():access.lock(c,r['org_id'])
    th=threading.Thread(target=executor);th.start();time.sleep(1);assert not feito
    c.execute("SET LOCAL lock_timeout='1s'");c.execute('UPDATE live_clock SET n=n')
th.join(20);print(feito)""");assert ordem.endswith('[True]'),ordem
t.docker('start',t.project+'-worker-1');s=time.time()
while estado(codes)!='concluído:6':assert time.time()-s<120,estado(codes);time.sleep(1)
healthy('worker');assert t.sql("select count(*) from jobs where code in ("+','.join(f"'{c}'" for c in codes)+") and result is not null")=='6';report['worker_morto']=dict(na_queda=meio,terminou_s=round(time.time()-s,1));ok(f'Worker morto com a fila em "{meio}": seis entregas, uma por pedido')

# 3 · API reiniciada no meio de gravações: quem repete com a mesma chave não duplica.
codes=[f'D{B+100+i}' for i in range(40)];left=set(codes);falhas=[0]
def grava(c):
    fim=time.time()+100
    while c in left and time.time()<fim:
        s,_=web('backlog/'+A,nova(c,'k'+c))
        if s==200:left.discard(c)
        else:falhas[0]+=1;time.sleep(1)
th=[threading.Thread(target=lambda part=codes[i::4]:[grava(c) for c in part]) for i in range(4)];[x.start() for x in th];time.sleep(1);t.docker('restart','-t','1',t.project+'-api-1');[x.join(170) for x in th];healthy('api')
assert not left and t.sql("select count(*)||' '||count(distinct code) from demand_events where code between 'D%d' and 'D%d'"%(B+100,B+139))=='40 40';assert falhas[0],'o reinício não alcançou nenhuma gravação';report['api_reiniciada']=dict(recusadas=falhas[0]);ok(f'API reiniciada durante 40 gravações: {falhas[0]} recusas, nenhuma perda nem repetição')

# 4 · Banco parado: a API avisa, o portal responde com frase e tudo volta sozinho.
antes=t.sql('select count(*) from demand_events');t.docker('stop','-t','5',t.project+'-db-1');s=time.time()
try:a=web('backlog/'+A,nova(f'D{B+200}',f'k{B+200}'));viva=t.docker('exec',t.project+'-api-1','python','-c',"import urllib.request as u;print(u.urlopen('http://127.0.0.1:8000/api/liveness').status)")
finally:t.docker('start',t.project+'-db-1')
healthy('db');assert a[0] in (500,502,503) and 'Traceback' not in a[1] and 'psycopg' not in a[1] and viva=='200',(a,viva)
while True:
    a=web('backlog/'+A,nova(f'D{B+200}',f'k{B+200}'))
    if a[0]==200:break
    assert time.time()-s<90,a;time.sleep(1)
assert int(t.sql('select count(*) from demand_events'))==int(antes)+1;report['banco_parado_s']=round(time.time()-s,1);ok('Banco parado: recusa sem texto técnico, sessão mantida e gravação aceita quando ele volta')

# 5 · Espaço de arquivos no limite.
b64=lambda x:base64.b64encode(x).decode();CHEIO=f'cheio{B}.txt';envia=lambda n,raw,k:t.post('arquivos/'+A,dict(op='enviar',nome=n,conteudo=b64(raw),demanda='D01',chave=k),*I)
org=t.sql(f"select org from principals where project='{A}' limit 1") if 'project' in t.sql("select string_agg(column_name,' ') from information_schema.columns where table_name='principals'").split() else t.sql('select org from file_blobs limit 1')
usado=int(t.sql(f"select coalesce(sum(size),0) from file_blobs where org='{org}'"));falta=299999990-usado
t.sql(f"insert into file_blobs(org,hash,size,body) select '{org}',repeat('f',60)||lpad(i::text,4,'0'),n,convert_to(repeat('0',n),'UTF8') from (select i,least(10000000,{falta}-i*10000000) n from generate_series(0,{(falta-1)//10000000}) i) x")
try:r=envia(CHEIO,f'conteudo {B}'.encode(),f'q{B}');assert r[0]==413 and 'A fábrica usa' in r[1]['detail'] and not t.sql("select 1 from files where nome='%s'"%CHEIO),r
finally:t.sql("set session_replication_role=replica;delete from file_blobs where hash like repeat('f',60)||'%'")
r=envia(CHEIO,f'conteudo {B}'.encode(),f'q{B}');assert r[0]==200,r;ok('Espaço no limite: recusa com o uso e o tamanho, nada gravado; com espaço, o mesmo envio entra')

# 6 · Conversão indisponível: o arquivo fica guardado e pode ser baixado; a cópia nasce quando o serviço volta.
def docx():
    f=io.BytesIO()
    with zipfile.ZipFile(f,'w') as z:
        z.writestr('[Content_Types].xml','<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>')
        z.writestr('_rels/.rels','<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="r1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')
        z.writestr('word/document.xml','<?xml version="1.0"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>Plano da horta '+str(B)+'</w:t></w:r></w:p></w:body></w:document>')
    return f.getvalue()
get=lambda id,como:t.python("import os,urllib.request as u,urllib.error\nq=u.Request('http://127.0.0.1:8000/api/arquivo/'+os.environ['U'],headers={'Cookie':os.environ['C'],'Origin':os.environ['O'],'X-Lab':'1','Sec-Fetch-Site':'same-origin'})\ntry:\n r=u.urlopen(q,timeout=60);print(r.status,len(r.read()))\nexcept urllib.error.HTTPError as e:print(e.code,e.read().decode()[:300])",U=f'{A}/{id}/{como}',C=I[0],O='https://127.0.0.1:'+porta)
raw=docx();t.docker('stop','-t','2',t.project+'-office66-1')
try:
    r=envia('plano.docx',raw,f'r{B}');assert r[0]==200,r;i=r[1]['id'];g=get(i,'ver');assert g.startswith('503') and 'Baixe o arquivo' in g,g;assert get(i,'baixar')==f'200 {len(raw)}'
finally:t.docker('start',t.project+'-office66-1')
healthy('office66');s=time.time()
while not (g:=get(i,'ver')).startswith('200'):assert time.time()-s<60,g;time.sleep(1)
ok('Conversão fora do ar: envio e download funcionam, a tela explica; ao voltar, a cópia aparece')
# 8 · Falta de memória derruba a API: ela volta sozinha, sem ninguém dar comando.
api=t.project+'-api-1';volta=lambda:int(t.docker('inspect',api,'--format','{{.RestartCount}}'));antes=volta();s=time.time();t.docker('update','--memory','45m','--memory-swap','45m',api)
try:
    while volta()==antes:assert time.time()-s<60,'a API não caiu nem voltou';time.sleep(.5)
finally:t.docker('update','--memory','384m','--memory-swap','768m',api)
healthy('api');healthy('web');assert web('backlog/'+A,nova(f'D{B+300}',f'k{B+300}'))[0]==200;report['falta_de_memoria_s']=round(time.time()-s,1);ok('Falta de memória: a API cai e volta sozinha')
# 9 · Parada, a instância quase não gasta: conferir saúde abre um programa por serviço, e a cada 2 s isso deixava os outros ambientes lentos.
for x in t.docker('ps','--filter','label=forgeia.instancia='+t.name,'--format','{{.Names}}').split():
    n=int(t.docker('inspect',x,'--format','{{if .Config.Healthcheck}}{{.Config.Healthcheck.Interval.Nanoseconds}}{{else}}15000000000{{end}}'));assert n>=15e9,(x,n)
assert int(t.docker('inspect',t.project+'-api-1','--format','{{.HostConfig.NanoCpus}}'))>=15e8,'a API volta a ficar presa quando a equipe entra junta'
ok('Serviço pronto é conferido a cada 15 segundos e a API tem mais de um processador')
print(json.dumps(report,ensure_ascii=False));print('falhas141 OK')
