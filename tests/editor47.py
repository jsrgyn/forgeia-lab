import base64
from admin import Operation,manage
import editor47 as ed,catalog
from catalog import connect,dict_row
from fastapi import HTTPException

with connect() as db,db.transaction(force_rollback=True):
    c=db.cursor(row_factory=dict_row)
    def send(op='list',actor='Ana',**args):
        project='Boreal' if actor=='Eva' else 'Aurora'
        view=manage(c,project,actor,Operation(area=ed.AREA))
        if op=='list':return view
        return manage(c,project,actor,Operation(area=ed.AREA,op=op,args=args,expected=view['version']))
    def reject(code,*args,**kwargs):
        try:send(*args,**kwargs)
        except HTTPException as e:assert e.status_code==code,e.status_code
        else:raise AssertionError
    doc=dict(slug='guia-ensaio',folder='Projetos',kind='Manual',title='Guia de operação',priority=3,
             markdown='# Ação 🧭\n[Anexo](anexos/info.txt)',files={'info.txt':base64.b64encode('Atenção'.encode()).decode()})
    reject(422,'draft',document={**doc,'markdown':'[link](ausente.md)'})
    reject(422,'draft',document={**doc,'markdown':'[link](javascript:alert)'})
    first=send('draft',document=doc)['id']
    reject(403,'approve',id=first)
    send('approve','Carla',id=first)
    reject(404,'open','Eva',id=first)
    send()
    activity=catalog.run(c,'Aurora','Ana',catalog.Action(op='open',text='Teste editorial'))['id']
    other=send('draft',document={**doc,'slug':'referencia','markdown':'[Guia](guia-ensaio.md)'})['id']
    send('approve','Carla',id=other)
    archive=send('export',id=other)['zip']
    docs=ed.unpack(archive)
    assert len(docs)==2 and next(x for x in docs if x.slug==doc['slug']).model_dump()=={**doc,'tags':[],'rag':{}}   # campos da etapa 84
    second=send('draft',document={**doc,'markdown':'# Revisão independente'})['id']
    assert send('open',id=second)['revision']==2
    assert '+# Revisão independente' in send('compare','Carla',id=second,other=first)['diff']
    send('approve','Carla',id=second)
    def citation():
        a=next(a for a in send()['activities'] if a['id']==activity)
        return next(x for x in a['citations'] if x['id']==first)
    assert citation()['revision']==1 and not citation()['blocked']
    assert send('open',id=first)['markdown']==doc['markdown']
    send('revoke','Carla',id=first,critical=True)
    assert citation()['blocked']
    reject(409,'open',id=first)
    send('revoke','Carla',id=second,critical=False)
    assert doc['slug'] not in ed.published(c)
    print('Comparação, publicação, atividade fixada, bloqueio crítico e índice atualizado OK')
    assert send('import',zip=archive)['count']==2
    assert send('open',id=send()['records'][-1]['id'])['external']
    print('ZIP, caracteres, anexos, referências, isolamento e autoria OK')
