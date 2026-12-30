"""Domain package. The generic designer receives a normal process definition."""
import json
from pathlib import Path
import designer,access,backlog
from catalog import require

AREA='Fábrica de Software'


def graph(project=None):
    """Sem fábrica, `owner` traz a função; com fábrica, a pessoa que responde por ela."""
    steps=[('Análise','Evento','Autoria'),('Especificação','Especificação','Produto'),('Viabilidade','Viabilidade','Engenharia'),
           ('Plano','Plano','Engenharia'),('Desenvolvimento','Código','Autoria'),('Revisão','Revisão técnica','Engenharia'),
           ('QA independente','QA','QA'),('Manual','Documentação','Produto'),('Treinamento','Evento','Produto'),
           ('Implantação','Implantação','Operações'),('Suporte','Evento','Operações')]
    return [dict(id='n'+str(i),kind=kind,owner=access.holder(project,owner) if project else owner,after=['n'+str(i-1)] if i else [],queue=name,event=name,
                 documents='DNA, critérios e evidência da versão') for i,(name,kind,owner) in enumerate(steps)]


def manage(c,org,project,actor,cmd,version,log):
    if cmd.op=='install':
        access.check(c,project,actor,'Gerenciar modelo')
        definition=cmd.model_copy(update=dict(area=designer.AREA,op='simulate',args=dict(name=AREA,nodes=graph(project))))
        result=designer.manage(c,org,project,actor,definition,version,log)
        log(c,org,actor,AREA,'install',dict(process=result['id'],hash=result['hash']))
        return dict(id=result['id'])
    require(cmd.op=='list')
    items=backlog.history(c)
    reports=[]
    for file in sorted(Path('/srv/software28').glob('*.json')):
        if file.is_symlink() or file.stat().st_size>65536:
            continue
        d=json.loads(file.read_text())
        require(d['digest']==d['auth']['digest']==d['qa']['digest'] and d['manifest']['demandas'].keys()=={'D01'},409)
        reports.append(d)
    cards=[]
    # As demandas em aberto da fábrica, da que mudou por último para a mais antiga.
    for code,last in sorted(((k,v[-1]) for k,v in items.items() if v[-1]['state'] not in (backlog.Z,'Cancelada','Rejeitada')),key=lambda i:str(i[1]['utc']),reverse=True)[:200]:
        state=last['state']
        if not last['content']['regras']:
            state='Aguarda resposta'
        cards.append(dict(code=code,state=state,criteria=last['content']['objetivo'],deps=last['content']['dependencias'],
                          reason=last['reason'],version=last['version'],hash=last['hash']))
    return dict(version=version,steps=[dict(x,owner=access.responsible(project,x['owner'],x['owner'])) for x in graph()],records=reports,cards=cards,
                audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30',(AREA,)).fetchall())
