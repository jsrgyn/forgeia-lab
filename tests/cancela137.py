"""Etapa 137 · cancelar uma execução aprovada e em andamento, com o executor reiniciado no meio, na simulação.
Dois momentos: cancelada com o executor parado; cancelada depois que o executor voltou e pegou o trabalho de novo.
Nenhuma entrega, nenhum efeito e nenhum passo seguinte depois do cancelamento. Uso: . ./engine.sh; python3 -B tests/cancela137.py"""
import json,sys,time,uuid
sys.path.insert(0,'tests')
from http137 import Pessoa,docker
API,WORK,DB='forgeia33-simulation-api-1','forgeia33-simulation-worker-1','forgeia33-simulation-db-1'
sql=lambda q:docker('exec',DB,'psql','-XAtqU','postgres','-d','lab','-c',q)
def sim(q):return json.loads(sql(q) or 'null')
P={n:Pessoa(n) for n in ('Ana','Lia','Rui','Carla','Davi')}
def call(who,o,**k):return P[who].post('atividades/Aurora',dict(op=o,**k))
def ver(who,i):s,b=call(who,'ver',id=i);assert s==200,(who,i,s,b);return b
def decide(who,i,k,text='Conferido por mim'):
    s,b=call(who,'decidir',id=i,decisao=k,versao=ver(who,i)['versao'],texto=text,chave=uuid.uuid4().hex);assert s==200,(who,i,k,s,b);return b
SEED='''
import backlog as b,jobs,sys
from fixtures import ticket
from catalog import connect,dict_row
with connect() as db:
    c=db.cursor(row_factory=dict_row);b.context(c,'Aurora','Lia');old={r['code'] for r in c.execute('SELECT DISTINCT code FROM demand_events')};ids=iter(f'D{i}' for i in range(810000,899999) if f'D{i}' not in old);out=[]
    for _ in range(3):
        k=next(ids);b.execute(c,'Aurora','Lia',b.Command(action='Cadastrar',code=k,key=k,reason='Ensaio',evidence='Exemplo',content=ticket('Help','Filtrar clientes','Exigir ativo',None)));out.append(k)
print(' '.join(out))
'''
codes=docker('exec','-i',API,'python','-B','-',data=SEED).split()
# Até o desenvolvimento, com as aprovações de cada função.
for d in codes:
    i='demanda-'+d
    while ver('Lia',i)['etapa']!='Desenvolvimento':
        for w in P:
            k=next((x['id'] for x in ver(w,i)['decisoes'] if x['id'] in ('aprovar','avancar')),None)
            if k:decide(w,i,k);break
        else:raise AssertionError((d,ver('Lia',i)['etapa']))
# Com a execução durável ligada, cada entrega também grava um efeito: é ele que não pode nascer. No fim, volta o que estava.
def engine(to=None):
    s,r=P['Davi'].post('admin/Aurora',dict(area='Execução durável',op='list',args={},expected=0));assert s==200,(s,r);was=r['engine']
    if to and to!=was:s,x=P['Davi'].post('admin/Aurora',dict(area='Execução durável',op='switch',args=dict(engine=to,reason='Ensaio de cancelamento'),expected=r['version']));assert s==200,(s,x)
    return was
WAS=engine('durável')
import atexit;atexit.register(lambda:engine(WAS))
def order(d):
    s,b=P['Lia'].post('jobs/Aurora',dict(action='solicitar',code=d,version=int(ver('Rui','demanda-'+d)['versao']),specialty='Programador'));assert s==200,(s,b)
    return int(sql(f"select max(id) from jobs where code='{d}'"))
state=lambda j:sql(f'select state from jobs where id={j}')
def until(j,want,limit=40):
    end=time.time()+limit
    while state(j)!=want:
        assert time.time()<end,(j,state(j),want);time.sleep(.2)
before={d:sql(f"select count(*)||' '||max(version) from demand_events where code='{d}'") for d in codes}
ids=[order(d) for d in codes];a,b,free=ids
# A especialidade tem uma vaga: a primeira executa, as outras esperam a vez.
until(a,'executando');docker('stop','-t','10',WORK)
try:
    assert state(a)=='executando','o executor parou no meio, sem entregar'
    r=decide('Davi',f'execucao-{a}','cancelar','Pedido mudou com o executor parado');assert r['situacao']=='Cancelada'
finally:docker('start',WORK)
print('· Cancelada com o executor parado no meio do trabalho',flush=True)
until(b,'executando');docker('restart','-t','10',WORK);until(b,'fila',20);until(b,'executando',30);assert sql(f'select attempts from jobs where id={b}')=='2'
r=decide('Davi',f'execucao-{b}','cancelar','Pedido mudou depois da volta');assert r['situacao']=='Cancelada';print('· Cancelada depois que o executor voltou e pegou o trabalho de novo',flush=True)
until(free,'concluído',40);time.sleep(3)
for j,d in ((a,codes[0]),(b,codes[1])):
    row=sim(f'select json_build_object(\'s\',state,\'r\',result,\'audit\',audit) from jobs where id={j}');assert row['s']=='cancelado' and not row['r'],row;names=[x.get('acao') or x.get('evento') or x.get('state') or str(x) for x in row['audit']]
    assert row['audit'][-1].get('motivo','').startswith('Pedido mudou') and not any('conclu' in str(n) for n in names),names
    assert sql(f'select count(*) from effects where job={j}')=='0','efeito depois do cancelamento'
    assert sql(f"select count(*)||' '||max(version) from demand_events where code='{d}'")==before[d],'a demanda andou'
    assert sql(f"select count(*) from jobs where code='{d}' and id>{j}")=='0','abriu passo seguinte'
    x=ver('Lia',f'execucao-{j}');assert x['situacao']=='Cancelada' and not x['resultados'] and not x['decisoes'] and any(str(l['detalhe']).startswith('Pedido mudou') for l in x['linha'])
assert sql(f'select count(*) from effects where job={free}')=='1','a execução de controle entrega uma vez'
print('· Nenhuma entrega, efeito ou passo seguinte; a execução de controle terminou uma única vez');print('cancela137 OK')
