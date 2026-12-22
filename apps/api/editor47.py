"""Scoped Markdown publications, immutable references and bounded ZIP exchange."""
import base64,io,json,re,zipfile,difflib
from pydantic import BaseModel,Field
import catalog,access,portable
from catalog import require,digest

AREA='Biblioteca editorial'
KINDS=['Contexto Mestre','DNA técnico','DNA funcional','Skill','Instruções','Padrão','Manifesto','Regra','Manual','Contrato','Procedimento']
SLUG=r'[a-z][a-z0-9-]{1,39}'
FILE=r'[a-zA-Z0-9_-]{1,40}\.(?:txt|png|pdf)'
LINK=r'\[([^\]\n]+)\]\(([^)\n]*)\)'


class Draft(BaseModel,extra='forbid',strict=True):
    slug:str=Field(pattern='^'+SLUG+'$')
    folder:str=Field(pattern=r'^[\w -]{1,45}$')
    title:str=Field(min_length=2,max_length=80)
    kind:str
    priority:int=Field(ge=1,le=5)
    markdown:str=Field(min_length=1,max_length=16000)
    files:dict[str,str]=Field(default_factory=dict,max_length=4)


def records(c):
    return {x['info']['id']:x['info'] for x in c.execute('SELECT info FROM admin_log WHERE area=%s ORDER BY seq',(AREA,))}


def published(c):
    return {x['slug']:x for x in records(c).values() if x['status']=='Publicado'}


def pins(c,project,person):
    if not access.extras(project):return []
    return [dict(id=x['id'],slug=x['slug'],revision=x['revision'],hash=x['hash'])
            for x in sorted(published(c).values(),key=lambda x:x['priority'],reverse=True)]


def validate(d,available):
    require(d.kind in KINDS and d.title.strip() and d.markdown.strip(),422)
    for name,value in d.files.items():
        require(re.fullmatch(FILE,name) and len(base64.b64decode(value,validate=True))<=16384,422)
    links=[]
    for _,link in re.findall(LINK,d.markdown):
        if link.startswith('anexos/'):
            require(link[7:] in d.files,422,'Anexo ausente')
        else:
            require(link.endswith('.md') and link[:-3] in available and link[:-3]!=d.slug,422,'Referência indisponível')
            links.append(link[:-3])
    require('](' not in re.sub(LINK,'',d.markdown),422,'Link incompleto')
    return links


def archive(doc,active):
    stream=io.BytesIO()
    todo=[doc]
    meta={}
    with zipfile.ZipFile(stream,'w',compression=zipfile.ZIP_DEFLATED) as z:
        while todo:
            x=todo.pop()
            key=x['slug']
            if key in meta:continue
            require(len(meta)<8,413)
            portable.safe(x['markdown']+' '+x['title'])
            meta[key]={k:x[k] for k in ('slug','folder','title','kind','priority')}
            z.writestr(key+'.md',x['markdown'].encode())
            for name,data in x['files'].items():
                path='anexos/'+name
                raw=base64.b64decode(data)
                if path in z.namelist():require(z.read(path)==raw,409,'Anexos homônimos')
                else:z.writestr(path,raw)
            meta[key]['files']=list(x['files'])
            for link in x['links']:
                require(link in active,409,'Referência revogada')
                todo.append(active[link])
        z.writestr('editor.json',portable.encode(meta))
        require(sum(i.file_size for i in z.infolist())<=150000,413)
    return base64.b64encode(stream.getvalue()).decode()


def unpack(value):
    require(len(value)<=230000,413)
    try:
        with zipfile.ZipFile(io.BytesIO(base64.b64decode(value,validate=True))) as z:
            names=z.namelist()
            require(len(names)==len(set(names))<=41 and 'editor.json' in names,422)
            require(sum(x.file_size for x in z.infolist())<=150000,413)
            require(all(re.fullmatch('editor[.]json|'+SLUG+'[.]md|anexos/'+FILE,k) for k in names),422)
            meta=json.loads(z.read('editor.json'))
            require(type(meta) is dict and 1<=len(meta)<=8,422)
            result=[]
            for slug,x in meta.items():
                require(x['slug']==slug and type(x['files']) is list,422)
                files={n:base64.b64encode(z.read('anexos/'+n)).decode() for n in x.pop('files')}
                result.append(Draft(**x,markdown=z.read(slug+'.md').decode(),files=files))
            return result
    except (zipfile.BadZipFile,RuntimeError,KeyError,ValueError,TypeError,EOFError):
        require(False,422,'Pacote editorial inválido')


def manage(c,org,project,actor,cmd,version,log):
    role=catalog.scope(c,project,actor)
    docs=records(c)
    active=published(c)
    op,d=cmd.op,cmd.args
    if op=='list':
        activities=c.execute("SELECT id,data->'editorial' citations FROM ledger WHERE kind='activity' AND data ? 'editorial' ORDER BY id DESC LIMIT 50").fetchall()
        for activity in activities:
            for pin in activity['citations']:
                pin['blocked']=docs.get(pin['id'],{}).get('critical',True)
        return dict(role=role,project=project,version=version,kinds=KINDS,activities=activities,
            templates={k:'# '+k+'\n\n## Objetivo\n\n## Evidências\n' for k in KINDS},
            records=[{k:v for k,v in x.items() if k not in ('files','markdown')} for x in docs.values()],
            audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30',(AREA,)).fetchall())
    require(cmd.expected==version,409)
    if op in ('draft','import'):
        access.check(c,project,actor,'Editar')
        require(role=='autor')
        batch=unpack(d['zip']) if op=='import' else [Draft.model_validate(d['document'])]
        for draft in batch:
            previous=[x for x in docs.values() if x['slug']==draft.slug]
            links=validate(draft,set(active)|{item.slug for item in batch})
            revision=len(previous)+1
            info=draft.model_dump()
            external=op=='import' or d.get('external') is True or any(x['external'] for x in previous)
            row=dict(**info,id=digest([str(org),draft.slug,revision]),owner=actor,scope=project,
                     revision=revision,links=links,status='Revisão',critical=False,external=external,hash=digest(info))
            log(c,org,actor,AREA,op,row)
        return dict(id=row['id'],count=len(batch))
    x=docs.get(d['id'])
    require(x,404)
    if op=='open':
        require(not x['critical'],409,'Bloqueio crítico')
        return x
    if op=='compare':
        y=docs.get(d['other'])
        require(y and y['slug']==x['slug'] and not x['critical'] and not y['critical'],409)
        return dict(diff='\n'.join(difflib.unified_diff(y['markdown'].splitlines(),x['markdown'].splitlines(),lineterm='')))
    if op=='export':
        access.check(c,project,actor,'Exportar')
        require(x['status']=='Publicado')
        return dict(zip=archive(x,active))
    require(role=='revisor' and actor!=x['owner'])
    access.check(c,project,actor,'Editar')
    if op=='approve':
        require(x['status']=='Revisão' and all(k in active for k in x['links']),409)
        old=active.get(x['slug'])
        if old:
            require(x['revision']>old['revision'],409)
            log(c,org,actor,AREA,'archive',dict(old,status='Histórico'))
        x.update(status='Publicado',reviewer=actor)
    elif op=='revoke':
        require(x['status'] in ('Publicado','Histórico') and type(d['critical']) is bool,409)
        x.update(status='Revogado',critical=d['critical'])
    else:require(False,422)
    log(c,org,actor,AREA,op,x)
    return dict(id=x['id'])
