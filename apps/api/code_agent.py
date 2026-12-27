"""Read-only simulation evidence. A report cannot grant business approval."""
import re
from catalog import require,digest
from hashlib import sha256
from uuid import uuid5,NAMESPACE_URL
import access,roster,model_profiles
from sementes import base

AREA='Programação'


def manage(c,org,project,actor,cmd,version,log):
    profile=next((r for r in roster.roster(c,org,project).values() if r['id']==str(uuid5(NAMESPACE_URL,str(org)+base.PROGRAMMER)) and
                 r['status']=='Ativo' and r['validated'] and r['git']['reference'] and
                 'fixtures/clientes' in r['git']['repositories']),None)
    models=[r for r in model_profiles.records(c).values() if r['profile']=='Programação' and r['connection']=='fake']
    if profile:
        profile=dict(id=profile['id'],human=profile['human'],git={'author':profile['git']['author']},
                     model=models[-1]['id'] if models else None,tools=['Ler base','Propor help_config.py','QA protegido'])
    if cmd.op=='list':
        return dict(version=version,profile=profile,records=[r['info'] for r in c.execute(
            'SELECT info FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 500',(AREA,))],
            audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 20',(AREA,)).fetchall())
    access.check(c,project,actor,'Executar')
    require(cmd.op=='report' and access.job(project,actor)=='Autoria' and profile)
    require(version==cmd.expected,409)
    d=cmd.args
    require(set(d)==set('run base sha plan agent author owner model diff tests digest'.split()),422)
    require(d['agent']==profile['id'] and d['model']==profile['model'] and d['author']==profile['git']['author'])
    require(re.fullmatch('[a-f0-9]{10}',d['run']) and all(re.fullmatch('[0-9a-f]{40}',d[x]) for x in ('sha','base')))
    require(d['diff'].startswith('diff --git a/help_config.py b/help_config.py\n') and d['diff'].count('diff --git')==1)
    require('Ran 8 tests' in d['tests'] and sha256(d['diff'].encode()).hexdigest()==d['digest'])
    log(c,org,actor,AREA,'report',d)
    return {'status':'Relatório de simulação sem poder de aprovação'}
