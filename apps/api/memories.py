"""Read-only approved retrieval. Versioned manifests contain references only."""
from time import time
from uuid import uuid4
import json,re
import access,routing,model_profiles
from catalog import require,digest
import ambiente

AREA='Memórias'
SCOPES=['Organização','Projeto','Setor','Evento','Processo','Tarefa','Agente']
MODES=['Desativada','Textual','Híbrida']
CACHE={}
TERMS=[('cliente','clientes','cadastro','comprador','compradores','c001'),('relação','vínculo','endereco'),
       ('validar','validação','código'),('limite','máximo')]


def vector(text):
    return [int(any(w in text.casefold() for w in group)) for group in TERMS]


def sources(c,project):
    rows=c.execute("""SELECT DISTINCT ON(d.data->>'key') d.id,d.data,a.id approval
        FROM ledger d JOIN ledger a ON a.project=d.project AND a.kind='approval'
        AND a.data->>'document'=d.id::text WHERE d.project=%s AND d.module=%s
        AND d.kind='document' ORDER BY d.data->>'key',d.id DESC""",(project,access.module(project))).fetchall()
    result={}
    for row in rows:
        d=row['data']
        key=d['key']
        text=json.dumps(d['body'],ensure_ascii=False,sort_keys=True)
        if key=='codigo' and ambiente.trial():
            text+=' Git local fixtures/clientes/exemplos/help_config.py, extensao.py, propria.py'
        if key=='metamodelo' and ambiente.trial():
            text+=' Q01 SELECT nome FROM cliente WHERE codigo = ? (texto fictício)'
        result[key]=dict(id=row['id'],origin=project+'/'+access.module(project)+'/'+key,revision=d['version'],approval=row['approval'],
                         hash=digest(d),text=text,critical=d['critical'],
                         kind='DNA obrigatório' if key in ('global','sistema','modulo') else 'Catálogo técnico')
    return result


def state(c):
    row=c.execute('SELECT info FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 1',(AREA,)).fetchone()
    return row['info'] if row else dict(excluded=[],policies={},active=None,staged=None)


def recheck(c,project,person,docs):
    access.check(c,project,person,'Ler')
    fresh=sources(c,project)
    excluded=state(c)['excluded']
    return all(k not in excluded and k in fresh and not (fresh[k]['critical'] and fresh[k]['id']!=d['id'])
               for k,d in docs.items())


def manifest(docs,excluded):
    return {k:v['hash'] for k,v in docs.items() if k not in excluded}


import telemetry
@telemetry.span("memory")
def manage(c,org,project,actor,cmd,version,log,session):
    access.check(c,project,actor,'Ler')
    c.execute("SELECT pg_advisory_xact_lock(hashtext(%s))",(project,))
    s=state(c)
    docs=sources(c,project)
    d,op=cmd.args,cmd.op
    if op=='list':
        return dict(version=version,scopes=SCOPES,modes=MODES,state=s,
            sources=[dict(name=k,id=k) for k in docs if k not in s['excluded']],
            profiles=[p for p in model_profiles.records(c).values() if p['embeddings'] and p['connection']=='fake'],
            audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30',(AREA,)).fetchall())
    if op=='search':
        query=d['query'].strip().casefold()
        require(0<len(query)<=128,422)
        modes=[s['policies'].get(k,'Híbrida') for k in SCOPES]
        require('Desativada' not in modes,409,'Memória desativada')
        index=s['active']
        if index:
            require(index['expires']>time() and index['manifest']==manifest(docs,s['excluded']),409,'Índice expirado ou desatualizado')
        hybrid=d.get('mode')=='Híbrida' and 'Textual' not in modes
        if hybrid:
            require(index and routing.embedding(c,project,actor,index['profile'])==index['embedding'],409,'Reindexe o perfil')
        key=(str(org),session,digest(s),query,hybrid,digest(manifest(docs,s['excluded'])))
        hit=key in CACHE
        if not hit:
            matches=[]
            for k,r in docs.items():
                if k in s['excluded']:
                    continue
                text=r['text'].casefold()
                score=sum(text.count(t) for t in re.findall(r'\w{3,}',query))
                if hybrid:
                    left,right=vector(query),index['vectors'][k]
                    if index['backend']=='pgvector':
                        score-=c.execute('SELECT %s::vector <#> %s::vector AS n',(json.dumps(left),json.dumps(right))).fetchone()['n']
                    else:
                        score+=sum(x*y for x,y in zip(left,right,strict=True))
                if score:
                    matches.append((score,k))
            if len(CACHE)>=100:
                CACHE.pop(next(iter(CACHE)),None)
            CACHE[key]=sorted(matches,reverse=True)
        rows=[dict(**docs[k],score=score) for score,k in CACHE.get(key,[]) if k not in s['excluded']]
        require(recheck(c,project,actor,{k:docs[k] for _,k in CACHE.get(key,[])}),409)
        return dict(matches=rows,cache=hit,coverage='Parcial, embedding sintético' if hybrid else 'Textual')
    access.check(c,project,actor,'Gerenciar modelo')
    require(cmd.expected==version,409)
    if op=='policy':
        require(d['scope'] in SCOPES and d['mode'] in MODES,422)
        s['policies'][d['scope']]=d['mode']
    elif op=='index':
        e=routing.embedding(c,project,actor,d['profile'])
        m=manifest(docs,s['excluded'])
        backend='pgvector' if c.execute("SELECT 1 FROM pg_extension WHERE extname='vector'").fetchone() else 'Python'
        s['staged']=dict(id=str(uuid4()),profile=d['profile'],embedding=e,manifest=m,scope=project,
                         fragment='Documento inteiro',expires=time()+86400,backend=backend,
                         vectors={k:vector(docs[k]['text']) for k in m})
    elif op=='switch':
        i=s['staged']
        require(i and i['id']==d['id'] and i['manifest']==manifest(docs,s['excluded']) and i['expires']>time(),409)
        require(i['embedding']==routing.embedding(c,project,actor,i['profile']),409)
        s.update(active=i,staged=None)
    elif op in ('exclude','restore'):
        k=d['source']
        require(k in docs and docs[k]['kind']!='DNA obrigatório',409)
        s['excluded']=sorted((set(s['excluded'])|{k}) if op=='exclude' else set(s['excluded'])-{k})
        s.update(active=None,staged=None)
    elif op=='purge':
        s.update(active=None,staged=None)
    else:
        require(False,422)
    CACHE.clear()
    log(c,org,actor,AREA,op,s)
    return dict(id=(s['staged'] or {}).get('id'))
