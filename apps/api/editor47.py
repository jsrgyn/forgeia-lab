"""Scoped Markdown publications, immutable references and bounded ZIP exchange."""
import base64,io,json,re,zipfile,difflib,time
from pydantic import BaseModel,Field
import catalog,access,portable,md84
from catalog import require,digest

AREA='Biblioteca editorial'
KINDS=['Contexto Mestre','DNA técnico','DNA funcional','Skill','Instruções','Padrão','Manifesto','Regra','Manual','Contrato','Procedimento',
       'Personalidade','Arquitetura','API','SQL','Requisitos','Plano técnico','QA','Release','Suporte']
# Etapa 84: modelos com front matter (dado, nunca executado) e seções próprias de cada tipo.
SECTIONS={'Contexto Mestre':['Missão','Escopo','Restrições','Glossário'],'DNA técnico':['Stack','Padrões','Decisões','Dívidas'],
    'DNA funcional':['Personas','Jornadas','Regras de negócio'],'Skill':['Quando usar','Entradas','Passos','Saídas','Limites'],
    'Personalidade':['Tom','Comportamentos','Limites','Critérios de qualidade'],'Regra':['Regra','Justificativa','Exceções'],
    'Manual':['Público','Pré-requisitos','Uso','Problemas comuns'],'Procedimento':['Gatilho','Passos','Verificação','Reversão'],
    'Arquitetura':['Contexto','Componentes','Fluxo','Riscos'],'API':['Endpoint','Autenticação','Requisição','Resposta','Erros'],
    'SQL':['Objetivo','Dialeto','Consulta','Parâmetros','Retorno esperado'],'Requisitos':['Problema','Requisitos funcionais','Não funcionais','Aceite'],
    'Plano técnico':['Objetivo','Etapas','Riscos','Critérios'],'QA':['Escopo','Casos','Evidências','Defeitos'],
    'Release':['Versão','Mudanças','Riscos','Reversão'],'Suporte':['Sintoma','Diagnóstico','Solução','Escalonamento']}
CLASSES=['Público interno','Interno','Restrito','Confidencial']
TAG=r'[\w-]{1,24}'


def template(kind):
    head=f'---\ntipo: {kind}\nresponsavel: \nrevisao: 1\n---\n# {kind}\n\n'
    return head+''.join(f'## {x}\n\n' for x in SECTIONS.get(kind,['Objetivo','Evidências']))
SLUG=r'[a-z][a-z0-9-]{1,39}'
FILE=r'[a-zA-Z0-9_-]{1,40}\.(?:txt|png|pdf)'
LINK=r'\[([^\]\n]*)\]\(([^)\n]*)\)'
CODIGO=r'(?ms)^ {0,3}(```|~~~).*?^ {0,3}\1[^\n]*$|`[^`\n]+`'
# Uma imagem colada cabe reduzida; a soma ainda sai em um pacote ZIP com o texto.
FILE_MAX=60000
TOTAL_MAX=165000


class Draft(BaseModel,extra='forbid',strict=True):
    slug:str=Field(pattern='^'+SLUG+'$')
    folder:str=Field(pattern=r'^[\w -]{1,45}$')
    title:str=Field(min_length=2,max_length=80)
    kind:str
    priority:int=Field(ge=1,le=5)
    markdown:str=Field(min_length=1,max_length=16000)
    files:dict[str,str]=Field(default_factory=dict,max_length=4)
    tags:list[str]=Field(default_factory=list,max_length=8)
    rag:dict=Field(default_factory=dict)


def rows(c):
    return [x['info'] for x in c.execute('SELECT info FROM admin_log WHERE area=%s ORDER BY seq',(AREA,))]


def records(c):
    return {x['id']:x for x in rows(c) if 'comment' not in x}


def comments(c,doc):
    return [x for x in rows(c) if x.get('comment') and x['doc']==doc]


def published(c):
    return {x['slug']:x for x in records(c).values() if x['status']=='Publicado'}


def pins(c,project,person):
    if not access.extras(project):return []
    return [dict(id=x['id'],slug=x['slug'],revision=x['revision'],hash=x['hash'])
            for x in sorted(published(c).values(),key=lambda x:(x.get('rag',{}).get('mandatory',False),x['priority']),reverse=True)]


def validate(d,available):
    require(d.kind in KINDS and d.title.strip() and d.markdown.strip(),422)
    require(all(re.fullmatch(TAG,t) for t in d.tags),422,'Etiqueta inválida')
    r=d.rag
    require(set(r)<={'base','agents','sectors','mandatory','classification','category'},422,'Campo RAG desconhecido')
    require(type(r.get('base',''))is str and len(r.get('base',''))<=40 and type(r.get('mandatory',False)) is bool,422)
    require(all(type(r.get(k,[])) is list and len(r.get(k,[]))<=10 and all(type(x) is str and len(x)<=60 for x in r.get(k,[])) for k in ('agents','sectors')),422)
    require(r.get('classification','Interno') in CLASSES,422,'Classificação inválida')
    for name,value in d.files.items():
        require(re.fullmatch(FILE,name) and len(base64.b64decode(value,validate=True))<=FILE_MAX,422,f'Cada anexo pode ter até {FILE_MAX//1000} KB')
    require(sum(len(v) for v in d.files.values())<=TOTAL_MAX,422,'Os anexos passam de 120 KB somados')
    # Código é texto: colchete e parêntese dentro dele não formam link.
    corpo=re.sub(CODIGO,'',d.markdown);links=[]
    for m in re.finditer(LINK,corpo):
        link=m.group(2)
        image=m.start()>0 and corpo[m.start()-1]=='!'
        if not image and (re.fullmatch(r'#[\w-]{1,60}',link) or re.fullmatch(r'(?:https?://|mailto:)[^\s<>"]{3,300}',link)):continue
        require(not link.startswith(('http:','https:','//','data:','javascript:')),422,'Recurso externo recusado: imagens só de anexos')
        if link.startswith('anexos/'):
            require(link[7:] in d.files,422,'Anexo ausente')
        else:
            link=link.split('#')[0]
            require(link.endswith('.md') and link[:-3] in available and link[:-3]!=d.slug,422,'Referência indisponível')
            links.append(link[:-3])
    require('](' not in re.sub(LINK,'',corpo),422,'Link incompleto')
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


def rag_title(x):
    return 'md:'+x['slug']


def index(c,org,project,x):
    """Só a versão publicada entra no índice oficial; substitui a anterior do mesmo documento."""
    import rag81,saberes
    base=x.get('rag',{}).get('base');states=rag81.states(c,org,project);out=[]
    require(not base or base in states,409,'A base escolhida não existe mais')
    # A base escolhida no documento e as que o incluíram depois recebem a mesma versão.
    for s in states.values():
        if s['alias']!=base and rag_title(x) not in s['docs']:continue
        out.append(saberes.into(s,x));rag81.store(c,org,project,s)
    # O job roda em nome do dono da base (quem a gerencia); a aprovação do revisor só libera o conteúdo.
    return dict(out[0],outros=out[1:]) if out else None


def unindex(s,title):
    s['docs'].pop(title,None)
    for gen in (s.get('generation') or {},s.get('previous') or {}):gen.get('items',{}).pop(title,None)


def purge(c,org,project,x):
    import rag81
    for s in rag81.states(c,org,project).values():
        if rag_title(x) in s['docs']:
            unindex(s,rag_title(x))
            rag81.store(c,org,project,s)


def leave(c,org,project,x):
    """A versão nova escolheu outra base: a escolhida antes deixa de ter o documento. As que o incluíram por conta própria continuam."""
    import rag81
    s=rag81.states(c,org,project).get(x.get('rag',{}).get('base') or '')
    if s and rag_title(x) in s['docs']:
        unindex(s,rag_title(x))
        rag81.store(c,org,project,s)


def fragments(c,org,project,x):
    import rag81
    base=x.get('rag',{}).get('base')
    s=rag81.states(c,org,project).get(base) if base else None
    if not s:return dict(indexed=False,parts=[])
    d=s['docs'].get(rag_title(x))
    stored=(s.get('generation') or {}).get('items',{}).get(rag_title(x))
    ok=bool(d and stored and stored['hash']==d['hash'] and d['version']==x['revision'])
    return dict(indexed=ok,alias=base,version=d and d['version'],status=s.get('job',{}).get('status'),
                parts=[dict(section=p['section'],text=p['text'][:400]) for p in (stored or {}).get('parts',[])][:20])


def bases(c,org,project):
    import rag81
    try:return [dict(alias=k,name=v['name'],agent=v['agent'],active=v['active']) for k,v in rag81.states(c,org,project).items()]
    except Exception:return []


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
        notes=[x for x in rows(c) if x.get('comment')]
        top={}
        for x in docs.values():top[x['slug']]=max(top.get(x['slug'],0),x['revision'])
        return dict(role=role,person=actor,project=project,version=version,kinds=KINDS,classes=CLASSES,activities=activities,
            templates={k:template(k) for k in KINDS},bases=bases(c,org,project),
            records=[{k:v for k,v in x.items() if k not in ('files','markdown')}|dict(comments=sum(n['doc']==x['id'] for n in notes),atual=x['revision']==top[x['slug']]) for x in docs.values()],
            audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30',(AREA,)).fetchall())
    if op=='find':
        q=str(d.get('q',''))[:80].casefold()
        require(len(q)>=2,422)
        found=[]
        for x in docs.values():
            if x['critical']:continue
            text=x['markdown'].casefold()
            hay=' '.join([x['title'],x['slug'],x['folder'],' '.join(x.get('tags',[]))]).casefold()
            if q in text or q in hay:
                k=text.find(q)
                found.append(dict(id=x['id'],slug=x['slug'],title=x['title'],revision=x['revision'],status=x['status'],
                    snippet=x['markdown'][max(0,k-40):k+80] if k>=0 else x['title']))
        return dict(found=found[:30])
    if op in ('comments','fragments','export-html','export-pdf','rag-test'):
        x=docs.get(d.get('id'))
        require(x and not x['critical'],404)
        if op=='comments':return dict(comments=comments(c,x['id']))
        if op=='fragments':return fragments(c,org,project,x)
        if op=='rag-test':
            import rag81
            s=rag81.states(c,org,project).get(x.get('rag',{}).get('base',''))
            require(s and x['status']=='Publicado',409,'Documento fora do índice oficial')
            r=rag81.search(c,org,project,actor,s,dict(agent='' if s['owner']==actor or rag81.secrecy(s)!='Restrita' else s['agent'],question=str(d.get('question',''))[:300]))
            return dict(r,cited=[h for h in r['hits'] if h['source']==rag_title(x)])
        access.check(c,project,actor,'Exportar')
        require(x['status']=='Publicado',409,'Exportação somente da versão publicada')
        portable.safe(x['markdown']+' '+x['title'])
        if op=='export-html':return dict(name=x['slug']+'.html',title=x['title'],markdown=x['markdown'],files=x['files'])
        import library83
        corpo=md84.plain(x['markdown']) or [x['title']]
        # O serviço aceita 80 parágrafos: o corte aparece no próprio arquivo, nunca em silêncio.
        if len(corpo)>80:corpo=corpo[:79]+[f'Este PDF traz os primeiros 79 de {len(corpo)} parágrafos. Exporte em HTML para ter o documento inteiro.']
        r=library83.call(dict(format='REPORT_PDF',title=x['title'][:80],lines=corpo))
        return dict(name=x['slug']+'.pdf',pdf=r['content'],hash=r['hash'])
    # Rascunho com versão-base usa a concorrência por documento (mensagem explícita); o resto, a versão do módulo.
    # Ler, comparar, exportar e comentar não disputam nada com quem gravou outro documento.
    if op not in ('open','compare','export','export-folder','comment') and not (op=='draft' and 'base' in d):require(cmd.expected==version,409,'Módulo alterado por outra pessoa: atualize antes de continuar')
    if op in ('draft','import','import-md'):
        access.check(c,project,actor,'Editar')
        require(role=='autor',403,'Somente a autoria do projeto cria rascunhos editoriais')
        if op=='import':batch=unpack(d['zip'])
        elif op=='import-md':
            items=d.get('items')
            require(type(items) is list and 1<=len(items)<=8,422,'Lote de 1 a 8 arquivos .md')
            batch=[Draft(slug=re.sub(r'[^a-z0-9-]','-',str(i['name']).lower().removesuffix('.md'))[:40].strip('-'),folder=str(d.get('folder') or 'Importados'),
                         title=str(i['name'])[:80],kind='Manual',priority=3,markdown=str(i['markdown'])) for i in items]
        else:batch=[Draft.model_validate(d['document'])]
        for draft in batch:
            previous=[x for x in docs.values() if x['slug']==draft.slug]
            if 'base' in d and op=='draft':
                latest=max([x['revision'] for x in previous],default=0)
                if d['base']!=latest:
                    who=next(x['owner'] for x in previous if x['revision']==latest) if latest else ''
                    require(False,409,f'Edição concorrente: v{latest} de {who} é mais nova que a v{d["base"]} aberta. Compare e reaplique.')
            links=validate(draft,set(active)|{item.slug for item in batch})
            if draft.rag.get('base'):
                own=next((b for b in bases(c,org,project) if b['alias']==draft.rag['base']),None)
                import rag81
                require(own and rag81.states(c,org,project)[own['alias']]['owner']==actor,403,'Base RAG fora da sua gestão')
            revision=len(previous)+1
            info=draft.model_dump()
            external=op!='draft' or d.get('external') is True or any(x['external'] for x in previous)
            row=dict(**info,id=digest([str(org),draft.slug,revision]),owner=actor,scope=project,created=time.strftime('%Y-%m-%dT%H:%M:%S%z'),
                     revision=revision,links=links,status='Revisão',critical=False,external=external,hash=digest(info))
            if d.get('restored') and op=='draft':row['restored']=int(d['restored'])
            log(c,org,actor,AREA,'draft' if op=='import-md' else op,row)
        return dict(id=row['id'],count=len(batch),revision=row['revision'])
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
    if op=='export-folder':
        access.check(c,project,actor,'Exportar')
        roots=[y for y in active.values() if y['folder']==x['folder']]
        require(roots,409,'A pasta não tem documento publicado')
        require(len(roots)<=8,413,f'A pasta tem {len(roots)} documentos publicados; a exportação aceita até 8 por vez. Exporte cada documento.')
        return dict(zip=archive(dict(roots[0],links=list({*roots[0]['links'],*[y['slug'] for y in roots[1:]]})),active),folder=x['folder'])
    if op=='comment':
        text=str(d.get('text','')).strip()
        require(1<=len(text)<=2000 and not x['critical'],422)
        portable.safe(text)
        log(c,org,actor,AREA,'comment',dict(id=digest([x['id'],actor,text,time.time()]),comment=text,doc=x['id'],
            revision=x['revision'],author=actor,created=time.strftime('%Y-%m-%dT%H:%M:%S%z')))
        return dict(ok=True)
    require(role=='revisor' and actor!=x['owner'])
    access.check(c,project,actor,'Editar')
    job=None
    if op=='approve':
        require(x['status']=='Revisão' and all(k in active for k in x['links']),409)
        old=active.get(x['slug'])
        if old:
            require(x['revision']>old['revision'],409)
            log(c,org,actor,AREA,'archive',dict(old,status='Histórico'))
            if old.get('rag',{}).get('base')!=x.get('rag',{}).get('base'):leave(c,org,project,old)
        x.update(status='Publicado',reviewer=actor,published=time.strftime('%Y-%m-%dT%H:%M:%S%z'))
        job=index(c,org,project,x)
    elif op=='reindex':
        require(x['status']=='Publicado',409,'Só a versão publicada é indexada')
        job=index(c,org,project,x)
        require(job,409,'Documento sem base RAG')
        log(c,org,actor,AREA,'reindex',x)
        return dict(id=x['id'],**job)
    elif op=='archive':
        require(x['status']=='Publicado',409)
        x.update(status='Arquivado')
        purge(c,org,project,x)
    elif op=='revoke':
        require(x['status'] in ('Publicado','Histórico') and type(d['critical']) is bool,409)
        x.update(status='Revogado',critical=d['critical'])
        if x['slug'] in active and active[x['slug']]['id']==x['id']:purge(c,org,project,x)
    else:require(False,422)
    log(c,org,actor,AREA,op,x)
    return dict(id=x['id'],**(job or {}))
