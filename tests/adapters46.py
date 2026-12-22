from admin import manage,Operation
from catalog import connect,dict_row
from fastapi import HTTPException
import adapters46 as a,backlog,uuid,sys

with connect() as db,db.transaction(force_rollback=True):
    c=db.cursor(row_factory=dict_row)
    def send(name,op='browse',actor='Lia',**kwargs):
        v=manage(c,'Aurora',actor,Operation(area=a.AREA))
        return manage(c,'Aurora',actor,Operation(area=a.AREA,op=op,expected=v['version'],args=dict(provider=name,**kwargs)))
    def reject(fn):
        try:fn()
        except HTTPException:return
        raise AssertionError
    for name,adapter in a.PROVIDERS.items():
        reject(lambda:a.detect(adapter,dict(a.fixture(adapter),version='inválida')))
        page=send(name,actor='Ana')
        assert len(page['items'])==2 and len(send(name,actor='Ana',offset=page['next'])['items'])==1
        print(name,page['edition'],page['version'],'duas páginas e incompatibilidade OK')
    assert send('Wiki',query='privado')['items']==[]
    assert send('Wiki',actor='Ana',query='privado')['items'][0]['source']=='local:manual?curid=2'
    for name in ('Google Ads','Meta Ads'):reject(lambda:send(name,'sync',key='1'))
    for name in ('Trello','GLPI'):
        def act(op,**d):return send(name,op,key='1',**d)
        item=act('sync')
        assert act('sync')==item and act('sync',revision=2,origin='ForgeIA')==item
        assert act('comment')==act('comment')
        count=c.execute("SELECT count(*) n FROM admin_log WHERE area=%s AND action='comment' AND info->>'id'=%s",(a.AREA,item['id'])).fetchone()['n']
        assert count==1 and len(backlog.history(c)[item['code']])==1
        backlog.execute(c,'Aurora','Lia',backlog.Command(action='Especificar',expected=1,key=uuid.uuid4().hex,
            code=item['code'],reason='Local',evidence='Critérios'))
        assert act('sync',revision=2)['status']=='Conflito'
        assert act('resolve',choice='externo')['revision']==2
        print(name,'uma demanda, um comentário, eco e conflito OK')
    for name in ('GitHub','Forgejo'):
        sha=sys.argv[1]
        reject(lambda:send(name,'link',code='D01',sha=sha,branch='main'))
        link=send(name,'link',code='D01',sha=sha,branch='tarefa/D01')
        assert link['sha']==sha and link['status']=='Proposta de PR local'
    print('Artigo privado, campanhas somente leitura, SHA e propostas locais OK')
