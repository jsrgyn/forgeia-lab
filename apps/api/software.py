"""Domain package. The generic designer receives a normal process definition."""
import json
from pathlib import Path
import designer,access,backlog
from catalog import require

AREA='Fábrica de Software'


def graph():
    steps=[('Análise','Evento','Lia'),('Especificação','Especificação','Ana'),('Viabilidade','Viabilidade','Rui'),
           ('Plano','Plano','Rui'),('Desenvolvimento','Código','Lia'),('Revisão','Revisão técnica','Rui'),
           ('QA independente','QA','Carla'),('Manual','Documentação','Ana'),('Treinamento','Evento','Ana'),
           ('Implantação','Implantação','Davi'),('Suporte','Evento','Davi')]
    return [dict(id='n'+str(i),kind=kind,owner=owner,after=['n'+str(i-1)] if i else [],queue=name,event=name,
                 documents='DNA, critérios e evidência da versão') for i,(name,kind,owner) in enumerate(steps)]


def manage(c,org,project,actor,cmd,version,log):
    require(project=='Aurora')
    if cmd.op=='install':
        access.check(c,project,actor,'Gerenciar modelo')
        definition=cmd.model_copy(update=dict(area=designer.AREA,op='simulate',args=dict(name=AREA,nodes=graph())))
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
    for code in ('D01','D02','D03','D04'):
        if code not in items:
            continue
        last=items[code][-1]
        state=last['state']
        if not last['content']['regras']:
            state='Aguarda resposta'
        cards.append(dict(code=code,state=state,criteria=last['content']['objetivo'],deps=last['content']['dependencias'],
                          reason=last['reason'],version=last['version'],hash=last['hash']))
    return dict(version=version,steps=graph(),records=reports,cards=cards,
                audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30',(AREA,)).fetchall())
