"""Etapa 88 · personas de QA: exercício com gabarito, convocação por impacto, independência e negação por padrão."""
import uuid
import evo,personas88 as M,profiles83,roster
from fastapi import HTTPException
A=M.AREA;tag=uuid.uuid4().hex[:5]
def go(op,who='Ana',p='Aurora',area=A,**k):return evo.call(p,who,area,op,k)
def no(code_,text_,*a,**k):
    try:go(*a,**k)
    except HTTPException as e:assert e.status_code==code_ and text_ in str(e.detail),(e.status_code,e.detail);return
    raise AssertionError('esperava recusa: '+text_)
if not go('list',area=profiles83.AREA)['levels']:go('seed',area=profiles83.AREA)
no(403,'','install','Lia',pack='88');go('install',pack='88');assert go('install',pack='88')['perfis_criados']==0
cat=M.catalog('88');assert len(cat)==20
for a in cat:
    r=go('exercise',persona=a);assert r['nota']==100,(a,r);s=r['saida'];assert set(M.OUTPUT['required'])==set(s)
print('20 personas com exercício 100 e saída estruturada; instalação repetida não duplica')
# A nota mede a instrução: retirar a regra derruba o resultado; o nível declarado não muda.
prof=next(p for p in go('list',area=profiles83.AREA)['profiles'] if p['alias']=='qa-usabilidade');text=prof['instructions']
go('edit',area=profiles83.AREA,id=prof['id'],version=prof['version'],instructions=text.replace('- Se houver desfazer','- Observação sobre desfazer'))
r=go('exercise',persona='qa-usabilidade');assert r['nota']==50 and r['faltou'],r
go('edit',area=profiles83.AREA,id=prof['id'],version=prof['version']+1,instructions=text);assert go('exercise',persona='qa-usabilidade')['nota']==100
# ACEITE: API com impacto no banco convoca especialistas; autor não gera evidência nem aprova.
r=go('change','Lia',title='Campo prazo '+tag,text='Rota REST com campo removido e coluna que muda de tipo; exige escopo de leitura',impact=['api','banco']);i=r['id'];print(r['convocados'])
assert [c.split(':')[0] for c in r['convocados']]==['QA API REST GraphQL e SOAP','QA Banco de Dados','QA Lead']
no(403,'','evidence','Lia',id=i,persona='qa-api',result='passou',note='própria evidência');no(403,'','approve','Lia',id=i)
no(409,'Falta evidência','approve','Carla',id=i)
for p in ('qa-api','qa-banco','qa-lead'):go('evidence','Carla',id=i,persona=p,result='passou' if p!='qa-banco' else 'falhou',note='Execução registrada '+tag)
no(409,'reprovada','approve','Carla',id=i);no(403,'autoria','revise','Rui',id=i,text='outra descrição qualquer')
go('revise','Lia',id=i,text='Rota REST mantém o campo; coluna convertida em cópia');no(409,'Falta evidência','approve','Carla',id=i)
for p in ('qa-api','qa-banco','qa-lead'):go('evidence','Carla',id=i,persona=p,result='passou',note='Reteste '+tag)
# Gabarito protegido: proposta do autor da mudança impede aprovar a própria regressão.
g=go('gold','Lia',persona='qa-api',scenario='Resposta REST com campo removido e rota que exige escopo de leitura',expected='chamar sem escopo e exigir 403')['id']
no(403,'','gold_approve','Lia',id=g);go('gold_approve','Carla',id=g);no(409,'Gabarito de qa-api mudou','approve','Carla',id=i)
restore=cat['qa-api'];g=go('gold','Rui',persona='qa-api',scenario=restore['scenario'],expected=restore['gold'])['id'];go('gold_approve','Carla',id=g)
assert go('approve','Carla',id=i)['estado']=='Aprovada';print('Autor não aprova, evidência vale por revisão e gabarito alterado pelo autor bloqueia')
# Persona não concede acesso.
agent=next(k for k,v in go('list',area=roster.AREA)['records'].items()) if isinstance(go('list',area=roster.AREA).get('records'),dict) else next(iter(go('list',area=profiles83.AREA)['agents']))
go('assign',personas=['qa-api'],target='Agente',value=agent);r=go('check',agent=agent,tool='executar:testes',env='production');assert not r['permitido'] and 'sem concessão' in r['motivos'][0],r
go('grant',agent=agent,tool='executar:testes',env='simulation');assert go('check',agent=agent,tool='executar:testes',env='simulation')['permitido'] and not go('check',agent=agent,tool='executar:testes',env='production')['permitido']
assert not go('check',agent=agent,tool='propor:decisão',env='simulation')['permitido']
go('grant',agent=agent,tool='executar:testes',env='simulation',on=False);assert not go('check',agent=agent,tool='executar:testes',env='simulation')['permitido']
assert not any(d.get('title','').endswith(tag) for d in evo.call('Boreal','Bia',A)['sections'][-3]['cards'])
print('personas88 OK')
