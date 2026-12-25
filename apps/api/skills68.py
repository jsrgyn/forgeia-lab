"""Motor comum dos kits por área (etapas 68–77).

Skill executável = skill da etapa 57 com handler local determinístico, parâmetros e testes. A avaliação executa o
handler sobre cada entrada de teste e grava o resultado por versão; o envio para revisão exige avaliação aprovada da
mesma versão. Nenhum handler chama modelo, rede ou processo: o que exige execução vai ao serviço isolado tools67.

seed() prepara persona, skills, ferramentas e kit da área como rascunhos do autor; aprovação e ativação seguem o
fluxo da 57 por pessoas distintas. ensure_agent() cria um agente fictício exclusivo da área.
"""
import hashlib,importlib,json,time,uuid
from types import SimpleNamespace
from catalog import require,digest
import access,gateway61,kits57,roster

AREA='Avaliação de skills'
MODULES=['devkit68','design69','marketing70','social71','sales72','data73','finance74','ops75','legal76','ceo77']
HANDLERS={}


def handler(name,area,doc):
    def wrap(fn):
        HANDLERS[name]=dict(fn=fn,area=area,doc=doc)
        return fn
    return wrap


def load():
    for m in MODULES:
        try:importlib.import_module(m)
        except ModuleNotFoundError as e:
            if e.name!=m:raise


def matches(expect,output):
    """Esperado é subconjunto: chave igual, '~texto' contido, lista com '#n' tamanho n ou '<=n' número máximo."""
    if isinstance(expect,dict):
        return isinstance(output,dict) and all(k in output and matches(v,output[k]) for k,v in expect.items())
    if isinstance(expect,str) and expect.startswith('~'):return expect[1:].casefold() in json.dumps(output,ensure_ascii=False).casefold()
    if isinstance(expect,str) and expect.startswith('#'):return isinstance(output,(list,dict,str)) and len(output)==int(expect[1:])
    if isinstance(expect,str) and expect.startswith('<='):return isinstance(output,(int,float)) and output<=float(expect[2:])
    if isinstance(expect,str) and expect.startswith('>='):return isinstance(output,(int,float)) and output>=float(expect[2:])
    return expect==output


def run(name,inp,params=None):
    load()
    h=HANDLERS.get(name)
    require(h,422,'Handler inexistente: '+str(name))
    require(isinstance(inp,dict),422,'Entrada deve ser objeto')
    return h['fn'](inp,dict(params or {}))


def evaluate(skill):
    results=[]
    for t in skill.get('tests') or []:
        start=time.perf_counter()
        try:out=run(skill['handler'],t.get('input'),skill.get('params'));error=None
        except Exception as e:  # a avaliação registra a falha; não interrompe as demais
            out,error=None,getattr(e,'detail',type(e).__name__)
        results.append(dict(input=t.get('input'),expect=t.get('expect'),output=out,error=error,
                            passed=error is None and matches(t.get('expect'),out),ms=round((time.perf_counter()-start)*1000,2)))
    score=sum(x['passed'] for x in results)/len(results) if results else 0
    return dict(skill=skill['id'],name=skill['name'],version=skill['version'],handler=skill['handler'],
                params_sha256=hashlib.sha256(json.dumps(skill.get('params') or {},sort_keys=True).encode()).hexdigest(),
                score=score,passed=score==1,tests=len(results),results=results,
                ms=round(sum(x['ms'] for x in results),2))


def evaluations(c,project):
    rows=c.execute("SELECT info FROM admin_log WHERE area=%s AND info->>'project'=%s AND info->>'env'=%s ORDER BY seq",
                   (AREA,project,gateway61.ENV)).fetchall()
    return [x['info'] for x in rows]


def latest(c,project,skill_id,version):
    found=[x for x in evaluations(c,project) if x['skill']==skill_id and x['version']==version]
    return found[-1] if found else None


def record(c,org,project,actor,skill,log):
    access.check(c,project,actor,'Editar')
    require(skill.get('handler'),409,'Skill sem handler executável')
    ev=dict(evaluate(skill),id=str(uuid.uuid4()),project=project,env=gateway61.ENV,actor=actor,at=time.time())
    log(c,org,actor,AREA,'aprovada' if ev['passed'] else 'reprovada',ev)
    return ev


# --- Preparação de área -------------------------------------------------------------------------

def kit_state(c,project):
    s=kits57.state(c,project)
    s['project']=project
    return s


def by_name(s,kind,name,area=None):
    found=[x for x in s['items'][kind].values() if x['name']==name and x['status']!='Revogado' and (area is None or x.get('area')==area)]
    return found[-1] if found else None


def save(c,org,project,actor,kind,item,log):
    item=dict(item,kind=kind,env=kits57.ENV,project=project,actor=actor,at=time.time())
    log(c,org,actor,kits57.AREA,'create' if item['version']==1 else 'edit',item)
    return item


def upsert(c,org,project,actor,kind,data,log,extra=None):
    """Cria rascunho ou nova versão do autor quando o conteúdo mudou. Itens ativos iguais são mantidos."""
    s=kit_state(c,project)
    if kind=='persona' and data.get('human') in access.people.FUNCTIONS:data=dict(data,human=access.responsible(project,data['human'],actor))
    d=kits57.clean(kind,data,s)
    cur=by_name(s,kind,d['name'],d.get('area'))
    if cur and all(cur.get(k)==v for k,v in d.items()) and all(cur.get(k)==v for k,v in (extra or {}).items()):
        return cur
    if cur:
        new={k:v for k,v in cur.items() if k not in kits57.FIELDS[kind]}
        new.update(d,**(extra or {}),version=cur['version']+1,status='Rascunho',author=actor,approver=None,activator=None)
        return save(c,org,project,actor,kind,new,log)
    return save(c,org,project,actor,kind,dict(d,**(extra or {}),id=str(uuid.uuid4()),version=1,status='Rascunho',author=actor),log)


def seed(c,org,project,actor,area,persona,skills,tools,kit_name,log,verifier='não vazio'):
    access.check(c,project,actor,'Editar')
    require(gateway61.ENV=='simulation',403,'Kits por área só no perfil de simulação')
    p=upsert(c,org,project,actor,'persona',dict(persona,area=area),log)
    made_skills=[upsert(c,org,project,actor,'skill',dict(x,area=area),log) for x in skills]
    made_tools=[]
    for t in tools:
        t=dict(t)
        link=t.pop('link',None)
        made_tools.append(upsert(c,org,project,actor,'tool',t,log,extra=dict(link=link) if link else None))
    existing=[x for x in tools_from(c,project) if x.get('tech')]
    k=upsert(c,org,project,actor,'kit',dict(name=kit_name,area=area,verifier=verifier,skills=[x['id'] for x in made_skills],
             tools=[x['id'] for x in made_tools]+[x['id'] for x in existing if x.get('tech') in KIT_TECH.get(area,())]),log)
    return dict(persona=p['id'],skills=[x['id'] for x in made_skills],tools=[x['id'] for x in made_tools],kit=k['id'])


KIT_TECH={'Programação':('shell','bash','Git','SQL','Prompts','HTML5','Dockerfile','Compose'),'Design':('HTML5','CSS','SVG'),'Marketing':('HTML5',),'Social & Conteúdo':('Markdown',)}


def tools_from(c,project):
    return [x for x in kits57.state(c,project)['items']['tool'].values() if x['status']!='Revogado']


def ensure_agent(c,org,project,actor,name,function,human,log):
    """Agente fictício exclusivo da área: criar, validar e ativar pela etapa de Pessoas e agentes."""
    access.check(c,project,actor,'Estrutura')
    if human in access.people.FUNCTIONS:human=access.responsible(project,human,actor)
    records=roster.roster(c,org,project)
    found=next((k for k,v in records.items() if v['name']==name),None)
    version=c.execute("SELECT coalesce(max(seq),0) n FROM admin_log").fetchone()['n']
    if not found:
        roster.manage(c,org,project,actor,SimpleNamespace(op='create',args=dict(name=name,function=function,human=human,
                      limits='Somente kit da persona; sem produção'),expected=version),version,log)
        records=roster.roster(c,org,project)
        found=next(k for k,v in records.items() if v['name']==name)
    for op in ('validate','activate'):
        if roster.roster(c,org,project)[found]['status']!='Ativo':
            try:roster.manage(c,org,project,actor,SimpleNamespace(op=op,args=dict(id=found),expected=version),version,log)
            except Exception as e:
                if getattr(e,'status_code',None)!=409:raise
    return found


def status(c,org,project,area,kit_name,agent_name):
    s=kit_state(c,project)
    agents=roster.roster(c,org,project)
    k=by_name(s,'kit',kit_name,area)
    skills=[s['items']['skill'][x] for x in (k or {}).get('skills',[]) if x in s['items']['skill']]
    evs={}
    for e in evaluations(c,project):evs[(e['skill'],e['version'])]=e
    agent=next((i for i,v in agents.items() if v['name']==agent_name),None)
    eff=kits57.effective(s,agent,agents) if agent else None
    return dict(kit={x:k.get(x) for x in ('id','name','version','status','author','approver','activator')} if k else None,
        persona=next(({x:p.get(x) for x in ('id','name','status','reviewer','human','version')} for p in s['items']['persona'].values()
                      if p.get('area')==area and k and eff and eff.get('persona')==p['id']),None),
        skills=[dict({x:sk.get(x) for x in ('id','name','version','status','handler','params','tests')},
                     evaluation=(lambda e:e and {x:e[x] for x in ('score','passed','tests','ms','actor')})(evs.get((sk['id'],sk['version']))))
                for sk in skills],
        tools=[{x:s['items']['tool'][t].get(x) for x in ('id','name','risk','executor','status')} for t in (k or {}).get('tools',[]) if t in s['items']['tool']],
        agent=dict(id=agent,name=agent_name,effective=eff and {x:eff[x] for x in ('persona_name','kits','tool_names','skills')}) if agent else None)


def describe():
    load()
    return {k:dict(area=v['area'],doc=v['doc']) for k,v in sorted(HANDLERS.items())}
