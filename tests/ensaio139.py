"""Preparo do ensaio de orquestração: personas com kit para os agentes de uma fábrica inventada. Texto executado dentro do contêiner da API pelas verificações de monitor e de escritório."""
ENSAIO=r'''
import kits57,orch58
def orq(who,o,**a):return op(o,orch58.AREA,P[who] if who!='dono' else OWNER,**a)
def plano(pid):return tx(lambda c:orch58.state(c,A)['plans'][pid],A,OWNER)
def tarefa(p,area):return next(t for t in p['tasks'] if t['area']==area)
def elenco(pares):
    """pares: área do catálogo → agente. Cada um ganha uma persona com kit próprio."""
    schema={'type':'object','properties':{'texto':{'type':'string'}},'required':['texto']};k=lambda who,o,**a:op(o,kits57.AREA,P[who] if who!='dono' else OWNER,**a)
    if not (tx(lambda c:kits57.state(c,A),A,OWNER)['migration'] or {}).get('state')=='aplicada':k('dono','migrate')
    for w in ('Caio','Tina'):tx(lambda c:c.execute('UPDATE people SET admin=true WHERE person=%s',(P[w],)),A,OWNER)
    for area,agente in pares.items():
        t=k('Caio','create',type='tool',data=dict(name=f'redigir-{area.lower()}-{S}',risk='escrita local',executor='interno',input=schema,output=schema,scopes=['write'],limits=dict(calls_per_minute=30,timeout_s=10),cost='sem custo',origin='Ensaio',license='interna'))
        p=k('Caio','create',type='persona',data=dict(name=f'{area} {S}',area=area,role='autoria '+area,tone='objetivo',responsibilities='Produzir a parte da área',limits='Sem uso externo',excellence='Revisada',reviewer='Persona de outra área',human=P['Nair']))
        def vale(tipo,i):k('Caio','submit',type=tipo,id=i);k('dono','approve',type=tipo,id=i);k('Tina','activate',type=tipo,id=i)
        vale('tool',t['id']);vale('persona',p['id']);x=k('Caio','create',type='kit',data=dict(name=f'Kit {area} {S}',area=area,tools=[t['id']],verifier='rótulo de IA'));vale('kit',x['id'])
        k('dono','assign',type='kit',persona=p['id'],kit=x['id'],scope='organização',mode='conceder');k('dono','assign',type='agent',agent=agente,persona=p['id'])
'''
