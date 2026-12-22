"""Runtime registry view, project declarations and run reports. Execution happens only in the host runner (lab53)."""
import base64,os,re
from catalog import require,digest
import access,roster,formats53
from registry53 import RUNTIMES,FORMATS,LIMITS,APPROVED

AREA='Runtimes e formatos'
ENV=os.getenv('FORGEIA_ENV')


def records(c,project):
    out=dict(declaration={},report={},assignment={})
    for x in c.execute('SELECT info FROM admin_log WHERE area=%s ORDER BY seq',(AREA,)):
        d=x['info']
        if d.get('env')==ENV and d.get('project')==project and d.get('kind') in out:out[d['kind']][d['id']]=d
    return out


def manage(c,org,project,actor,cmd,version,log):
    require(ENV in ('simulation','staging'))
    access.check(c,project,actor,'Ler')
    role=access.ROLES[project][actor]
    s=records(c,project)
    agents={k:v['name'] for k,v in roster.roster(c,org,project).items() if v['status']=='Ativo' and v['function'] in ('Programador','QA')}
    op,a=cmd.op,cmd.args
    if op=='list':
        latest=max(s['report'].values(),key=lambda x:x['at'],default=None)
        return dict(version=version,role=role,limits=LIMITS,formats=FORMATS,approved=APPROVED,agents=agents,
            runtimes={k:dict(reference=v['reference'],image=v['image'],license=v['license'],source=v['source'],note=v.get('note',''),
                             commands=v['commands'],installed=bool(latest and latest['versions'].get(k,{}).get('installed')),
                             version=latest['versions'].get(k,{}).get('version') if latest else None) for k,v in RUNTIMES.items()},
            declarations=list(s['declaration'].values()),reports=sorted(s['report'].values(),key=lambda x:x['at'],reverse=True),
            assignments=list(s['assignment'].values()),
            audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30',(AREA,)).fetchall())
    if op=='validate':
        kind=a.get('format')
        require(kind in formats53.CHECKS,422)
        raw=base64.b64decode(a.get('data',''),validate=True)
        return formats53.check(kind,raw,a.get('encoding','utf-8'))
    require(cmd.expected==version,409,'Atualize o módulo')
    access.check(c,project,actor,'Editar')
    def save(kind,d):
        d.update(kind=kind,env=ENV,project=project,actor=actor)
        log(c,org,actor,AREA,op,d)
        return d
    if op=='declare':
        require(role=='Engenharia',403,'Declaração pela Engenharia')
        name=a.get('runtime')
        require(name in RUNTIMES,422)
        commands=a.get('commands')
        require(type(commands) is list and commands and set(commands)<=set(APPROVED[name]),422,'Comando fora da lista aprovada')
        require(re.fullmatch(r'[0-9A-Za-z.]{1,16}',str(a.get('version',''))),422)
        lock=str(a.get('lock',''))
        require(lock=='' or re.fullmatch('[0-9a-f]{64}',lock),422,'Hash de lock inválido')
        return dict(id=save('declaration',dict(id=digest([project,name]),runtime=name,version=a['version'],commands=sorted(commands),
            lock=lock,cache='tmpfs por execução, descartado ao final',image=RUNTIMES[name]['image'] or 'não instalado'))['id'])
    if op=='report':
        require(role in ('Engenharia','QA'),403)
        r=a.get('report')
        require(type(r) is dict and r.get('pipeline')=='runtimes53' and re.fullmatch('[0-9a-f]{40}',r.get('sha','')),422,'Relatório inválido')
        require(all(r['isolation'].values()),409,'Isolamento não confirmado')
        cases=r['cases']
        require(type(cases) is list and len(cases)<=200,422)
        counts={x:sum(k['status']==x for k in cases) for x in ('passou','falhou','bloqueado')}
        d=dict(id=digest([r['sha'],r['at'],r['runner']]),sha=r['sha'],at=r['at'],runner=r['runner'],versions=r['versions'],counts=counts,
               cases=[{k:v for k,v in x.items() if k in ('runtime','example','kind','step','status','exit','duration','source','cleaned')} for x in cases],
               content=r['content'],isolation=r['isolation'],limits=r['limits'])
        return dict(id=save('report',d)['id'],counts=counts)
    if op=='assign':
        report=s['report'].get(a.get('report'))
        require(report and a.get('agent') in agents,422,'Agente ou relatório fora do projeto')
        return dict(id=save('assignment',dict(id=digest([report['id'],a['agent']]),report=report['id'],agent=a['agent'],name=agents[a['agent']],
            counts=report['counts'],note='Relatório como contexto de dados. O agente não executa comandos.'))['id'])
    require(False,404,'Operação inexistente')
