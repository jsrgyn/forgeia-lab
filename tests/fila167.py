"""Etapa 167 · fila por setor. Em instância descartável de homologação.
A demanda alocada a um setor vai só para agente dele ou de lugar abaixo; sem agente da função ali, vale a fábrica inteira; com o do setor ocupado ou pausado, a fila recusa e diz o motivo.
Uso: . ./engine.sh; python3 -B tests/fila167.py <instância>"""
import sys
sys.path.insert(0,'tests')
from apoio123 import *
BASE=(ROOT/'tests/atividades137.py').read_text().split("INSIDE=r'''")[1].split('# 1 ·')[0]
INSIDE=r'''
def pede(code,kind='Analista',who='Íris'):
    v=tx(lambda c:c.execute('SELECT max(version) v FROM demand_events WHERE code=%s',(code,)).fetchone()['v'],A,OWNER)
    return tx(lambda c:jobs.manage(c,A,P[who],jobs.Order(code=code,version=v,action='solicitar',specialty=kind)),A,P[who])
def nega(code,parte,**k):
    try:pede(code,**k)
    except HTTPException as e:
        assert e.status_code==409 and parte in str(e.detail),(e.status_code,e.detail);return str(e.detail)
    raise AssertionError('a fila aceitou '+code)
def de(code):return roster.owner(job(code))
def lugar(i,n):op('edit',AG,id=i,node=n)
# Pela porta de verdade, com a sessão da pessoa: a atividade do agente e a demanda.
def pode(code,who):return any(code in json.dumps(x) for x in get(who,visao='tudo',busca=code)['itens'])

# 1 · O mais prioritário da fábrica está em Compras. Sem a regra, ele levaria tudo.
op('edit',AG,id=G['Compras'],priority=9)
R=tx(lambda c:roster.roster(c,D.org_of(c),A),A,OWNER);assert R[G['Compras']]['priority']>R[G['Mudas']]['priority'],'o preparo não deu prioridade a Compras'
for n in range(1,4):
    demand(f'D1{n}','Mudas');pede(f'D1{n}');assert de(f'D1{n}')==G['Mudas'],(n,de(f'D1{n}'));until(f'D1{n}','concluído')
demand('D14','Compras');pede('D14');assert de('D14')==G['Compras'];until('D14','concluído');assert de('D14')==G['Compras'];ok('A demanda vai ao agente do próprio setor, mesmo com outro mais prioritário')

# 2 · Quem responde pelo setor enxerga o trabalho; quem responde por outro, não.
assert pode('D11','Ada') and not pode('D11','Beto') and pode('D14','Beto') and not pode('D14','Ada');ok('Só o responsável do setor vê o trabalho dele')

# 3 · Demanda no escritório: vale qualquer setor abaixo, e o mais prioritário leva.
N['Centro']=unit;demand('D15','Centro');pede('D15');assert de('D15')==G['Compras'];until('D15','concluído');ok('No escritório, valem os setores abaixo dele')

# 4 · Setor sem agente da função: vale a fábrica inteira.
N['Vazio']=op('create',kind='Setor',name='Vazio',parent=unit,owner=OWNER)['id'];demand('D16','Vazio');pede('D16');assert de('D16')==G['Compras'];until('D16','concluído');ok('Setor sem agente da função usa a fábrica inteira')

# 5 · Agente do setor pausado: recusa com motivo, sem gravar trabalho e sem passar para outro setor. De volta, atende.
op('pause',AG,id=G['Mudas']);demand('D17','Mudas');m=nega('D17','no setor da demanda');assert job('D17') is None;assert 'Compras' not in m,m
op('activate',AG,id=G['Mudas'],conferir=True);pede('D17');assert de('D17')==G['Mudas'];until('D17','concluído');ok('Agente pausado: recusa com motivo; de volta, atende')

# 6 · Agente do setor cheio: recusa, e atende quando desocupa.
cap=tx(lambda c:roster.roster(c,D.org_of(c),A),A,OWNER)[G['Mudas']]['capacity']
def cheio(c):
    for n in range(cap):x=jobs.manage(c,A,P['Íris'],jobs.Order(code=f'D2{n}',version=1,action='solicitar',specialty='Analista'))['jobs'][0];jobs.manage(c,A,P['Íris'],jobs.Order(code=f'D2{n}',version=1,action='pausar',id=x['id']))
for n in range(cap):demand(f'D2{n}','Mudas')
tx(cheio,A,P['Íris']);assert all(de(f'D2{n}')==G['Mudas'] for n in range(cap));demand('D18','Mudas');nega('D18','no setor da demanda');assert job('D18') is None
j=job('D20');tx(lambda c:jobs.manage(c,A,P['Gil'],jobs.Order(code='D20',version=1,action='cancelar',id=j['id'])),A,P['Gil']);pede('D18');assert de('D18')==G['Mudas'];until('D18','concluído');ok(f'Agente cheio ({cap}): recusa, e atende ao desocupar')

# 7 · Mudar a demanda de setor muda quem atende o próximo pedido.
demand('D19','Mudas');op('allocate',name='D19',target=N['Compras']);pede('D19');assert de('D19')==G['Compras'];until('D19','concluído');ok('Demanda que muda de setor é atendida pelo novo')

# 8 · Quem só alcança um setor pede e recebe do setor, e a transação termina com o alcance dela.
def alcance(c):
    access.confine(c,dict(nodes=[N['Mudas']],agents=[G['Mudas'],G['Mudas0']]))
    antes=c.execute("SELECT current_setting('lab.reach',true) r,current_setting('lab.reach_nodes',true) n").fetchone();r=roster.dispatch(c,A,'Analista','D11')
    assert c.execute("SELECT current_setting('lab.reach',true) r,current_setting('lab.reach_nodes',true) n").fetchone()==antes,'o alcance não voltou';return access.confined(c),r[0]['agent']
got=tx(alcance,A,P['Ada']);assert got==(True,G['Mudas']),got;ok('Pessoa com alcance de um setor: agente do setor, alcance preservado')
'''
t=Instance(sys.argv[1])
if t.sql('select count(*) from people where owner')=='0':t.sql("insert into people(person,name,login,owner) values('Pdonoinstancia','Marta Reis','marta',true)")
print(t.python('from fastapi import HTTPException\n'+BASE+INSIDE,O=t.sql('select person from people where owner')));print('fila167 OK')
