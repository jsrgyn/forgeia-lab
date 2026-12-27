"""Etapa 85 · biblioteca SQL: autoria, revisão por outra pessoa, execução somente leitura por alias, agente com versão fixada.
Abrir, formatar, validar e documentar nunca tocam o banco. Executar, amostrar e planejar são ações explícitas fora da transação do portal."""
import base64,json,re,threading,time
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from decimal import Decimal,InvalidOperation
from pathlib import Path
import sqlite3,psycopg
from sementes import allowed
import access,databases48,evo,sqltext85 as text
from catalog import require,digest
from fastapi import HTTPException

AREA='Biblioteca SQL'
READS=('open','format','validate','document','metadata','run','sample','plan','result','cancel','export','agent-run','compare')
TYPES=['inteiro','decimal','texto','data','booleano']
EXECUTED={'SQLite':'SQLite','PostgreSQL':'PostgreSQL'}
MAX_ROWS=200
RUNS={};LOCK=threading.Lock();POOL=ThreadPoolExecutor(max_workers=2,thread_name_prefix='sql85')


def profiles(x):
    """Aliases da central 48 visíveis ao setor da pessoa."""
    sector=access.row(x.c,x.project,x.actor)['sector'];rows={}
    for r in x.c.execute("SELECT info FROM admin_log WHERE area=%s AND action IN ('register','revoke') ORDER BY seq",(databases48.AREA,)):
        i=r['info']
        if i['env']==evo.ENV and i['sector']==sector:rows[i['alias']]=i
    return {k:v for k,v in rows.items() if v['active']}


def dialect_of(p):return p['engine']


def catalog_of(profile):
    """Metadados autorizados: só o que a conta reader enxerga."""
    out={}
    with databases48.connection(profile) as db:
        if profile.engine=='SQLite':
            for (name,) in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name<>'destination' ORDER BY 1").fetchall():
                q=name.replace('"','')
                out[name]=dict(columns=[dict(name=r[1],type=r[2],pk=bool(r[5]),nullable=not r[3]) for r in db.execute(f'PRAGMA table_info("{q}")')],
                    indexes=[r[1] for r in db.execute(f'PRAGMA index_list("{q}")')],links=[f'{r[3]} → {r[2]}.{r[4]}' for r in db.execute(f'PRAGMA foreign_key_list("{q}")')])
        else:
            for t,col,typ,nul in db.execute("SELECT table_name,column_name,data_type,is_nullable FROM information_schema.columns WHERE table_schema='public' AND table_name<>'destination' ORDER BY table_name,ordinal_position"):
                out.setdefault(t,dict(columns=[],indexes=[],links=[]))['columns'].append(dict(name=col,type=typ,pk=False,nullable=nul=='YES'))
            for t,name,definition in db.execute("SELECT tablename,indexname,indexdef FROM pg_indexes WHERE schemaname='public'"):
                if t in out:
                    out[t]['indexes'].append(name)
                    if name.endswith('_pkey'):
                        for k in out[t]['columns']:k['pk']=k['name'] in re.findall(r'\((.*)\)',definition)[0].split(', ')
    return out


def concept():
    # O dicionário conceitual que acompanha o laboratório é exemplo. Fora da simulação vale só o metadado lido do banco.
    if not allowed():return dict(origin='',entities={},domains={},functions=[],helps={},returns={},queries=[])
    m=json.loads((Path(__file__).parent/'sementes/mysql.json').read_text())
    return dict(origin=m['origem'],entities={e['nome']:[f"{a['nome']}: {a['dominio']}" for a in e['atributos']] for e in m['entidades']},
        domains=m['dominios'],functions=[f['nome'] for f in m['funcoes']],helps=m['Helps'],returns=m['retornos'],queries=[q['id']+' · '+q['descricao'] for q in m['consultas']])


def spec(x):
    a=x.args
    dialect=x.pick('dialect',text.DIALECTS)
    sql=a.get('sql','');found=text.params(sql)
    declared=a.get('params') or {}
    require(isinstance(declared,dict) and all(v in TYPES for v in declared.values()),422,'Tipos de parâmetro inválidos')
    require(set(declared)==set(found),422,'Declare o tipo de cada parâmetro: '+(', '.join(sorted(set(found)^set(declared))) or 'nenhum'))
    columns=x.many('columns',limit=40);masked=x.many('masked',limit=40)
    require(set(masked)<=set(columns),422,'Coluna mascarada fora das colunas esperadas')
    known=concept()
    entities=x.many('entities',list(known['entities']))
    alias=a.get('alias','')
    require(not alias or re.fullmatch('[a-z][a-z0-9-]{1,31}',alias),422)
    name=x.text('name',80,3)
    slug=re.sub(r'[^a-z0-9]+','-',x.text('slug',40,3).lower()).strip('-')
    return dict(name=name,slug=slug,folder=x.text('folder',45),description=x.text('description',600),goal=x.text('goal',300),category=x.text('category',40),
        module=x.text('module',40),alias=alias,dialect=dialect,sql=sql,params=declared,columns=columns,masked=masked,entities=entities,tags=x.many('tags',limit=8),
        sectors=x.many('sectors',limit=8),rag=bool(a.get('rag',True)))


def published(x):return {q['slug']:q for q in x.items('consulta').values() if q['status']=='Publicada'}


def save(x):
    x.check('Editar')
    s=spec(x);report=text.analyse(s['sql'],s['dialect'])
    revs=[q for q in x.items('consulta').values() if q['slug']==s['slug']]
    latest=max((q['revision'] for q in revs),default=0)
    require(x.args.get('base',0)==latest,409,f'Edição concorrente: a versão mais nova é v{latest}')
    return x.save('consulta',dict(s,revision=latest+1,status='Rascunho' if report['problems'] else 'Em revisão',report=report,hash=digest([s['sql'],s['dialect'],s['params']]),grants={},version_note=x.args.get('note','')[:200]),'versao')


def approve(x):
    x.check('Editar')
    q=x.get('consulta',x.args.get('id'));x.independent(q);x.role('Engenharia','QA','Operações')
    require(q['status']=='Em revisão',409,'Só versões em revisão e sem problema estático')
    require(text.analyse(q['sql'],q['dialect'])['ok'],409,'Validação estática reprovada')
    old=published(x).get(q['slug'])
    if old:x.save('consulta',dict(old,status='Histórica',grants={}),'substituir')
    q=x.save('consulta',dict(q,status='Publicada',reviewer=x.actor),'publicar')
    if q['rag']:index(x,q)
    return dict(id=q['id'],status=q['status'])


def index(x,q,remove=False):
    """RAG recebe SQL aprovado e documentação; nunca resultados. Usa a base configurada e gerida pela autoria."""
    import rag81
    s=rag81.states(x.c,x.org,x.project)
    for base in s.values():
        if base['alias'] not in x.items('indice') or not x.items('indice')[base['alias']]['active']:continue
        title='sql:'+q['slug']
        base['docs'].pop(title,None)
        for g in (base.get('generation') or {},base.get('previous') or {}):g.get('items',{}).pop(title,None)
        if remove:rag81.store(x.c,x.org,x.project,base);continue
        base['versions'][title]=q['revision']-1
        rag81.put(base,title,document_text(q),'SQL','md','Própria')
        base['job']=dict(id=digest([title,q['revision'],time.time()])[:32],status='Na fila',full=False,wizard=False)
        rag81.store(x.c,x.org,x.project,base)
        job=dict(alias=base['alias'],ticket=base['job']['id']);x.after.append(lambda p=x.project,o=base['owner'],j=job:rag81.schedule(p,o,j))


def rag_base(x):
    import rag81
    x.check('Editar')
    alias=x.text('alias',40);s=rag81.states(x.c,x.org,x.project).get(alias)
    require(s and s['active'] and s['owner']==x.actor,403,'Base inexistente, inativa ou fora da sua gestão')
    x.save('indice',dict(id=alias,active=bool(x.args.get('active',True))),'indice')


def document_text(q):
    rows=[f"# {q['name']} (v{q['revision']})",'',q['description'],'',f"Objetivo: {q['goal']}",f"Módulo: {q['module']} · Dialeto: {q['dialect']} · Alias lógico: {q['alias'] or 'não definido'}",
        '','## Parâmetros',*([f'- {k}: {v}' for k,v in q['params'].items()] or ['- nenhum']),'','## Colunas esperadas',*[f"- {k}{' (mascarada)' if k in q['masked'] else ''}" for k in q['columns']],
        '','## Entidades conceituais',*([f'- {k}' for k in q['entities']] or ['- nenhuma associada']),'','## Relações físicas citadas',*([f'- {k}' for k in q['report']['tables']] or ['- nenhuma']),'','## SQL','```sql',text.fmt(q['sql']).strip(),'```']
    return '\n'.join(rows)


def status(x):
    q=x.get('consulta',x.args.get('id'));op=x.args.get('to')
    require(op=='Revogada' and q['status']=='Publicada',409)
    x.independent(q);x.check('Editar')
    x.save('consulta',dict(q,status='Revogada',grants={}),'revogar');index(x,q,remove=True)


def grant(x):
    """Disponibilizar ao agente é ação separada e fixa a versão publicada."""
    import roster
    x.check('Autorizar ferramenta')
    q=x.get('consulta',x.args.get('id'));agent=x.text('agent',60)
    require(q['status']=='Publicada',409,'Somente consulta publicada pode ser liberada a agente')
    pool={k:r for k,r in roster.roster(x.c,x.org,x.project).items() if r['status']=='Ativo'}
    require(agent in pool,403,'Agente fora do projeto ou inativo')
    grants=dict(q['grants'])
    if x.args.get('revoke'):grants.pop(agent,None)
    else:grants[agent]=dict(version=q['revision'],hash=q['hash'],name=pool[agent]['label'],by=x.actor)
    x.save('consulta',dict(q,grants=grants),'liberar' if not x.args.get('revoke') else 'retirar')


# ---------- Execução ----------
def coerce(declared,values):
    require(isinstance(values,dict) and set(values)==set(declared),422,'Informe exatamente os parâmetros declarados')
    out={}
    for k,t in declared.items():
        v=values[k]
        try:
            if t=='inteiro':
                require(re.fullmatch(r'-?\d{1,15}',str(v)) and type(v) is not bool,422);out[k]=int(v)
            elif t=='decimal':out[k]=Decimal(str(v));require(out[k].is_finite(),422)
            elif t=='data':out[k]=date.fromisoformat(str(v))
            elif t=='booleano':require(v in (True,False,'true','false'),422);out[k]=v in (True,'true')
            else:require(isinstance(v,str) and len(v)<=200,422);out[k]=v
        except (ValueError,InvalidOperation,HTTPException):require(False,422,f'Parâmetro {k}: esperado {t}')
    return out


def prepare(x,q,values,kind,actor=None):
    """Valida tudo antes de tocar o banco e devolve o trabalho a executar após a transação."""
    rows=profiles(x);alias=x.args.get('alias') or q['alias']
    require(alias in rows,409,'Alias ausente neste setor ou ambiente')
    p=databases48.Profile.model_validate({k:rows[alias][k] for k in databases48.Profile.model_fields})
    require(p.engine in databases48.REAL,409,f'{p.engine}: somente validação estática neste laboratório')
    require(p.engine==q['dialect'],409,f"Dialeto {q['dialect']} incompatível com o alias {alias} ({p.engine})")
    args=coerce(q['params'],values)
    if p.engine=='SQLite':args={k:str(v) if isinstance(v,(date,Decimal)) else v for k,v in args.items()}
    page=dict(limit=x.num('limit',1,MAX_ROWS,50),offset=x.num('offset',0,100000,0),order=x.args.get('order',''),desc=bool(x.args.get('desc')),filter=x.args.get('filter',''),filter_column=x.args.get('filter_column',''))
    for k in ('order','filter_column'):require(not page[k] or page[k] in q['columns'],422,'Coluna fora do contrato')
    require(isinstance(page['filter'],str) and len(page['filter'])<=80,422)
    require(not page['filter_column'] or page['filter_column'] not in q['masked'],403,'Coluna mascarada não aceita filtro')
    ticket=evo.new()+evo.new()
    with LOCK:
        for k in [k for k,r in RUNS.items() if time.time()-r['at']>600]:RUNS.pop(k)
        require(sum(r['state']=='Executando' and r['owner']==x.actor for r in RUNS.values())<2,429,'Limite de execuções simultâneas por pessoa')
        RUNS[ticket]=dict(owner=x.actor,project=x.project,state='Executando',at=time.time(),db=None,cancel=False,alias=alias,engine=p.engine,masked=q['masked'],columns=q['columns'],name=q['name'])
    x.log(x.c,x.org,x.actor,AREA,kind,dict(project=x.project,env=evo.ENV,query=q.get('id','rascunho'),revision=q.get('revision'),alias=alias,params=sorted(args),ticket=ticket[:8]))
    x.after.append(lambda:POOL.submit(execute,ticket,p,q['sql'],q['dialect'],args,page,kind,None if not q.get('strict') else q['report']))
    return dict(ticket=ticket,state='Executando',alias=alias,engine=p.engine)


def mask(v):return None if v is None else str(v)[:1]+'***'


def execute(ticket,p,sql,dialect,args,page,kind,_report):
    r=RUNS[ticket];start=time.monotonic()
    def end(state,**k):r.update(state=state,db=None,ms=round((time.monotonic()-start)*1000),**k)
    try:
        tables=catalog_of(p)
        report=text.analyse(sql,dialect,tables)
        if not report['ok']:return end('Recusada',error='; '.join(report['problems']))
        with databases48.connection(p) as db:
            r['db']=db
            if r['cancel']:return end('Cancelada')
            body=text.bind(sql,dialect);pg=p.engine=='PostgreSQL'
            if pg:db.rollback();db.execute('SET TRANSACTION READ ONLY')
            if kind=='plan':
                rows=db.execute(('EXPLAIN (FORMAT JSON) ' if pg else 'EXPLAIN QUERY PLAN ')+body,args).fetchall()
                return end('Concluída',plan=rows[0][0] if pg else [x[3] for x in rows])
            q='"%s"';outer=f'SELECT * FROM (\n{body}\n) AS q'
            if page['filter_column'] and page['filter']:
                outer+=' WHERE CAST('+q%page['filter_column']+' AS TEXT) LIKE '+('%(__f)s' if pg else ':__f');args=dict(args,__f='%'+page['filter']+'%')
            if page['order']:outer+=' ORDER BY '+q%page['order']+(' DESC' if page['desc'] else '')
            outer+=f" LIMIT {page['limit']+1} OFFSET {page['offset']}"
            cur=db.execute(outer,args);columns=[d[0] for d in cur.description];rows=cur.fetchmany(page['limit']+1)
        if columns!=r['columns']:return end('Recusada',error='Colunas diferentes do contrato: '+', '.join(columns))
        more=len(rows)>page['limit'];rows=rows[:page['limit']]
        data=[[mask(v) if columns[i] in r['masked'] else v if type(v) in (int,float,bool,type(None),dict,list) else str(v) for i,v in enumerate(row)] for row in rows]
        end('Concluída',rows=data,more=more,count=len(data),offset=page['offset'])
    except HTTPException as e:end('Cancelada' if r['cancel'] else 'Falha',error=str(e.detail)+timeout_note(e))
    except Exception as e:end('Falha',error=type(e).__name__)


def timeout_note(e):
    cause=e.__context__
    if isinstance(cause,psycopg.errors.QueryCanceled) or isinstance(cause,sqlite3.OperationalError) and 'interrupted' in str(cause):return ' · tempo limite atingido ou cancelamento'
    if isinstance(cause,(psycopg.Error,sqlite3.Error)):return ' · '+type(cause).__name__
    return ''


def current(x):
    q=x.get('consulta',x.args['id']) if x.args.get('id') else None
    if q:
        require(q['status']!='Revogada',409,'Consulta revogada');return q
    s=spec(x);return dict(s,report=text.analyse(s['sql'],s['dialect']))


def run(x,kind='run'):
    x.check('Executar');x.check('Usar conexão')
    q=current(x)
    require(q['report']['ok'],422,'; '.join(q['report']['problems']))
    return prepare(x,q,x.args.get('values',{}),kind)


def sample(x):
    x.args['limit']=5;return run(x,'sample')


def ticket(x):
    r=RUNS.get(x.args.get('ticket'))
    require(r and r['owner']==x.actor and r['project']==x.project,404,'Execução indisponível')
    return r


def result(x):
    return {k:v for k,v in ticket(x).items() if k not in ('db','owner','cancel')}


def cancel(x):
    r=ticket(x);r['cancel']=True;db=r['db']
    if db is not None:
        db.interrupt() if isinstance(db,sqlite3.Connection) else db.cancel_safe(timeout=2)
    return dict(state='Cancelamento solicitado')


def export(x):
    x.check('Exportar')
    r=ticket(x);kind=x.pick('format',['CSV','JSON','XLSX'])
    require(r['state']=='Concluída' and 'rows' in r,409,'Sem resultado para exportar')
    x.log(x.c,x.org,x.actor,AREA,'exportar',dict(project=x.project,env=evo.ENV,format=kind,rows=len(r['rows'])))
    flat=[[json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list)) else v for v in row] for row in r['rows']]
    data=evo.to_csv(r['columns'],flat).encode() if kind=='CSV' else json.dumps([dict(zip(r['columns'],row)) for row in r['rows']],ensure_ascii=False,indent=1).encode() if kind=='JSON' else evo.to_xlsx({'Resultado':[r['columns'],*flat]})
    return dict(name='resultado.'+kind.lower(),content=base64.b64encode(data).decode())


def agent_run(x):
    """Agente informa só consulta e parâmetros. A versão liberada precisa ser a publicada."""
    import roster
    x.check('Usar conexão')
    agent=x.args.get('agent');pool=roster.roster(x.c,x.org,x.project)
    require(agent in pool and pool[agent]['status']=='Ativo' and pool[agent]['human']==x.actor,403,'Agente fora da sua responsabilidade')
    q=published(x).get(x.args.get('slug',''))
    require(q,404,'Consulta não publicada')
    g=q['grants'].get(agent)
    require(g and g['version']==q['revision'] and g['hash']==q['hash'],403,'Consulta não liberada a este agente nesta versão')
    require(set(x.args)<={'agent','slug','values','limit','offset'},422,'Agente informa somente a consulta e os parâmetros')
    return prepare(x,q,x.args.get('values',{}),'agent-run')


def metadata(x):
    x.check('Usar conexão')
    rows=profiles(x);alias=x.text('alias',32)
    require(alias in rows,409,'Alias ausente neste setor ou ambiente')
    p=databases48.Profile.model_validate({k:rows[alias][k] for k in databases48.Profile.model_fields})
    require(p.engine in databases48.REAL,409,f'{p.engine}: contrato sem conexão neste laboratório')
    return dict(alias=alias,engine=p.engine,physical=catalog_of(p),conceptual=concept())


def view(x):
    import rag81,roster
    qs=list(x.items('consulta').values())
    # `atual` marca a versão mais nova de cada consulta: é ela que a biblioteca mostra.
    top={}
    for q in qs:top[q['slug']]=max(top.get(q['slug'],0),q['revision'])
    return dict(records=[dict(q,atual=q['revision']==top[q['slug']]) for q in qs[::-1]],dialects=text.DIALECTS,types=TYPES,concept=concept(),module=access.module(x.project),executed=list(EXECUTED),
        aliases=[dict(alias=k,engine=v['engine'],env=v['env'],real=v['engine'] in databases48.REAL) for k,v in profiles(x).items()],
        agents={k:r['label'] for k,r in roster.roster(x.c,x.org,x.project).items() if r['status']=='Ativo'},
        mine=[k for k,r in roster.roster(x.c,x.org,x.project).items() if r['status']=='Ativo' and r['human']==x.actor],
        can={k:x.can(k) for k in ('Editar','Executar','Exportar','Autorizar ferramenta')},reviewer=x.job in ('Engenharia','QA','Operações'),
        bases=[b['alias'] for b in rag81.states(x.c,x.org,x.project).values() if b['active'] and b['owner']==x.actor],indexes=[k for k,v in x.items('indice').items() if v['active']])


OPS=dict(save=save,approve=approve,status=status,grant=grant,index=rag_base,metadata=metadata,run=run,sample=sample,plan=lambda x:run(x,'plan'),result=result,cancel=cancel,export=export,
    open=lambda x:x.get('consulta',x.args.get('id')),format=lambda x:dict(sql=text.fmt(x.args.get('sql',''))),
    validate=lambda x:text.analyse(x.args.get('sql',''),x.pick('dialect',text.DIALECTS)),
    document=lambda x:dict(markdown=document_text(x.get('consulta',x.args.get('id')))))
OPS['agent-run']=agent_run
def compare(x):
    import difflib
    a,b=x.get('consulta',x.args.get('id')),x.get('consulta',x.args.get('other'))
    require(a['slug']==b['slug'],409)
    return dict(diff='\n'.join(difflib.unified_diff(text.fmt(b['sql']).splitlines(),text.fmt(a['sql']).splitlines(),lineterm='')) or 'Sem diferenças')
OPS['compare']=compare
