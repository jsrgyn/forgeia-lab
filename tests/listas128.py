"""Contrato das listas, equivalência com a leitura completa, volume e conflito por registro. Só em instância descartável. Uso: . ./engine.sh; python3 -B tests/listas128.py <instância>
Os 5.000 registros de prova são gravados e desfeitos na mesma transação."""
import sys
from apoio123 import *
t=Instance(sys.argv[1])
CODE=r'''
import time,json,random,datetime
from fastapi import HTTPException
from psycopg.types.json import Jsonb
from catalog import connect,dict_row
import access,admin,backlog,evo,filas,listas,people,structure,usuarios
ok=lambda x:print('·',x,flush=True)
def no(code,f):
    try:f()
    except HTTPException as e:assert e.status_code==code,(e.status_code,e.detail);return e.detail
    raise AssertionError('esperava recusa '+str(code))
with connect() as db:
    c=db.cursor(row_factory=dict_row);people.system(c)
    got=c.execute("SELECT q.project,q.person FROM queue_members q JOIN people u ON u.person=q.person WHERE u.owner AND q.active ORDER BY q.project LIMIT 1").fetchone()
P,W=got['project'],got['person']
def enter(c):
    # A carga de prova passa do limite de tempo da API; as leituras medidas abaixo continuam com teto de um segundo.
    c.execute("SET LOCAL statement_timeout='60s'");backlog.context(c,P,W);return c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id']
# 1 · Contrato: máximo imposto, campos estranhos, ordem e filtro fora da lista.
with connect() as db:
    c=db.cursor(row_factory=dict_row);enter(c)
    for bad in (dict(tamanho=101),dict(tamanho=5000),dict(tamanho='25'),dict(tamanho=True),dict(pagina=0),dict(pagina=1.5),dict(busca='x'*81),dict(ordem='senha'),dict(ordem='--nome'),dict(ordem='nome; drop'),dict(filtros=dict(tipo='Outro')),dict(filtros=dict(outro='x')),dict(extra=1)):no(422,lambda:structure.listing(c,P,bad))
    assert structure.listing(c,P,{})['tamanho']==25;ok('Tamanho fora de 10, 25, 50 e 100, ordem, filtro e campo desconhecidos recusados')
# 2 · 5.000 de cada: tempo por página, união das páginas igual à leitura completa e ordem estável com empates.
with connect() as db:
    c=db.cursor(row_factory=dict_row);org=enter(c);unit=c.execute("SELECT id FROM nodes WHERE kind='Unidade' LIMIT 1").fetchone()['id']
    c.execute("SELECT set_config('lab.auth',%s,true)",(W,))
    c.execute("INSERT INTO nodes(org,name,kind,parent,owner_name) SELECT %s,'Setor '||(n%%50),'Setor',%s,%s FROM generate_series(1,5000) n",(org,unit,W))
    def everything(read,key='id',**k):
        out=[];p=1;worst=0
        while True:
            s=time.time();r=read(dict(k,pagina=p,tamanho=100));worst=max(worst,time.time()-s);out+=[x[key] for x in r['itens']]
            if p>=r['paginas']:return out,r['total'],worst
            p+=1
    full=c.execute('SELECT id::text id FROM nodes ORDER BY translate(lower(name),%s,%s),id',('áàâãäéèêëíìîïóòôõöúùûüçñ','aaaaaeeeeiiiiooooouuuucn')).fetchall()
    got,total,worst=everything(lambda a:structure.listing(c,P,a));assert got==[x['id'] for x in full] and total==len(full) and len(set(got))==total and worst<1,(total,len(full),worst);ok(f'Estrutura com {total} lugares: páginas somadas iguais à leitura completa, pior página em {worst:.3f} s')
    s=time.time();r=structure.listing(c,P,dict(busca='sétor 7',ordem='-pendencias'));assert r['total']==100 and time.time()-s<1;r=structure.listing(c,P,dict(pagina=900000));assert r['pagina']==r['paginas'] and r['itens'];ok('Busca sem acento e página além do fim, que devolve a última')
    # Registro criado por outra pessoa entre duas páginas: sem erro e sem repetir na mesma página.
    a=structure.listing(c,P,dict(pagina=2));c.execute("INSERT INTO nodes(org,name,kind,parent,owner_name) VALUES(%s,'AAA primeiro','Setor',%s,%s)",(org,unit,W));b=structure.listing(c,P,dict(pagina=3));assert len({x['id'] for x in b['itens']})==25 and b['total']==a['total']+1;ok('Registro novo durante a navegação não repete linha na página nem causa erro')
    db.rollback()
with connect() as db:
    c=db.cursor(row_factory=dict_row);enter(c);old=len(backlog.history(c));state=[s for s in filas.STATES];rows=[];random.seed(8);base=700000
    for n in range(5000):
        code=f'D{base+n}';end=random.choice(state)
        for v,(st,act,role) in enumerate([('Análise','Cadastrar','Autoria'),('QA','Integrar','Autoria'),(end,random.choice(['Aprovar','Devolver','Editar']),random.choice(['QA','Produto']))],1):
            when=(datetime.datetime(2026,1,1,12,tzinfo=datetime.timezone.utc)+datetime.timedelta(hours=n%2000+v)).isoformat()
            e=dict(project=P,code=code,version=v,actor=W,role=role,author=W,utc=when,action=act,source='x',state=st,reason='r',evidence='e',content=dict(problema=f'Busca {n%40}',objetivo='o',perfis='Suporte' if n%50==0 else 'p',fluxo='f',regras='' if n%30==0 else 'r',referencias='r',prioridade=['Alta','Média','Baixa'][n%3],responsavel=['Iara','Olavo'][n%2],dependencias=[f'D{base+n-1}'] if n%25==1 else []),decisions={},invalidated={},reviewedVersion=v-1,reviewedHash=None,hash='h')
            rows.append((P,code,v,W,f'k{n}-{v}','f',Jsonb(e)))
    # O banco só aceita evento da função que a pessoa tem: a carga troca a função e a transação desfaz tudo.
    for role in ('Autoria','QA','Produto'):
        assert c.execute('UPDATE queue_members SET responsibility=%s WHERE project=%s AND person=%s',(role,P,W)).rowcount
        c.executemany('INSERT INTO demand_events VALUES (%s,%s,%s,%s,%s,%s,%s)',[r for r in rows if r[6].obj['role']==role])
    # A mesma conta feita sobre o histórico inteiro, como o painel faz no navegador.
    items=backlog.history(c);Z=backlog.Z;last={k:v[-1] for k,v in items.items()};defects={r['code'] for r in c.execute('SELECT code FROM defects')};failed={(r['code'],r['version']) for r in c.execute("SELECT code,version FROM jobs WHERE state='falhas'")}
    dec=lambda k,**w:any(e['action'] in ('Aprovar','Devolver','Rejeitar') and all(e[a]==b for a,b in w.items()) for e in items[k])
    want={'bloqueadas':lambda k:last[k]['state']=='Bloqueada','com-alertas':lambda k:last[k]['state'] in filas.STOPPED or not last[k]['content']['regras'] or any(last[d]['state']!=Z for d in last[k]['content']['dependencias']) or k in defects or (k,last[k]['version']) in failed,
        'publicadas':lambda k:any(e['state']==Z for e in items[k]),'com-decisao':dec,'avaliadas':lambda k:dec(k,role='QA'),'devolvidas':lambda k:dec(k,role='QA',action='Devolver'),'com-defeito':lambda k:k in defects}
    worst=0
    for role in ('Produto','Operações','QA'):
        states={src for (src,act),(who,_,_) in backlog.MATRIX.items() if who==role and act not in filas.ASIDE and src!='Início'};want['na-minha-fila']=lambda k:last[k]['state'] in states
        for name,test in want.items():
            s=time.time();r=filas.listing(c,P,W,role,True,dict(filtros=dict(corte=name)));worst=max(worst,time.time()-s);n=sum(map(test,items));assert r['total']==n,(role,name,r['total'],n)
    assert old+5000==len(items) and worst<1,worst;ok(f'Demandas: {len(items)} com 15.000 eventos; oito recortes iguais ao histórico completo, pior em {worst:.3f} s')
    got,total,w2=(lambda f:f(lambda a:filas.listing(c,P,W,'QA',True,a),ordem='-prioridade',filtros=dict(responsavel='Iara')))(everything);assert len(set(got))==total==sum(e['content']['responsavel']=='Iara' for e in last.values()) and w2<1;ok(f'Todas as páginas ordenadas por prioridade, sem repetir: {total} em páginas de até {w2:.3f} s')
    r=filas.listing(c,P,W,'QA',True,dict(filtros=dict(de='2026-01-10',ate='2026-01-11')));assert r['total'] and time.time()-s<5;no(422,lambda:filas.listing(c,P,W,'QA',True,dict(filtros=dict(de='2026-01-11',ate='2026-01-10'))));no(422,lambda:filas.listing(c,P,W,'QA',True,dict(filtros=dict(de='ontem'))))
    db.rollback()
# 3 · Diário: situação atual por consulta igual à leitura completa; cursor sem repetição mesmo com gravação no meio.
with connect() as db:
    c=db.cursor(row_factory=dict_row);org=enter(c)
    for v in range(3):c.executemany("INSERT INTO admin_log(org,actor,area,action,info) VALUES(%s,%s,'Prova128','gravar',%s)",[(org,W,Jsonb(dict(id=f'i{n}',kind='prova',evo=1,project=P,env=evo.ENV,name=f'Item {n%70}',v=v))) for n in range(5000) if v==0 or n%(v+1)==0])
    s=time.time();folded={}
    for r in c.execute("SELECT info FROM admin_log WHERE area='Prova128' ORDER BY seq"):folded[r['info']['id']]=r['info']
    whole=time.time()-s;p=listas.Pedido(dict(tamanho=100),dict(nome="info->>'name'"));s=time.time();one=listas.consulta(c,p,listas.LATEST,['Prova128','prova',P,evo.ENV],"info->>'id'",dict(nome="info->>'name'"));page=time.time()-s
    seen=[r['info'] for r in c.execute(listas.LATEST,('Prova128','prova',P,evo.ENV))];assert len(seen)==5000==one['total'] and {r['id']:r for r in seen}==folded and page<1;ok(f'Situação atual pelo índice igual à leitura completa do diário: 5.000 registros, página em {page:.3f} s (leitura completa em {whole:.3f} s)')
    a=listas.diario(c,dict(tamanho=50),'area=%s',['Prova128']);c.execute("INSERT INTO admin_log(org,actor,area,action,info) VALUES(%s,%s,'Prova128','novo','{}')",(org,W));b=listas.diario(c,dict(tamanho=50,antes=a['proximo']),'area=%s',['Prova128']);assert not {x['seq'] for x in a['itens']}&{x['seq'] for x in b['itens']} and a['itens'][-1]['seq']>b['itens'][0]['seq'];ok('Cursor do diário não repete nem pula quando chega registro novo')
    mem=[dict(id=str(n),nome=f'Ítem {n%9}',x=None if n%5 else n) for n in range(300)];q=listas.Pedido(dict(tamanho=100,busca='item 3',ordem='-x'),dict(nome='nome',x='x'));r=listas.recorte(q,mem,'id',dict(nome='nome',x='x'),('nome',));assert r['total']==len([m for m in mem if m['nome'].endswith('3')]) and r['itens'][0]['x'] is not None and r['itens'][-1]['x'] is None
    db.rollback()
'''
print(t.python(CODE),flush=True)
ok=lambda x:print('·',x,flush=True)
# 4 · Pela API: tamanho recusado, sem sessão, conflito só do mesmo registro, reenvio e situação.
import json as J
def enter(login,password):r=t.post('account/entrar',dict(quem=login,senha=password));assert r[0]==200,r;return cookie(r),r[1]['csrf'],r[1]['project']
t.sql('delete from login_tries')
for word in ('Farol aceso na ilha','Vento leve na varanda','Barco azul no cais','Jardim calmo às sete'):
    r=t.post('account/entrar',dict(quem='marta',senha=word))
    if r[0]==200:break
assert r[0]==200,r;jar,csrf,F=cookie(r),r[1]['csrf'],r[1]['project'];me=r[1]['person']
A=lambda op,**d:t.post('admin/'+F,dict(area='Estrutura',op=op,args=d),jar,csrf)
for path,body in (('users/lista',dict(tamanho=101)),('filas/'+F,dict(tamanho=101)),('admin/'+F,dict(area='Estrutura',op='lista',args=dict(tamanho=101))),('admin/'+F,dict(area='Estrutura',op='historico',args=dict(tamanho=101)))):
    s,b,_=t.post(path,body,jar,csrf);assert s==422 and '100' in str(b),(path,s,b);assert t.post(path,{**body},'','')[0] in (401,403)
unit=A('lista',filtros=dict(tipo='Unidade'))[1]['itens'][0]['id'];key=os.urandom(8).hex();made=[A('create',kind='Setor',name='Prova 128',owner=me,parent=unit,chave=key) for _ in range(3)];assert len({J.dumps(x[1]) for x in made})==1 and made[0][0]==200,made;ident=made[0][1]['id'];ok('Máximo imposto nas quatro listas, sem sessão recusado e o mesmo envio três vezes cria um só registro')
v=A('ver',id=ident)[1]['versao'];assert A('create',kind='Setor',name='Outro 128',owner=me,parent=unit,chave=os.urandom(8).hex())[0]==200
assert A('edit',id=ident,name='Prova 128 b',owner=me,versao=v)[0]==200;s,b,_=A('edit',id=ident,name='Prova 128 c',owner=me,versao=v);assert s==409 and 'Outra pessoa' in str(b),b;assert A('ver',id=ident)[1]['nome']=='Prova 128 b'
s,b,_=A('edit',id=ident,name=' ',owner='ninguém',versao=A('ver',id=ident)[1]['versao']);assert s==422 and set(b['detail']['campos'])=={'name','owner'},b;ok('Mudança em outro registro não atrapalha; no mesmo registro, a segunda gravação recebe 409; erro volta por campo')
for op,state in (('archive','Inativo'),('restore','Ativo')):assert A(op,id=ident,versao=A('ver',id=ident)[1]['versao'])[0]==200;assert A('ver',id=ident)[1]['situacao']==state
other=[x for x in A('lista',busca='Outro 128')[1]['itens']];h=A('historico',registro=ident)[1]['itens'];assert [x['action'] for x in h]==['restore','archive','edit','create'] and all('info' not in x for x in h),h
for x in (ident,*[o['id'] for o in other]):assert A('archive',id=x,versao=A('ver',id=x)[1]['versao'])[0]==200
ok('Inativar, reativar e histórico do registro por cursor');print('listas128 OK')
