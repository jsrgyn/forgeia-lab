from ciclo import Client
a=Client('Ana','IA · Local')
d=dict(server='Ollama',model='ficticio',source='Laboratório',license='Fictícia',revision='a'*64,quantization='Q4',context=512,memory=9000,concurrency=1,timeout=1,size=5000)
a.do('create',422,url='https://invalid.invalid',**d)
a.do('create',403,**dict(d,server='internet'))
k=a.do('create',**d)['id']
a.do('test',409,id=k)
a.do('download',409,id=k)
a.do('download',403,id=k,confirm='5000')
a.do('review',id=k)
assert a.do('test',id=k)['status']=='Memória insuficiente'
assert a.do('discover',id=k)['status'].startswith('Servidor desligado')
print('Destino, licença, download, memória e servidor desligado OK')
