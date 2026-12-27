"""Etapa 115 · catálogo compartilhado de recursos sobre o pacote ZIP assinado da Portabilidade.
O pacote leva definição, dependências e necessidades a mapear. Pessoa, identificador local, segredo, nível e permissão ficam na origem.
Ativar cria o recurso pelo módulo dono dele, com as permissões de quem ativa e as revisões que o módulo já exige."""
import base64,binascii,re,zipfile
import evo,portable,promotion,designer,units,library,skills,routing,roster,profiles83,prompt104,bi113,aval105,motor103
from fastapi import HTTPException
from pydantic import ValidationError
from catalog import digest,require

AREA='Catálogo de recursos';READS=('search','compare','preview','export','running');STAGE=115
# tipo do catálogo → tipo já existente no contrato do pacote. O contrato não muda: pacotes antigos continuam válidos.
KINDS={'Processo':'Fluxos','Modelo de fábrica':'Templates','Agente':'Agentes','Persona':'Perfis','Skill':'Skills','Ferramenta':'Ferramentas','Prompt':'Templates','Relatório':'Templates'}
LICENSES=['Uso interno (não exportar)','Uso interno entre organizações','MIT','Apache-2.0','BSD-3-Clause','CC-BY-4.0'];SECTORS=['Produto','Autoria','Engenharia','QA','Operações']
NODE=[k for k in designer.Node.model_fields if k not in ('owner','substitute')]
AGENT='name function shift capacity priority skills tool documents limits'.split()
# O que o cadastro ganhou depois. Pacote antigo, sem estes campos, continua valendo. Escolhas locais (persona, bases) não viajam.
MORE='intro duties instructions autonomy approvals'.split()
PROMPT=['text','variables','examples','model','compatible','format','retrieval'];PERSONA=[*profiles83.SCALARS,*profiles83.LISTS,'type','alias','competences']


# ---------- Leitura das origens ----------
def logged(x,area):return {r['i']['id']:r['i'] for r in x.c.execute("SELECT info->'item' i FROM admin_log WHERE area=%s AND info ? 'item' ORDER BY seq",(area,))}
def sources(x):
    P=profiles83.state(x.c,x.project)['profile'].values();V=x.items('versao',prompt104.AREA)
    return {'Processo':{k:r for k,r in logged(x,designer.AREA).items() if r['status'] in ('Publicado','Ativo') and 'done' not in r},
        'Modelo de fábrica':{n:dict(t,name=n) for n,t in units.packages().items()},
        'Agente':roster.roster(x.c,x.org,x.project),'Persona':{p['id']:p for p in P if p['state']=='Ativo'},
        'Skill':{k:r for k,r in logged(x,skills.AREA).items() if r['status'] in ('Aprovada','Ativa')},
        'Ferramenta':{k:r for k,r in library.items(x.c).items() if r['status']=='Publicado'},
        'Prompt':{k:dict(v,name=x.get('prompt',v['prompt'],prompt104.AREA)['name']) for k,v in V.items() if v['state']=='Aprovada' and not v['revoked']},
        'Relatório':{r['id']:dict(r,definition=x.get('versao',f"{r['id']}@{r['live']}",bi113.AREA)['definition']) for r in x.items('relatorio',bi113.AREA).values() if r['live']}}
def pull(x,kind,r):
    """Definição portátil: papéis no lugar de pessoas, dependências do catálogo ou conexões a mapear no lugar de identificadores."""
    jobs=evo.access.jobs(x.project);needs={};req={};known={v['source']:v for v in x.items('versao').values() if v.get('source') and v['state']=='Aprovada'};L=library.items(x.c);S=logged(x,skills.AREA);R=logged(x,routing.AREA)
    def role(p):j=jobs.get(p,'Produto');k='papel-'+slugify(j);needs[k]=dict(key=k,type='papel',label=j);return j
    def link(i,t):
        if not i:return ''
        v=known.get(i)
        if v:req[v['resource']]=v['number'];return 'dep:'+v['resource']
        o={'Ferramenta':L,'Skill':S,'Política':R}[t].get(i);require(o,409,f'{t} vinculada não existe mais');k='conexao-'+digest([t,o['name']])[:8];needs[k]=dict(key=k,type=t,label=o['name'][:60],tab=o.get('tab',''));return 'con:'+k
    if kind=='Processo':
        ref={n['id']:f'etapa-{i}' for i,n in enumerate(r['nodes'],1)};N=[]
        for n in r['nodes']:N.append({**{k:n[k] for k in NODE},'id':ref[n['id']],'after':[ref[a] for a in n['after']],'role':role(n['owner']),'substitute':role(n['substitute']) if n['substitute'] else '','skill':link(n['skill'],'Skill'),'tool':link(n['tool'],'Ferramenta'),'policy':link(n['policy'],'Política')})
        b=dict(nodes=N)
    elif kind=='Modelo de fábrica':b=dict(template=r['template'],steps=r['steps'])
    elif kind=='Agente':role(r['human']);b={**{k:r[k] for k in (*AGENT,*MORE)},'tool':link(r['tool'],'Ferramenta')}
    elif kind=='Persona':role(r['owner']);b={k:r.get(k) or ([] if k in profiles83.LISTS or k=='competences' else '') for k in PERSONA}
    elif kind=='Skill':
        b={**{k:r[k] for k in skills.Skill.model_fields if k!='name'},'tools':link(r['tools'],'Ferramenta'),'dependency':link(r['dependency'],'Skill'),'target':''}
        if r['scope']!='Organização':needs['alvo']=dict(key='alvo',type='alvo',label='Alvo em '+r['scope'])
    elif kind=='Ferramenta':b={**{k:r[k] for k in library.Draft.model_fields if k!='name'},'dependency':link(r['dependency'],'Ferramenta')}
    elif kind=='Prompt':b={k:r[k] for k in PROMPT};b['variables']=[dict(v,name=n) for n,v in r['variables'].items()];needs['suite']=dict(key='suite',type='suíte',label='Suíte de avaliação')
    else:b=dict(definition=r['definition'])
    return b,list(needs.values()),req


# ---------- Conferência estrita ----------
def slugify(t):
    import unicodedata
    return re.sub('[^a-z0-9]+','-',unicodedata.normalize('NFKD',t).encode('ascii','ignore').decode().lower()).strip('-')
def ident(project,kind,name):
    # Sublinhado, e não hífen: 'risk-a' e 'skill-conferir' parecem chave de serviço para os filtros de segredo.
    return (project.lower()+'_'+slugify(kind)[:9]+'_'+slugify(name))[:36].replace('-','_').strip('_')+'_'+digest([kind,name])[:4]
def strict(kind,name,b,needs,req):
    """Campo desconhecido é recusado. Assim nenhum comando, permissão ou pessoa entra escondido no pacote."""
    same=lambda have,want,where:require(isinstance(have,dict) and set(have)==set(want),422,f'{where}: campos não aceitos: '+', '.join(sorted(map(str,set(have)^set(want)))[:5]) if isinstance(have,dict) else f'{where}: formato inválido')
    keys=[]
    def link(v):require(v=='' or isinstance(v,str) and (v[:4]=='dep:' and v[4:] in req or v[:4]=='con:' and v[4:] in keys),422,'Vínculo sem dependência nem conexão declarada')
    try:
        require(kind in KINDS and isinstance(needs,list) and len(needs)<=40,422,'Tipo ou necessidades inválidos')
        for n in needs:
            same(n,('key','type','label','tab') if n.get('type') in ('Ferramenta','Skill','Política') else ('key','type','label'),'Necessidade');require(re.fullmatch('[a-z][a-z0-9-]{1,30}',n['key']) and n['type'] in ('papel','alvo','suíte','Ferramenta','Skill','Política') and isinstance(n['label'],str) and len(n['label'])<=80,422,'Necessidade inválida');require(n['type']!='papel' or n['label'] in SECTORS,422,'Papel desconhecido');keys.append(n['key'])
        require(len(set(keys))==len(keys),422,'Necessidade repetida')
        if kind=='Processo':
            same(b,('nodes',),kind);require(isinstance(b['nodes'],list) and 0<len(b['nodes'])<=32,422,'De 1 a 32 etapas')
            for n in b['nodes']:
                same(n,[*NODE,'role','substitute'],'Etapa');require(all(j=='' and i or 'papel-'+slugify(j) in keys for i,j in enumerate((n['role'],n['substitute']))),422,'Papel não declarado');require(n['kind'] in designer.TYPES,422,'Etapa desconhecida: '+str(n['kind'])[:40]);[link(n[k]) for k in ('skill','tool','policy')];designer.Node.model_validate({**{k:n[k] for k in NODE},'owner':'x','skill':'','tool':'','policy':''})
        elif kind=='Modelo de fábrica':same(b,('template','steps'),kind)
        elif kind=='Agente':same(b,AGENT+MORE if set(b)&set(MORE) else AGENT,kind);link(b['tool']);roster.Profile.model_validate(dict(b,human='x',tool=''))
        elif kind=='Persona':
            same(b,PERSONA,kind);require(all(isinstance(b[k],str) and len(b[k])<=(6000 if k=='instructions' else 400) for k in profiles83.SCALARS) and all(isinstance(b[k],list) and len(b[k])<=40 for k in profiles83.LISTS),422,'Persona inválida')
        elif kind=='Skill':same(b,[k for k in skills.Skill.model_fields if k!='name'],kind);link(b['tools']);link(b['dependency']);s=skills.Skill.model_validate({k:v for k,v in dict(b,name=name,target='x').items() if k not in ('tools','dependency')});skills.validate(dict(s.model_dump(),id='x',scope='Setor' if s.scope=='Organização' else s.scope),{},{},'')
        elif kind=='Ferramenta':same(b,[k for k in library.Draft.model_fields if k!='name'],kind);link(b['dependency']);d=library.Draft.model_validate(dict(b,name=name,dependency=''));require(d.adapter in library.OPTIONS.get(d.tab,()),422,'Adaptador fora da lista')
        elif kind=='Prompt':same(b,PROMPT,kind);require(isinstance(b['text'],str) and 10<=len(b['text'])<=12000,422,'Texto do prompt inválido');prompt104.variables(b['variables'],b['text'])
        else:same(b,('definition',),kind);require(bi113.clean(b['definition'])==b['definition'],422,'Definição de relatório inválida')
        portable.safe(name);portable.inspect_data(b,())
    except ValidationError as e:require(False,422,'Definição inválida: '+'; '.join('.'.join(map(str,i['loc'])) for i in e.errors()[:3]))
    evo.safe(b)
def seal(v):return digest({k:v[k] for k in ('tipo','name','purpose','license','body','needs','requires','minimum')})
def problems(x,v):
    """Compatibilidade com este destino, conferida na prévia e de novo na ativação."""
    b,k,out=v['body'],v['tipo'],[]
    if v['minimum']>STAGE:out.append(f"exige a versão {v['minimum']} do ForgeIA")
    if k=='Prompt':
        if b['model'] not in motor103.MODELS:out.append('modelo ausente: '+b['model'])
        if b['format'] not in prompt104.FORMATS:out.append('formato desconhecido')
    if k=='Persona' and b['autonomy'] and b['autonomy'] not in {l['name'] for l in profiles83.state(x.c,x.project)['level'].values()}:out.append('nível ausente: '+b['autonomy'])
    if k=='Agente' and b['function'] not in roster.SPECIALTIES:out.append('função ausente: '+b['function'])
    if k=='Modelo de fábrica' and digest(units.packages().get(b['template']))!=digest(dict(schema=1,template=b['template'],steps=b['steps'])):out.append('modelo diferente do instalado neste ForgeIA')
    return out


# ---------- Catálogo ----------
def vid(s,n):return f'{s}@{n}'
def versions(x,s):return sorted((v for v in x.items('versao').values() if v['resource']==s),key=lambda v:v['number'])
def newest(x,s):return next((v for v in reversed(versions(x,s)) if v['state']=='Aprovada'),None)
def publish(x):
    x.check('Editar');kind,_,i=x.text('source',120).partition('|');src=sources(x).get(kind,{}).get(i);require(src,404,'Origem indisponível ou ainda não aprovada no módulo dela');name=src['name'];b,needs,req=pull(x,kind,src);s=ident(x.project,kind,name)
    strict(kind,name,b,needs,req);v=dict(resource=s,tipo=kind,name=name,purpose=x.text('purpose',300,5),license=x.pick('license',LICENSES),body=b,needs=needs,requires=req,minimum=STAGE,origin=x.project,by=x.job,source=i,notes=x.text('notes',400,3),state='Em revisão');portable.safe(v['purpose']);portable.safe(v['notes'])
    v['hash']=seal(v);V=versions(x,s);require(not any(o['hash']==v['hash'] for o in V),409,'Nada mudou desde a versão publicada');n=max([o['number'] for o in V],default=0)+1;x.save('recurso',dict(id=s,name=name,type=kind,origin=x.project),'publicar recurso');x.save('versao',dict(v,id=vid(s,n),number=n),'publicar versão');return dict(recurso=s,versao=n,estado='Em revisão',mapear=[k['label'] for k in needs],dependencias=req)
def review(x):
    x.role('Engenharia','QA');v=x.get('versao',x.text('id',60));x.independent(v);require(v['state']=='Em revisão',409,'Versão já decidida');ok=x.pick('result',['aprovar','devolver'])=='aprovar';strict(v['tipo'],v['name'],v['body'],v['needs'],v['requires']);require(not ok or v['hash']==seal(v),409,'Conteúdo alterado');missing=[k for k,n in v['requires'].items() if (x.items('versao').get(vid(k,n)) or {}).get('state')!='Aprovada'];require(not ok or not missing,409,'Aprove antes as dependências: '+', '.join(missing));x.save('versao',dict(v,state='Aprovada' if ok else 'Devolvida',reviewer=x.actor,review=x.text('note',300,3)),'revisar versão')
def search(x):
    q=str(x.args.get('query') or '').strip().casefold();t=x.args.get('type') or '';out=[]
    for r in x.items('recurso').values():
        V=versions(x,r['id']);v=newest(x,r['id']) or V[-1]
        if (not t or r['type']==t) and all(w in ' '.join([v['name'],v['purpose'],v['tipo'],v['license'],v['origin']]).casefold() for w in q.split()):out.append(dict(recurso=r['id'],nome=v['name'],tipo=v['tipo'],versao=v['number'],situacao=v['state'],licenca=v['license'],origem=v['origin'],compativel='sim' if not problems(x,v) else '; '.join(problems(x,v)),depende=', '.join(vid(*k) for k in v['requires'].items()) or 'nada'))
    return dict(encontrados=out[:40] or 'Nenhum recurso com esse texto',total=len(out))
def delta(a,b):return [k for k in ('name','purpose','license','needs','requires') if a[k]!=b[k]]+['definição: '+k for k in sorted(set(a['body'])|set(b['body'])) if a['body'].get(k)!=b['body'].get(k)]
def compare(x):
    a,b=x.get('versao',x.text('from',60)),x.get('versao',x.text('to',60));require(a['resource']==b['resource'],422,'Compare versões do mesmo recurso');out=dict(mudou=delta(a,b) or 'nada',necessidades_novas=[n['label'] for n in b['needs'] if n not in a['needs']] or 'nenhuma')
    if a['tipo']=='Processo':A,B=[{n['id']:n for n in v['body']['nodes']} for v in (a,b)];out['etapas']=dict(entram=[B[k]['kind'] for k in B if k not in A],saem=[A[k]['kind'] for k in A if k not in B],mudam=[f"{B[k]['kind']}: "+', '.join(f for f in B[k] if A[k][f]!=B[k][f]) for k in B if k in A and A[k]!=B[k]])
    return out


# ---------- Pacote ----------
def oid(v):return 'obj-'+digest([v['tipo'],v['resource'],v['number']])[:24]
def export(x):
    x.check('Exportar');x.check('Estrutura');todo=x.many('items',limit=20);require(todo,422,'Escolha ao menos um recurso');roots=[];out={};V=x.items('versao')
    todo=[vid(k,newest(x,k)['number']) if '@' not in k and x.get('recurso',k) and newest(x,k) else k for k in todo];first=set(todo)
    while todo:
        k=todo.pop();v=V.get(k);require(v and v['state']=='Aprovada',409,k+': só versão aprovada e não revogada sai em pacote');require(v['license']!=LICENSES[0],403,v['name']+': a licença não permite exportar');require(v['hash']==seal(v),409,'Conteúdo alterado');o=oid(v)
        if k in first:roots.append(o)
        if o in out:continue
        deps=[vid(*d) for d in v['requires'].items()];require(all(d in V for d in deps),409,'Dependência ausente');todo+=deps
        out[o]=dict(id=o,type=KINDS[v['tipo']],label=v['name'],version=v['number'],sensitivity='Interna',requires=sorted(oid(V[d]) for d in deps),data=dict(catalogo=1,revogadas=[dict(versao=r['number'],motivo=r['reason']) for r in versions(x,v['resource']) if r['state']=='Revogada'],**{f:v[f] for f in ('resource','tipo','name','purpose','license','body','needs','requires','minimum','origin','by','notes')}))
    z=portable.package(out,x.project,sorted(set(roots)));return dict(name='catalogo-forgeia.zip',content=base64.b64encode(z).decode(),info=dict(recursos=[o['label'] for o in out.values()],bytes=len(z)))
FIELDS={'catalogo','revogadas','resource','tipo','name','purpose','license','body','needs','requires','minimum','origin','by','notes'}
def opened(x):
    p=x.args.get('package');require(isinstance(p,str) and 0<len(p)<=2_800_000,413,'Pacote ausente ou grande demais')
    try:items,m=promotion.archive(base64.b64decode(p,validate=True))
    except (ValueError,KeyError,TypeError,AttributeError,binascii.Error,zipfile.BadZipFile,RecursionError,RuntimeError,NotImplementedError):require(False,422,'Pacote recusado: formato inválido')
    out=[]
    for o in items.values():
        d=o['data'];require(d.get('catalogo')==1 and set(d)==FIELDS,422,'O pacote não é do catálogo');require(all(isinstance(d[k],str) and 0<len(d[k])<=400 for k in ('resource','tipo','name','purpose','license','origin','by','notes')) and isinstance(d['requires'],dict) and all(type(n) is int for n in d['requires'].values()) and type(d['minimum']) is int and isinstance(d['revogadas'],list),422,'Cabeçalho inválido')
        require(re.fullmatch('[a-z][a-z0-9_]{5,45}',d['resource']) and re.fullmatch('[A-Za-z]{2,40}',d['origin']) and d['resource'].startswith(d['origin'].lower()+'_') and d['tipo'] in KINDS and o['type']==KINDS[d['tipo']] and d['license'] in LICENSES[1:] and d['name']==o['label'],422,'Cabeçalho inválido')
        v={k:d[k] for k in FIELDS-{'catalogo','revogadas'}}|dict(number=o['version'],revoked=d['revogadas']);require(o['id']==oid(v) and sorted(oid(i['data']|dict(number=i['version'])) for i in items.values() if d['requires'].get(i['data'].get('resource'))==i['version'])==sorted(o['requires']) and len(o['requires'])==len(d['requires']),422,'Dependências não conferem')
        require(all(isinstance(r,dict) and set(r)=={'versao','motivo'} and type(r['versao']) is int and isinstance(r['motivo'],str) for r in v['revoked']),422,'Aviso de revogação inválido');strict(v['tipo'],v['name'],v['body'],v['needs'],v['requires']);v['hash']=seal(v);out.append(v)
    return out,m['origin']
def effect(x,v):
    old=x.items('versao').get(vid(v['resource'],v['number']))
    if old:return 'já existe, igual' if old['hash']==v['hash'] else 'conflito: mesma versão com outro conteúdo'
    if v['origin']==x.project:return 'conflito: declara autoria deste projeto e não existe aqui'
    return 'nova versão em revisão' if v['resource'] in x.items('recurso') else 'criar em revisão'
def preview(x):
    V,o=opened(x);return dict(origem=f"{o['project']} · {o['environment']}",itens=[dict(nome=v['name'],tipo=v['tipo'],versao=v['number'],licenca=v['license'],efeito=effect(x,v),mapear=', '.join(n['label'] for n in v['needs']) or 'nada',depende=', '.join(v['requires']) or 'nada',compativel='; '.join(problems(x,v)) or 'sim') for v in V],entra=['definições em revisão'],nao_entra=['pessoas','permissões','segredos','ativação'])
def load(x):
    x.check('Gerenciar modelo');V,o=opened(x);E={v['resource']:effect(x,v) for v in V};bad=[k+': '+e for k,e in E.items() if e.startswith('conflito')];require(not bad,409,'; '.join(bad));made=[];alert=[]
    for v in V:
        for r in v.pop('revoked'):
            h=x.items('versao').get(vid(v['resource'],r['versao']))
            if h and h['state']=='Aprovada':x.save('versao',dict(h,state='Revogada',reason='Na origem: '+r['motivo'][:300]),'revogação avisada pela origem');alert.append(h['id'])
        if E[v['resource']].startswith('já'):continue
        x.save('recurso',dict(id=v['resource'],name=v['name'],type=v['tipo'],origin=v['origin']),'importar recurso');x.save('versao',dict(v,id=vid(v['resource'],v['number']),state='Em revisão',package=dict(project=o['project'],env=o['environment'])),'importar versão');made.append(vid(v['resource'],v['number']))
    return dict(em_revisao=made or 'nada novo',revogadas_na_origem=alert or 'nenhuma',ativacoes_a_rever=[i['id'] for i in x.items('instalacao').values() if i['state']=='Ativa' and vid(i['resource'],i['version']) in alert] or 'nenhuma')


# ---------- Ativação ----------
def choices(x,n):
    if n['type']=='papel':return [p for p,j in evo.access.jobs(x.project).items() if j==n['label']]
    if n['type']=='suíte':return [dict(id=k,name=s['name']) for k,s in x.items('suite',aval105.AREA).items()]
    R=library.items(x.c) if n['type']=='Ferramenta' else logged(x,skills.AREA if n['type']=='Skill' else routing.AREA)
    return [dict(id=k,name=r['name']) for k,r in R.items() if (n['type']!='Ferramenta' or r['status']=='Publicado' and r['tab']==n['tab']) and (n['type']!='Skill' or r['status']=='Ativa')]
def binds(x,v):
    out={}
    for n in v['needs']:
        b=x.args.get('map_'+n['key']);require(isinstance(b,str) and b.strip(),409,'Mapeie: '+n['label']);b=b.strip()
        if n['type']=='alvo':require(len(b)<=80,422)
        else:require(b in [c['id'] if isinstance(c,dict) else c for c in choices(x,n)],409,f"{n['label']}: escolha um item disponível neste projeto")
        out[n['key']]=b
    return out
def current(x,s):return next((i for i in x.items('instalacao').values() if i['resource']==s and i['state']=='Ativa'),None)
def make(x,v,B,scope,prev):
    """Cada tipo nasce no módulo dono, pela operação que uma pessoa usaria. Nada é promovido nem aprovado aqui."""
    b,k,go=v['body'],v['tipo'],lambda a,op,**d:evo.delegate(x,a,op,d);res=lambda t:'' if not t else current(x,t[4:])['ref'] if t[:4]=='dep:' else B[t[4:]];who=lambda j:B['papel-'+slugify(j)] if j else ''
    if k=='Processo':
        N=[{**{f:n[f] for f in NODE},'owner':who(n['role']),'substitute':who(n['substitute']),**{f:res(n[f]) for f in ('skill','tool','policy')}} for n in b['nodes']];r=go(designer.AREA,'simulate',name=v['name'],nodes=N);go(designer.AREA,'publish',id=r['id']);go(designer.AREA,'activate',id=r['id']);return r['id'],'ativo para novas execuções'
    if k=='Modelo de fábrica':
        import json
        raw=json.dumps(dict(schema=1,template=b['template'],steps=b['steps']),ensure_ascii=False);t=go(units.AREA,'preview',json=raw)['token'];return go(units.AREA,'import',json=raw,token=t)['id'],'unidade criada'
    if k=='Agente':
        return go(roster.AREA,'create',**dict(b,name=v['name'],human=next(B[m['key']] for m in v['needs'] if m['type']=='papel'),tool=res(b['tool']),**roster.home(x.c,x.org,x.project)))['id'],'rascunho, nível Executor: complete e ative em Pessoas e agentes'
    if k=='Persona':
        d=dict(b,name=v['name'],owner=next(B[m['key']] for m in v['needs'] if m['type']=='papel'),parents=[]);P=profiles83.state(x.c,x.project)['profile'];old=P.get(prev or '')
        if old and old['state']!='Arquivado':go(profiles83.AREA,'edit',**dict(d,id=old['id'],version=old['version'],alias=old['alias'],name=old['name']));return old['id'],'perfil atualizado, situação '+old['state']
        return go(profiles83.AREA,'import',format='forgeia-perfis-83',profiles=[d])['ids'][0],'rascunho em Personalidades'
    if k=='Skill':return go(skills.AREA,'draft',**{f:res(b[f]) for f in ('tools','dependency') if b[f]},**dict({f:t for f,t in b.items() if f not in ('tools','dependency')},name=v['name'],scope='Setor' if scope!='Projeto' else b['scope'],target=scope if scope!='Projeto' else x.project if b['scope']=='Organização' else B['alvo']))['id'],'rascunho em Skills: revise e ative lá'
    if k=='Ferramenta':return go(library.AREA,'draft',**dict(b,name=v['name'],dependency=res(b['dependency'])))['id'],'rascunho na Biblioteca: valide, revise e publique lá'
    if k=='Prompt':
        p=x.items('versao',prompt104.AREA).get(prev or '');pid=p['prompt'] if p else None
        if not pid:
            have={q['name'] for q in x.items('prompt',prompt104.AREA).values()};n=v['name'][:50];n=n if n not in have else n+' '+evo.new()[:4];pid=go(prompt104.AREA,'prompt',name=n,scope='Projeto',purpose=v['purpose'],suite=B['suite'])['id']
        return go(prompt104.AREA,'version',id=pid,**{**{f:b[f] for f in PROMPT if f!='retrieval'},**b['retrieval']})['id'],'versão em revisão em Engenharia de prompts'
    r=prev and x.items('relatorio',bi113.AREA).get(prev.split('@')[0]);q=go(bi113.AREA,'save_report',definition=b['definition'],**(dict(id=r['id']) if r else {}));return f"{q['id']}@{q['versao']}",'rascunho em Relatórios e painéis'
def status(x,ref,to):
    r=logged(x,designer.AREA)[ref];require(r['hash']==digest(r['nodes']),409,'Processo alterado fora do catálogo');x.log(x.c,x.org,x.actor,designer.AREA,'catalogo',dict(item=dict(r,status=to)))
def off(x,k,ref):
    """Impede novo uso. Execuções abertas têm cópia própria das etapas e seguem até o fim."""
    go=lambda a,op,**d:evo.delegate(x,a,op,d)
    if k=='Processo':status(x,ref,'Arquivado')
    elif k=='Modelo de fábrica':go(units.AREA,'undo',id=ref)
    elif k=='Agente':
        if roster.roster(x.c,x.org,x.project)[ref]['status']!='Inativo':go(roster.AREA,'disable',id=ref)
    elif k=='Persona':go(profiles83.AREA,'inactivate',id=ref)
    elif k=='Skill':
        if logged(x,skills.AREA)[ref]['status']=='Ativa':go(skills.AREA,'disable',id=ref)
    elif k=='Ferramenta':
        if library.items(x.c)[ref]['status']!='Revogado':go(library.AREA,'revoke',id=ref)
    elif k=='Prompt':
        if not x.get('versao',ref,prompt104.AREA)['revoked']:go(prompt104.AREA,'revoke',id=ref,note='Retirado pelo catálogo')
    else:
        r=x.get('relatorio',ref.split('@')[0],bi113.AREA)
        if str(r['live'])==ref.split('@')[1]:x.save('relatorio',dict(r,live=0),'retirar pelo catálogo',bi113.AREA)
def back(x,k,now_,old,v,B,scope):
    """Volta à referência anterior. Quando o módulo não permite reativar, recria pela definição da versão antiga."""
    go=lambda a,op,**d:evo.delegate(x,a,op,d)
    if k=='Processo':status(x,now_,'Arquivado');status(x,old,'Ativo');return old,'ativo para novas execuções'
    if k=='Prompt':
        for c in list(x.items('canal',prompt104.AREA).values()):
            if c['version']==now_:go(prompt104.AREA,'rollback',id=c['id'],note='Reversão pelo catálogo')
        return old,'versão anterior de volta aos ambientes que usavam a nova'
    if k=='Relatório':
        r=x.get('relatorio',old.split('@')[0],bi113.AREA)
        if str(r['live'])==now_.split('@')[1] and r['past']:go(bi113.AREA,'rollback',id=r['id'])
        return old,'versão publicada anterior'
    if k=='Persona':return make(x,v,B,scope,now_)
    off(x,k,now_)
    if k=='Agente' or k=='Skill' and logged(x,skills.AREA)[old]['status']=='Ativa' or k=='Ferramenta' and library.items(x.c)[old]['status']=='Publicado':return old,'referência anterior mantida'
    return make(x,v,B,scope,None)
def refs(i):return [i['ref'],*(h['ref'] for h in i['history'])]
def usable(x,i):
    want=dict(Skill='Ativa',Ferramenta='Publicado').get(i['type']);R=want and (logged(x,skills.AREA) if i['type']=='Skill' else library.items(x.c));require(not want or R[i['ref']]['status']==want,409,f"{i['name']}: conclua a aprovação no módulo {i['type']} antes de usar")
def activate(x):
    """Primeira ativação ou atualização. O mapeamento é escolhido no destino, sem herdar nada da origem."""
    x.check('Gerenciar modelo');v=x.get('versao',x.text('id',60));require(v['state']=='Aprovada',409,'A versão precisa de aprovação neste projeto');require(v['hash']==seal(v),409,'Conteúdo alterado');scope=x.pick('scope',['Projeto',*SECTORS],'Projeto');k=v['tipo'];require(scope=='Projeto' or k in ('Processo','Skill'),422,'Ativação por setor vale para processo e skill; os demais seguem o controle do próprio módulo')
    bad=problems(x,v);require(not bad,409,'Incompatível: '+'; '.join(bad))
    for d,n in v['requires'].items():i=current(x,d);require(i and i['version']>=n,409,f'Ative antes a dependência {vid(d,n)}');usable(x,i)
    key=v['resource']+':'+slugify(scope);i=x.items('instalacao').get(key);live=i if i and i['state']=='Ativa' else None;B=binds(x,v);require(not live or live['version']!=v['number'] or live['binds']!=B,409,'Esta versão já está ativa neste escopo')
    if live and k=='Modelo de fábrica':off(x,k,live['ref'])
    ref,text=make(x,v,B,scope,live and live['ref'])
    if live and k=='Processo':status(x,live['ref'],'Arquivado')
    H=[*live['history'],dict(version=live['version'],ref=live['ref'],binds=live['binds'])][-10:] if live else [];i=x.save('instalacao',dict(id=key,resource=v['resource'],type=k,name=v['name'],scope=scope,version=v['number'],ref=ref,binds=B,history=H,state='Ativa',effect=text),'atualizar' if live else 'ativar');return dict(ativacao=key,versao=v['number'],situacao=text,execucoes_em_curso=len(runs(x,i)) if k=='Processo' else 0)
def step_back(x,i,why):
    P=[n for n,h in enumerate(i['history']) if x.get('versao',vid(i['resource'],h['version']))['state']=='Aprovada'];require(P,409,'Não há versão anterior utilizável');n=P[-1];h=i['history'][n];v=x.get('versao',vid(i['resource'],h['version']));ref,text=back(x,i['type'],i['ref'],h['ref'],v,h['binds'],i['scope'])
    i=x.save('instalacao',dict(i,version=h['version'],ref=ref,binds=h['binds'],history=i['history'][:n],retired=[*i.get('retired',[]),i['ref']][-10:],effect=text,reason=why),'voltar versão');return dict(versao=h['version'],situacao=text)
def rollback(x):x.check('Gerenciar modelo');i=x.get('instalacao',x.text('id',80));require(i['state']=='Ativa',409,'Ativação encerrada');n=len(runs(x,i));return dict(step_back(x,i,x.text('note',300,3)),execucoes_em_curso=n)
def runs(x,i):R={*refs(i),*i.get('retired',[])};return [r for r in logged(x,designer.AREA).values() if r.get('template') in R and r['status']=='Aberta']
def users(x,s):return [i['id'] for i in x.items('instalacao').values() if i['state']=='Ativa' and s in x.get('versao',vid(i['resource'],i['version']))['requires']]
def retire(x):x.check('Gerenciar modelo');i=x.get('instalacao',x.text('id',80));require(i['state']=='Ativa',409,'Ativação encerrada');U=users(x,i['resource']);require(not U,409,'Retire antes quem depende dela: '+', '.join(U));off(x,i['type'],i['ref']);x.save('instalacao',dict(i,state='Retirada',reason=x.text('note',300,3)),'retirar');return dict(execucoes_em_curso=len(runs(x,i)))
def revoke(x):
    """Revogação alcança as ativações: volta à versão anterior utilizável ou retira. Execuções abertas são listadas, não apagadas."""
    x.check('Gerenciar modelo');v=x.get('versao',x.text('id',60));require(v['state'] in ('Aprovada','Revogada'),409,'Só versão aprovada');why=x.text('note',300,5);portable.safe(why);x.save('versao',dict(v,state='Revogada',reason=v.get('reason') or why),'revogar versão');out=[];left=0
    for i in list(x.items('instalacao').values()):
        if i['resource']!=v['resource'] or i['version']!=v['number'] or i['state']!='Ativa':continue
        left+=len(runs(x,i))
        try:r=step_back(x,i,why);out.append(f"{i['id']}: voltou para a versão {r['versao']}")
        except HTTPException as e:
            if 'utilizável' not in str(e.detail):raise
            off(x,i['type'],i['ref']);x.save('instalacao',dict(i,state='Retirada',reason=why),'retirar versão revogada');out.append(i['id']+': retirada')
    return dict(ativacoes=out or 'nenhuma',execucoes_em_curso=left,dependentes=users(x,v['resource']) or 'nenhum')
def running(x):i=x.get('instalacao',x.text('id',80));return dict(execucoes=[dict(entrega=r['delivery'][:80],etapa=', '.join(n['kind'] for n in designer.ready(r)),versao=next((str(h['version']) for h in [dict(version=i['version'],ref=i['ref']),*i['history']] if h['ref']==r['template']),'retirada')) for r in runs(x,i)] or 'Nenhuma execução aberta')
def may_start(c,project,actor,template):
    """Chamada pelo Designer: processo ativado para um setor só começa por pessoa desse setor."""
    r=c.execute("SELECT DISTINCT ON (info->>'id') info FROM admin_log WHERE area=%s AND info->>'kind'='instalacao' AND info->>'project'=%s AND info->>'env'=%s ORDER BY info->>'id',seq DESC",(AREA,project,evo.ENV)).fetchall();i=next((q['info'] for q in r if q['info']['ref']==template),None)
    require(not i or i['scope'] in ('Projeto',evo.access.jobs(project)[actor]),403,'Processo ativado só para o setor '+(i or {}).get('scope',''))


# ---------- Tela ----------
def need_field(x,n):
    F=evo.field;o=[] if n['type']=='alvo' else choices(x,n);first=(o[0]['id'] if isinstance(o[0],dict) else o[0]) if o else '';return F('map_'+n['key'],{'papel':'Pessoa para ','alvo':'','suíte':''}.get(n['type'],n['type']+' para ')+n['label'],'text',None if n['type']=='alvo' else o,first)
def view(x):
    F=evo.field;f=evo.form;src=sources(x);boss=x.can('Gerenciar modelo');R=list(x.items('recurso').values());I=[i for i in x.items('instalacao').values()];cards=[]
    for r in reversed(R[-500:]):
        V=versions(x,r['id']);v=V[-1];ok=newest(x,r['id']);A=[i for i in I if i['resource']==r['id'] and i['state']=='Ativa'];forms=[]
        if v['state']=='Em revisão' and v['author']!=x.actor and x.job in ('Engenharia','QA'):forms.append(f('review',f"Revisar versão {v['number']}",F('result','Decisão','text',['aprovar','devolver'],'aprovar'),F('note','Observação'),extra=dict(id=v['id'])))
        if ok and boss and not problems(x,ok):forms.append(f('activate',f"Ativar versão {ok['number']}",*([F('scope','Escopo','text',['Projeto',*SECTORS],A[0]['scope'] if A else 'Projeto')] if ok['tipo'] in ('Processo','Skill') else []),*[need_field(x,n) for n in ok['needs']],extra=dict(id=ok['id']),confirm=True))
        if len(V)>1:forms.append(f('compare','Comparar versões',F('from','De','text',[o['id'] for o in V],V[-2]['id']),F('to','Para','text',[o['id'] for o in V],V[-1]['id'])))
        if ok and boss:forms.append(f('revoke',f"Revogar versão {ok['number']}",F('note','Motivo'),extra=dict(id=ok['id']),confirm=True))
        cards.append(evo.card(v['name'],v['purpose'],f"{v['tipo']} · {v['license']} · de {v['origin']}, por {v['by']}",'Depende de '+', '.join(f"{(x.items('recurso').get(k) or dict(name=k))['name']} v{n}" for k,n in v['requires'].items()) if v['requires'] else '','A mapear: '+', '.join(n['label'] for n in v['needs']) if v['needs'] else '','Incompatível: '+'; '.join(problems(x,v)) if problems(x,v) else '','Ativo em '+', '.join(f"{i['scope']} (versão {i['version']})" for i in A) if A else '',badge=f"v{v['number']} · {v['state']}",forms=forms,table=evo.table(['Versão','Situação','Mudança'],[[o['number'],o['state'],o.get('reason') or o['notes']] for o in V[-4:]])))
    live=[evo.card(i['name'],f"{i['type']} · versão {i['version']} · {i['scope']}",i['effect'],f"{len(q)} execução(ões) em curso" if i['type']=='Processo' and (q:=runs(x,i)) else '','Versão revogada: atualize ou volte' if x.get('versao',vid(i['resource'],i['version']))['state']=='Revogada' else '',badge=i['state'],actions=[evo.action('running','Ver execuções',id=i['id'])] if i['type']=='Processo' else [],forms=[f('rollback','Voltar versão',F('note','Motivo'),extra=dict(id=i['id']),confirm=True)]*(boss and bool(i['history']) and i['state']=='Ativa')+[f('retire','Retirar',F('note','Motivo'),extra=dict(id=i['id']),confirm=True)]*(boss and i['state']=='Ativa')) for i in reversed(I[-500:])]
    out=[r for r in R if newest(x,r['id']) and newest(x,r['id'])['license']!=LICENSES[0]]
    return dict(title=AREA,intro='Recursos revisados para reutilizar neste projeto ou levar a outra organização em pacote assinado. Pessoas, permissões e segredos não viajam.',sections=[
        evo.section('Procurar',forms=[f('search','Buscar recurso',F('query','Texto',optional=True),F('type','Tipo','text',list(KINDS),optional=True))]),
        evo.section(f'Recursos · {len(R)}','Mostrando os 30 mais recentes. Use a busca para os demais.' if len(R)>30 else '',cards=cards),evo.section(f"Ativações · {sum(i['state']=='Ativa' for i in I)}",cards=live),
        evo.section('Publicar',forms=[f('publish','Publicar no catálogo',F('source','Recurso aprovado','text',[dict(id=f'{k}|{i}',name=f"{k} · {r['name']}") for k,S in src.items() for i,r in list(S.items())[-25:]]),F('purpose','Para que serve'),F('license','Licença','text',LICENSES,LICENSES[1]),F('notes','O que mudou'))]),
        evo.section('Pacote',forms=([f('export','Exportar pacote',F('items','Recursos','multi',[dict(id=r['id'],name=r['name']) for r in out[-30:]]))] if x.can('Estrutura') and out else [])+[f('preview','Prévia do pacote',F('package','Arquivo ZIP','file'))]+([f('import','Importar para revisão',F('package','Arquivo ZIP','file'),confirm=True)] if boss else []))])


OPS={k:globals()[k] for k in ('publish','review','search','compare','export','preview','activate','rollback','retire','revoke','running')}|{'import':load}
