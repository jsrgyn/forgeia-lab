import base64,io,zipfile
def lead(consent):
    return soc('Lia','lead',value=120000,size=80,segment='Serviços',consent=consent)['id']
blocked=lead(False)
refused(lambda:soc('Lia','qualify',id=blocked),403,'consentimento')
key=lead(True)
def step(actor,op,**a):return soc(actor,op,id=key,**a)
refused(lambda:call(A,'Bia','files',project='Boreal',id=key),404)
refused(lambda:step('Lia','proposal'),409)
step('Lia','qualify',need='Agendamento',budget=160000,deadline=30,decision=True)
step('Lia','proposal')
f=step('Carla','files')
assert b'1200,00' in zipfile.ZipFile(io.BytesIO(base64.b64decode(f['DOCX']['content']))).read('word/document.xml')
assert base64.b64decode(f['PDF']['content']).startswith(b'%PDF-') and f['PDF']['checks']['pages']
refused(lambda:step('Lia','approve'),403)
step('Carla','review')
before=soc('Ana')['metrics']['forecast']
assert step('Ana','approve')['approved']['PDF']==f['PDF']['hash']
assert not step('Davi','follow',objection='Preço',days=3)['follow']['sent']
view=soc('Ana')
assert view['metrics']['forecast']==before+18000
weights={'Lead':10,'Qualificada':35,'Proposta':60,'Revisada':70,'Aprovada':85,'Ganha':100,'Perdida':0}
assert view['metrics']['forecast']==(sum(x['value']*weights[x['stage']] for x in view['deals'])+50)//100
for stage,n in view['metrics']['counts'].items():assert n==sum(x['stage']==stage for x in view['deals'])
assert all(d['id']!=key for d in call(A,'Bia',project='Boreal')['deals'])
print('Vendas OK',key,view['metrics'])
