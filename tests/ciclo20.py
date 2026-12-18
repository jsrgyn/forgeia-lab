from ciclo import Client,tag
a=Client('Ana','IA · Modelos e perfis')
base=dict(connection='fake',model='fake-'+tag(),parameters='sem parâmetros',context=512,output=128,policy='Somente local',unit='BRL por mil tokens',pricing='2026-12-16',revision='lab1',tools=False,structured=False)
profiles=a.read()['profiles']
assert len(profiles)==7
items={p:a.do('create',profile=p,embeddings=p=='Embeddings',**base)['id'] for p in profiles}
a.do('check',409,id=items['Embeddings'],task='Programação')
a.do('compare',409,id=items['Embeddings'],other=items['Programação'])
a.do('validate',409,id=items['Programação'])
a.do('validate',403,id=items['Programação'],evidence='inventada')
other=a.do('create',profile='Programação',variant='B',embeddings=False,**dict(base,model='fake-b-'+tag()))['id']
reports=a.do('compare',id=items['Programação'],other=other)
assert [x['success'] for x in reports]==[6,3]
assert reports[0]['revision']==reports[1]['revision']
assert all(x['cost'] is None for x in reports)
assert a.read()['audit'][0]['reports']==reports
print('Sete perfis, embeddings recusado, evidência falsa bloqueada',[(x['success'],x['latency_us']) for x in reports])
