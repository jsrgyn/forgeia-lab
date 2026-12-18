from ciclo import Client
import json
a,b=Client('Ana','Memórias'),Client('Eva','Memórias')
def search(client,q,mode='Textual'):
    return client.do('search',query=q,mode=mode)
for client,yes,no in [(a,'Lua Azul','Sol Verde'),(b,'Sol Verde','Lua Azul')]:
    r=json.dumps(search(client,'C001'))
    assert yes in r and no not in r
assert search(a,'C001')['cache']
a.do('exclude',409,source='global')
a.do('exclude',source='metamodelo')
try:
    r=search(a,'C001')
    assert not r['cache'] and not r['matches']
    assert 'Sol Verde' in json.dumps(search(b,'C001'))
finally:
    a.do('restore',source='metamodelo')
p=Client('Ana','IA · Modelos e perfis').do('create',profile='Embeddings',connection='fake',model='vetor4',revision='1',parameters='4',context=512,output=4,tools=False,structured=False,embeddings=True,unit='lab',pricing='2026-12-17',policy='Somente local')['id']
def rebuild():
    key=a.do('index',profile=p)['id']
    a.do('switch',409,id='obsoleto')
    a.do('switch',id=key)
rebuild()
rebuild()
for mode in ('Textual','Híbrida'):
    count=0
    for term,label in [('C001','metamodelo'),('comprador','metamodelo'),('endereco','fisico'),('vínculo','fisico')]:
        count+=any(r['origin'].endswith(label) for r in search(a,term,mode)['matches'])
    print(mode,count,'/4')
    assert count==(2 if mode=='Textual' else 4)
a.do('policy',scope='Projeto',mode='Desativada')
try:
    a.do('search',409,query='C001')
finally:
    a.do('policy',scope='Projeto',mode='Híbrida')
print('Isolamento, exclusão, cache, troca e desativação OK')
