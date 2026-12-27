"""Etapa 140 · fábrica ao vivo, parte do servidor. Em instância descartável de homologação, sem dado de verdade.
Cursor sem lacuna nem repetição com gravação simultânea; situação igual à do monitor; alcance; reprodução; painel; demonstração fora da homologação; 70.000 fatos.
A regra da tela (apps/web/cena.mjs) recebe os mesmos fatos e tem de chegar às mesmas situações em cada ponto: tests/cena140.mjs.
Uso: . ./engine.sh; python3 -B tests/cena140.py <instância>"""
import json,subprocess,sys
from pathlib import Path
from apoio123 import *
from ensaio139 import ENSAIO
T=Path(__file__).parent;M=(T/'monitor139.py').read_text();PREPARO=(T/'atividades137.py').read_text().split("INSIDE=r'''")[1].split('# 1 ·')[0]+M.split("COMUM=r'''")[1].split("'''")[0]+M[M.index('def aside(code)'):M.index("demand('D08');i8")]
INSIDE=r'''
import cena,providers,ambiente
def ce(who,o='quadro',**k):return http(who,dict(op=o,**k),None,'cena')
def q(who,o='quadro',**k):
    s,b=ce(who,o,**k);assert s==200,(who,o,k,s,b);return b
K=q('dono');assert K['cursor']==0 and not K['abertas'] and {m['id'] for m in K['mesas']}==set(G.values()) and not K['demonstra'],K['cursor'];z=K['cursor']
chefes={m['id'] for m in K['mesas'] if m['chefia']};assert chefes=={G['Mudas0'],G['Compras0']} and {m['sala'] for m in K['mesas']}=={'Mudas','Compras'} and {m['escritorio'] for m in K['mesas']}=={'Centro'},K['mesas'];ok('Salas, escritório e chefia saem do cadastro')

# 1 · Fatos de todo tipo, lidos em lotes enquanto são gravados.
for k in ('D01','D02','D05'):demand(k)
demand('D03',regras='')
import threading
lidos=[];fim=threading.Event()
def segue():
    k=0
    while True:
        last_=fim.is_set();b=q('dono','novidades',cursor=k);lidos.extend(b['fatos']);assert b['cursor']>=k and not b['refaz'];k=b['cursor']
        if last_ and not b['mais']:return
        time.sleep(.05)
t=threading.Thread(target=segue);t.start()
def rolo(k):
    def fn(c):
        for i in range(25):fatos.registra(c,D.org_of(c),[G['Mudas'],G['Compras']][k%2],'Execução',f'execucao-r{k}',['atribuída','iniciada','motor','produção','entregue'][i%5],['Recebendo','Lendo','Pensando','Trabalhando','Passando'][i%5],de=G['Compras0'],para=P['Nair'],texto='Ensaio')
        time.sleep(.02)
    tx(fn,A,OWNER)
with ThreadPoolExecutor(8) as pool:list(pool.map(rolo,range(24)))
works('D01');move('D01','Especificar','Íris');move('D01','Aprovar','Ada');works('D02');move('D02','Especificar','Íris');move('D02','Devolver','Ada');works('D02');works('D03')
demand('D08');i8=aside('D08');fail(take(i8),'ValueError: ensaio senha=Girassol-9921')
providers.engine=lambda *a:dict(name='Ensaio',kind='simulado',model='',apt=True,reason='');ambiente.trial=lambda *a:True;ambiente.only_trial=lambda *a:None
elenco({'Marketing':G['Mudas'],'Design':G['Compras']})
p=orq('Íris','request',title='Lançamento',request='Escrever a proposta e o anúncio do pomar',areas=['Marketing','Design']);orq('Noé','approve_plan',plan=p['id']);orq('Gil','tick',plan=p['id']);y=tarefa(p,'Marketing');orq('Nair','review',plan=p['id'],task=y['id'],reviewer=y['reviewer'],decision='devolver',reason='Tom');orq('Gil','tick',plan=p['id'])
fim.set();t.join();visto=[f for f in F_() if f['marca']!='fim'];assert [x['n'] for x in lidos]==[f['n'] for f in visto],(len(lidos),len(visto));ok(f'{len(lidos)} fatos lidos em lotes durante a gravação simultânea, na ordem, sem pular nem repetir')
assert 'Girassol' not in json.dumps(lidos);x=lidos[-1];assert set(x)<={'n','utc','agente','atividade','tipo','demanda','tentativa','fato','fase','marca','nivel','texto','nome','de','para'},x
b=q('dono','novidades',cursor=visto[-1]['n']+9999);assert b['refaz'];s,b=ce('dono','novidades',cursor='x');assert s==422;ok('Cursor que não existe pede o quadro de novo')

# 2 · Situação igual à do monitor, agora e em cada ponto do passado.
def iguais(w):
    K=q(w);S=tx(lambda c:(fatos.abertas(c),fatos.breves(c)),A,OWNER) if w=='dono' else None;L={x['id']:x['situacao'] for x in ve(w,tamanho=100)['itens']};assert set(L)=={m['id'] for m in K['mesas']},w;return K,L
K,L=iguais('dono');pontos=sorted({v['n'] for v in visto[::max(1,len(visto)//40)]}|{visto[-1]['n']})
def ponto(c,n):
    S,B=fatos.abertas(c,n),fatos.breves(c,n,True);return {k:(lambda s,t:[s,t and t['n']])(*fatos.situacao('Ativo',S.get(k),B.get(k))) for k in G.values()}
pares=tx(lambda c:[[n,ponto(c,n)] for n in pontos],A,OWNER)
r=q('dono','reproducao');assert len(r['fatos'])==min(200,len(visto)) and r['fatos'][-1]['n']==visto[-1]['n'] and (r['antes'] is None)==(len(visto)<=200),(len(r['fatos']),r['antes'])
if r['antes']:
    r0=q('dono','reproducao',antes=r['antes']);assert r0['fatos'][-1]['n']<r['fatos'][0]['n'] and [x['n'] for x in r0['fatos']]+[x['n'] for x in r['fatos']]==[f['n'] for f in visto][-len(r0['fatos'])-len(r['fatos']):]
ok('Reprodução em trechos seguidos, com a situação de antes')

# 3 · Painel da mesa.
a=q('dono','agente',id=G['Mudas']);assert a['chefe'].startswith('Orquestra Mudas') and a['responsavel'].startswith('Íris') and a['situacao']==L[G['Mudas']] and a['passagens'] and a['abre']['atividade']; ok('Painel: chefe, responsável, situação e últimas passagens')

# 4 · Alcance: setor alheio não aparece, nem pelo nome na ponta de uma passagem.
tx(lambda c:(fatos.registra(c,D.org_of(c),G['Compras'],'Delegação','delegacao-z','transferida','Passando',de=G['Compras'],para=G['Mudas'],texto='Passou'),fatos.registra(c,D.org_of(c),G['Mudas'],'Delegação','delegacao-z','atribuída','Recebendo',de=G['Compras'],para=G['Mudas'],texto='Recebeu')),A,OWNER)
for w,dele,outro in (('Ada','Mudas','Compras'),('Beto','Compras','Mudas')):
    K=q(w);assert {m['id'] for m in K['mesas']}=={G[dele],G[dele+'0']} and {m['sala'] for m in K['mesas']}=={dele};t=json.dumps([K,q(w,'novidades',cursor=0),q(w,'reproducao'),q(w,'planos')],ensure_ascii=False);assert G[outro] not in t and 'Analista '+outro not in t,(w,t[max(0,t.find(G[outro])-300):][:500]);assert ce(w,'agente',id=G[outro])[0]==404;iguais(w)
f=[x for x in q('Ada','novidades',cursor=0)['fatos'] if x['atividade']=='delegacao-z'];assert [x['fato'] for x in f]==['atribuída'] and f[0]['de']==dict(id='',nome='Outro setor',quem='fora'),f
assert q('Mila')['mesas'] and not q('Mila')['abre']['cadastra'];s,b=http('dono',dict(op='quadro'),B,'cena');assert s in (403,404) or not b['mesas'];assert ce('dono','demonstracao')[0]==404 and ce('dono','gravar')[0]==404;ok('Cada pessoa vê só o seu alcance; sem demonstração na homologação')

# 5 · Mudança de cadastro muda a marca; fato novo não muda.
c0=q('dono','novidades',cursor=0)['cadastro'];tx(lambda c:fatos.registra(c,D.org_of(c),G['Mudas'],'Execução','execucao-m','iniciada','Lendo',texto='x'),A,OWNER);assert q('dono','novidades',cursor=0)['cadastro']==c0;op('create',kind='Setor',name='Embalagem',parent=unit,owner=P['Ada']);assert q('dono','novidades',cursor=0)['cadastro']>c0 and any(v['nome']=='Embalagem' for v in q('dono','cenario')['vazias']);ok('Setor novo entra na cena sem refazer a situação')
print('JSON'+json.dumps(dict(regras=json.loads(json.dumps(cena.REGRAS)),mesas=[dict(id=g,nome=n,cadastro='Ativo') for n,g in G.items()],fatos=lidos,pares=pares),ensure_ascii=False,default=str))

# 6 · Muitos fatos.
def many(c):
    org=D.org_of(c);k=c.execute('SELECT f FROM live_clock').fetchone()['f']
    # Em blocos: a carga é preparo do ensaio e não deve depender do limite de tempo de uma instrução.
    for b in range(10):c.execute("""INSERT INTO agent_facts(org,n,utc,agente,node,versao,tipo,atividade,execucao,tentativa,fato,fase,marca,texto) SELECT %s,%s+row_number() OVER(ORDER BY i,x.p),now()-make_interval(secs=>(10000-i)*50-x.p*4),%s,%s,1,'Execução','execucao-9'||i,900000+i,1,x.f,x.s,'fato','Ensaio'
        FROM generate_series(%s::int,%s::int) i CROSS JOIN (VALUES (1,'atribuída','Recebendo'),(2,'iniciada','Lendo'),(3,'motor','Pensando'),(4,'produção','Trabalhando'),(5,'entregue','Passando'),(6,'aguarda decisão','Aguardando aprovação'),(7,'aceita','Concluindo')) x(p,f,s)""",(org,k+b*7000,G['Compras'],N['Compras'],b*1000+1,b*1000+1000))
    c.execute('UPDATE live_clock SET f=%s',(k+70000,));return k+70000
n=tx(many,A,OWNER);assert q('dono','novidades',cursor=1)['refaz'];R=[]
for w,o,k in (('dono','quadro',{}),('Beto','quadro',{}),('dono','novidades',dict(cursor=n)),('dono','novidades',dict(cursor=n-400)),('Beto','novidades',dict(cursor=n)),('dono','agente',dict(id=G['Compras'])),('dono','reproducao',{}),('dono','reproducao',dict(antes=n-30000))):
    v=[]
    for _ in range(3):s=time.time();q(w,o,**k);v.append(time.time()-s)
    R.append((w,o,round(sorted(v)[1],2)))
print(R);assert all(x[2]<=2 for x in R) and all(x[2]<=.4 for x in R if x[1]=='novidades'),R;ok('70.000 fatos: quadro e novidades dentro do tempo')
print('servidor OK')
'''
i=Instance(sys.argv[1])
if i.sql('select count(*) from people where owner')=='0':i.sql("insert into people(person,name,login,owner) values('Pdonoinstancia','Marta Reis','marta',true)")
r=i.python(PREPARO+ENSAIO+INSIDE,O=i.sql('select person from people where owner'),prazo=400);L=r.split('\n');print('\n'.join(x for x in L if not x.startswith('JSON')),flush=True);assert 'servidor OK' in r
p=T.parent/'.local/tmp/cena140.json';p.write_text(next(x for x in L if x.startswith('JSON'))[4:]);subprocess.run(['node','tests/cena140.mjs',str(p)],check=True,cwd=T.parent);print('cena140 OK')
