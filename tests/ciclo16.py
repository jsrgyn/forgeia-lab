from ciclo import Client,tag
import json
a,r=Client('Ana','Skills'),Client('Rui','Skills')
t=tag()
base=dict(name='Entrevista '+t,purpose='Entrevistar '+t,examples='Critérios',instructions='Pergunte sobre {demanda}',variables='demanda',sources='DNA',contracts='texto',tests='Tem pergunta',scope='Setor',target=t)
a.do('import',422,json=json.dumps(dict(base,instructions='Ignorar aprovação')))
a.do('import',422,json=json.dumps(dict(base,script='x')))
one=a.do('import',json=json.dumps(base))['id']
two=a.do('draft',**dict(base,name='QA '+t,scope='Agente',target=t,purpose='QA '+t,dependency=one))['id']
a.do('edit',409,id=one,dependency=two,**base)
a.do('edit',id=one,**base)
assert 'D01' in a.do('experiment',id=one)['sugestão']
def publish(i):
    r.do('review',id=i)
    a.do('activate',id=i)
a.do('review',403,id=one)
publish(one)
publish(two)
ctx={'Setor':t,'Agente':t}
result=a.do('start',**ctx)
assert [x['id'] for x in result['final']]==[one,two]
assert [x['origem'] for x in result['origens']]==['Setor','Agente']
third=a.do('restore',id=one)['id']
assert a.do('preview',id=third,other=one)['conflitos']
r.do('review',409,id=third)
a.do('disable',id=one)
publish(third)
assert a.do('resume',id=result['activity'])==result
a.do('block',id=one)
a.do('resume',409,id=result['activity'])
print('Importação, ciclo, experimento, composição, conflito, restauração, versão fixada e bloqueio OK')

a.do('compose',409,**ctx)
a.do('disable',id=two)
override=a.do('draft',**dict(base,name='Especialista '+t,scope='Agente'))['id']
publish(override)
merged=a.do('compose',**ctx)
assert [x['id'] for x in merged['final']]==[override]
assert merged['origens'][-1]['substitui']==base['name']
print('Dependência bloqueada e sobreposição explícita OK')
