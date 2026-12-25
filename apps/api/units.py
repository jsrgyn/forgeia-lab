"""Portable predefined packages. Resolve symbolic roles inside the destination only."""
import json
from uuid import uuid4
from datetime import date
from catalog import require,digest
import access,designer,software,structure

AREA='Nova unidade'
DUTIES=[('Produto','Líder'),('Engenharia','Líder'),('QA','Orquestrador'),('Autoria','Orquestrador')]
MARKETING='Agência de Marketing'


def packages():
    software_steps=[dict(label=x['queue'],kind=x['kind'],role=x['owner'],release='Humano') for x in software.graph()]
    marketing=[dict(label=label,kind=kind,role=role,release=release) for label,kind,role,release in [
        ('Briefing','Triagem','Produto','Líder'),('Conteúdo','Evento','Autoria','Humano'),
        ('Design','Distribuir','Engenharia','Orquestrador'),('Revisão','Decisão','QA','Humano'),
        ('Aprovação final','Decisão','Produto','Humano')]]
    return {name:dict(schema=1,template=name,steps=steps) for name,steps in [(software.AREA,software_steps),(MARKETING,marketing)]}


def manage(c,org,project,actor,cmd,version,log):
    access.check(c,project,actor,'Estrutura')
    access.check(c,project,actor,'Gerenciar modelo')
    # Uma pessoa por função; com várias, a indicada como responsável.
    roles={j:access.holder(project,j) for j in access.people.FUNCTIONS if j in access.jobs(project).values()}
    people=list(roles.values())
    templates=packages()
    items={x['info']['id']:x['info'] for x in c.execute('SELECT info FROM admin_log WHERE area=%s ORDER BY seq',(AREA,))}
    op,d=cmd.op,cmd.args
    if op=='list':
        return dict(version=version,templates=templates,records=list(items.values()),mapping=roles,
                    audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30',(AREA,)).fetchall())
    require(cmd.expected==version,409,'Atualize o assistente')
    if op=='undo':
        item=items.get(d['id'])
        require(item and item['enabled'],409)
        models=[r['info']['item'] for r in c.execute('SELECT info FROM admin_log WHERE area=%s ORDER BY seq',(designer.AREA,))]
        model=next(x for x in reversed(models) if x['id']==item['process'])
        require(not any(x.get('template')==model['id'] and x['status']=='Aberta' and
                        not any(y['id']==x['id'] and y['status']!='Aberta' for y in models) for x in models),409,'Processo em andamento')
        bindings=c.execute('SELECT id,person,scope,duty,node FROM affiliations WHERE node IN (%s,%s)',(item['id'],item['sector'])).fetchall()
        expected={(item['mapping'][role],role,duty,str(item['sector'])) for role,duty in DUTIES}
        actual={(x['person'],x['scope'],x['duty'],str(x['node'])) for x in bindings}
        unchanged='bindings' not in item or sorted(str(x['id']) for x in bindings)==item['bindings']
        require(unchanged and len(bindings)==len(expected) and actual==expected,409,'Vínculos modificados. Revise a estrutura.')
        c.execute("UPDATE affiliations SET until_day=current_date WHERE node=%s AND until_day IS NULL AND since<=current_date",(item['sector'],))
        require(not c.execute('SELECT 1 FROM assignments WHERE node IN (%s,%s)',(item['sector'],item['id'])).fetchone(),409)
        require(not c.execute('SELECT 1 FROM nodes WHERE parent IN (%s,%s) AND id<>%s AND NOT archived',(item['id'],item['sector'],item['sector'])).fetchone(),409)
        c.execute("UPDATE nodes SET archived=true WHERE id IN (%s,%s)",(item['sector'],item['id']))
        log(c,org,actor,designer.AREA,'archive',dict(item={**model,'status':'Arquivado'}))
        item['enabled']=False
    else:
        require(op in ('preview','import'),422)
        spec=json.loads(d['json'])
        require(isinstance(spec,dict) and spec.get('template') in templates and digest(spec)==digest(templates[spec['template']]),422,'Configuração incompatível')
        name=spec['template']
        steps=spec['steps']
        missing=sorted(({x['role'] for x in steps}|{role for role,_ in DUTIES})-set(roles))
        require(not missing,409,'Cadastre quem responde por: '+', '.join(missing))
        ref=[uuid4().hex for _ in steps]
        nodes=[dict(id=ref[i],kind=x['kind'],owner=roles[x['role']],release=x['release'],
                    risk='Alto' if x['release']=='Humano' else 'Baixo',after=ref[i-1:i] if i else [],
                    queue=x['label'],event=x['label'],documents='Briefing' if name==MARKETING else 'DNA') for i,x in enumerate(steps)]
        designer.validate([designer.Node.model_validate(x).model_dump() for x in nodes],people,project)
        token=digest([spec,roles,project,version])
        if op=='preview':
            return dict(template=name,mapping=roles,count=len(nodes),token=token)
        require(d.get('token')==token,409,'Confirme a prévia atual')
        require(not any(t['name']==name and t['enabled'] for t in items.values()),409,'Unidade ativa')
        result=designer.manage(c,org,project,actor,cmd.model_copy(update=dict(area=designer.AREA,op='simulate',args=dict(name=name,nodes=nodes))),version,log)
        def add(kind,label,parent=''):
            return structure.change(c,org,actor,dict(op='create',kind=kind,name=label,owner=actor,parent=parent),people)['id']
        unit=add('Unidade',name)
        sector=add('Setor',steps[0]['label'],unit)
        for role,duty in DUTIES:
            structure.change(c,org,actor,dict(op='link',id=sector,target='',owner=roles[role],duty=duty,
                scope=role,since=date.today(),until=None),people)
        bindings=sorted(str(x["id"]) for x in c.execute("SELECT id FROM affiliations WHERE node=%s",(sector,)))
        item=dict(name=name,id=unit,sector=sector,bindings=bindings,process=result['id'],enabled=True,mapping=roles,revision=digest(spec))
    log(c,org,actor,AREA,op,item)
    return item
