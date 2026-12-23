import io,zipfile,base64
import legal76 as law
refused(lambda:soc('Lia','review',limit=0),422)
d=soc('Lia','review',limit=24)
key=d['id']
assert [x['number'] for x in d['lines'] if x['score']]==[2,3,4]
assert [x['score'] for x in d['lines']]==[0,20,15,12]
assert [x['colour'] for x in d['ndas']]==['verde','amarelo','vermelho']
assert law.classify(d['ndas'][1],40)=='verde'
files=soc('Carla','files',id=key)
xml=zipfile.ZipFile(io.BytesIO(base64.b64decode(files['DOCX']['content']))).read('word/document.xml').decode()
assert '<w:ins ' in xml and '<w:del ' in xml and law.LABEL in xml
assert all(x['suggestion'] in xml and x['text'] in xml for x in d['lines'])
assert base64.b64decode(files['PDF']['content']).startswith(b'%PDF-')
assert not d['approved']
refused(lambda:soc('Ana','approve',id=key),409)
assert soc('Carla','check',id=key,checked=['LGPD','Publicidade'])['pending']==['Acessibilidade']
refused(lambda:soc('Ana','approve',id=key),409)
assert not soc('Carla','check',id=key,checked=list(law.CHECK))['approved']
for who in ('Lia','Carla','Davi'):refused(lambda:soc(who,'approve',id=key),403)
r=soc('Ana','approve',id=key)
assert r['approved'] and r['hashes']['DOCX']==files['DOCX']['hash']
refused(lambda:soc('Carla','check',id=key,checked=[]),409)
refused(lambda:call(A,'Bia','files',project='Boreal',id=key),404)
print(key,r['stage'],'3 riscos e 3 cores, controle e documentos OK')
