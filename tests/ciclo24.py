from ciclo import Client,tag
import json
a=Client('Ana')
def live(**d):
    return a.post('live/Aurora',d)
before=live()
while len(before["rows"])==150:
    before=live(cursor=before["cursor"])
marker='MARCADOR_SINTETICO_24'
unit=next(n['id'] for n in a.read()['nodes'] if n['seed']=='default')
a.do('create',name=marker+tag(),kind='Setor',owner='Ana',parent=unit)
new=live(cursor=before['cursor'])
assert new['rows'] and marker not in json.dumps(new)
assert not live(cursor=new['cursor'])['rows']
assert all(x['sector']=='Administração' for x in live(sector='Administração')['rows'])
a.post('live/Boreal',{},403)
print('Cursor, filtro, exportação sem marcador e isolamento OK')
