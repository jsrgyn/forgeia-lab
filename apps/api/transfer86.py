"""Etapa 86 · transferência de documentos, consultas, perfis e bases entre projetos ou ambientes.
O pacote leva definições e hashes, nunca segredos, aliases ativos, liberações a agentes nem resultados. No destino tudo volta a rascunho ou revisão e o índice é recriado."""
import base64,json
import catalog,editor47,evo,profiles83,rag81,sql85
from fastapi import HTTPException
from catalog import digest,require

AREA='Transferência de conhecimento'
READS=('export','preview')
KINDS=['documentos','consultas','perfis','bases']


def sources(x):
    s=profiles83.state(x.c,x.project)
    return dict(documentos={d['slug']:d for d in editor47.published(x.c).values() if d['scope']==x.project},consultas=sql85.published(x.of(sql85.AREA)),
        perfis={p['alias']:p for p in s['profile'].values() if p['state']=='Ativo'},bases={k:v for k,v in rag81.states(x.c,x.org,x.project).items() if v['active'] and v['owner']==x.actor})


def export(x):
    x.check('Exportar');src=sources(x);body={k:[] for k in KINDS}
    for k in KINDS:
        for name in x.many(k,limit=30):
            require(name in src[k],404,f'{k}: {name} indisponível');d=src[k][name]
            body[k].append({f:d[f] for f in ('slug','folder','title','kind','priority','markdown','files','tags')} if k=='documentos' else
                {f:d[f] for f in ('name','slug','folder','description','goal','category','module','dialect','sql','params','columns','masked','entities','tags','sectors')} if k=='consultas' else
                {f:v for f,v in d.items() if f not in ('id','version','state','parents','kind','at','actor','project','env')} if k=='perfis' else
                dict(settings={f:d[f] for f in ('alias','name','description','scope','collection','dimension','size','overlap','limit','minimum','context','retention','rerank','mode')},
                    documents=[dict(title=t['title'],text=t['text'],category=t['category']) for t in rag81.current(d).values() if not t['title'].startswith(('drive:','sql:'))]))
    require(any(body.values()),422,'Selecione ao menos um item')
    evo.safe(body)
    raw=evo.encode(dict(format='forgeia-conhecimento-86',origin=dict(project=x.project,env=evo.ENV),at=evo.now(),body=body))
    require(len(raw)<=900000,413,'Pacote acima de 900 KB')
    package=evo.encode(dict(content=base64.b64encode(raw).decode(),sha256=__import__('hashlib').sha256(raw).hexdigest(),signature=evo.sign(raw),env=evo.ENV))
    x.log(x.c,x.org,x.actor,AREA,'exportar',dict(project=x.project,counts={k:len(v) for k,v in body.items()},hash=digest(body)))
    return dict(name='conhecimento-86.json',content=base64.b64encode(package).decode(),info={k:len(v) for k,v in body.items()})


def opened(x):
    v=x.args.get('package')
    require(isinstance(v,str) and len(v)<=1400000,413)
    try:
        p=json.loads(v if v.lstrip().startswith('{') else base64.b64decode(v,validate=True));raw=base64.b64decode(p['content'],validate=True);ok=evo.verify(raw,p['signature'],p['env'])
        data=json.loads(raw)
        require(set(p)=={'content','sha256','signature','env'} and __import__('hashlib').sha256(raw).hexdigest()==p['sha256'] and data['format']=='forgeia-conhecimento-86' and set(data['body'])==set(KINDS),422,'Pacote inválido')
    except (ValueError,KeyError,TypeError):require(False,422,'Pacote inválido')
    require(ok,403,'Assinatura inválida: pacote alterado ou origem não confiável')
    evo.safe(data['body'])
    return data


def preview(x):
    d=opened(x);have=sources(x);docs={r['slug'] for r in editor47.records(x.c).values()}
    qs={q['slug'] for q in x.items('consulta',sql85.AREA).values()}
    name=lambda k,i:i['settings']['alias'] if k=='bases' else i['alias'] if k=='perfis' else i['slug']
    known=dict(documentos=docs,consultas=qs,perfis=set(have['perfis']),bases=set(rag81.states(x.c,x.org,x.project)))
    return dict(origem=d['origin'],itens=[dict(tipo=k,nome=name(k,i),efeito='nova versão em revisão' if name(k,i) in known[k] and k in('documentos','consultas') else 'cópia com outro nome' if name(k,i) in known[k] and k=='perfis' else 'conflito: já existe' if name(k,i) in known[k] else 'criar') for k in KINDS for i in d['body'][k]])


def load(x):
    d=opened(x);kind=x.pick('kind',KINDS);done=[]
    if kind=='documentos':
        try:role=catalog.scope(x.c,x.project,x.actor)
        except HTTPException:role=''
        require(role=='autor',403,'Somente a autoria do projeto cria rascunhos editoriais')
    for i in d['body'][kind]:
        if kind=='documentos':
            base=max([r['revision'] for r in editor47.records(x.c).values() if r['slug']==i['slug']],default=0)
            evo.delegate(x,editor47.AREA,'draft',dict(document=dict(i,rag={}),base=base,external=True));done.append(i['slug'])
        elif kind=='consultas':
            base=max([q['revision'] for q in x.items('consulta',sql85.AREA).values() if q['slug']==i['slug']],default=0)
            evo.delegate(x,sql85.AREA,'save',dict(i,alias='',rag=True,base=base,note='Importada de '+d['origin']['project']));done.append(i['slug'])
        elif kind=='perfis':
            levels={l['name'] for l in profiles83.state(x.c,x.project)['level'].values()}
            require(not i.get('autonomy') or i['autonomy'] in levels,409,f"Nível {i['autonomy']} ausente no destino: prepare o módulo Personalidades antes de importar")
            evo.delegate(x,profiles83.AREA,'import',dict(format='forgeia-perfis-83',profiles=[dict(i,owner=x.actor)]));done.append(i['alias'])
        else:
            agent=x.text('agent',60);s=i['settings']
            r=evo.delegate(x,rag81.AREA,'wizard',dict(s,agent=agent,scope='Agente',default=False))
            st=rag81.states(x.c,x.org,x.project)[s['alias']]
            st['docs'].clear();st['versions'].clear()
            for t in i['documents']:rag81.put(st,t['title'],t['text'],t['category'],'md','Própria')
            st['job'].update(full=True,wizard=False);rag81.store(x.c,x.org,x.project,st)
            x.after.append(lambda p=x.project,o=x.actor,r=r:rag81.schedule(p,o,r));done.append(s['alias'])
    x.save('importacao',dict(name=kind,origin=d['origin'],items=done),'importar')
    return dict(tipo=kind,criados=done,estado='rascunho ou revisão; índice em recriação' if kind=='bases' else 'rascunho ou revisão')


def view(x):
    src=sources(x);agents=[dict(id=k,name=r['name']) for k,r in rag81.agents(x.c,x.org,x.project).items() if r['human']==x.actor]
    F=evo.field
    return dict(title=AREA,intro='Pacote assinado com definições. Sem segredos, resultados, aliases de banco ou liberações. No destino, tudo exige nova revisão.',sections=[
        evo.section('Exportar',forms=[evo.form('export','Gerar pacote',*[F(k,k.capitalize(),'multi',sorted(src[k])[-40:],optional=True) for k in KINDS])]),
        evo.section('Importar',forms=[evo.form('preview','Prévia do pacote',F('package','Arquivo do pacote','textfile')),
            evo.form('import','Importar tipo selecionado',F('package','Arquivo do pacote','textfile'),F('kind','Tipo','text',KINDS),F('agent','Agente de destino (bases)','text',agents,optional=True),confirm=True)]),
        evo.section('Histórico',table=evo.table(['Quando','Tipo','Origem','Itens','Pessoa'],[[i['at'],i['name'],i['origin']['project']+' · '+i['origin']['env'],', '.join(i['items']),i['author']] for i in x.items('importacao').values()]))])


OPS={'export':export,'preview':preview,'import':load}
