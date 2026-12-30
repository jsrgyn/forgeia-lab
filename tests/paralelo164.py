"""Etapa 164 · cem partidas de cinco fábricas com dois executores: nada perdido, repetido ou fora da vez, um executor morto no meio, vinte esperas sem ocupar vaga e tempo das telas durante a carga. Servidor de contrato; sem serviço real.
Uso: sh instancia criar staging NOME; sh instancia workers NOME 2; sh instancia subir NOME; . ./engine.sh; python3 -B tests/paralelo164.py NOME"""
import json,re,sys,threading,time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'tests')
from equipe_base import *
g=prepara(sys.argv[1]);t,ok,executa=g['t'],g['ok'],g['executa'];q=t.sql;box=lambda n:f'{t.project}-{n}-1';W=[t.project+f'-worker-{n}' for n in (1,2)];linhas=lambda s:json.loads(q(f'select coalesce(json_agg(x),\'[]\') from ({s}) x') or '[]')
assert all(t.docker('inspect',w,'--format','{{.State.Health.Status}}')=='healthy' for w in W);ok('Dois executores no ar, pela quantidade configurada')
MONTA=AJUDA+r'''
EQ='Equipes de agentes';P2=P
def equipe(nome,T,**k):
    q=formato.texto(formato.canonica(dict(versao=1,nome=nome,titulo=nome.capitalize(),entradas=[dict(nome='caso')],agentes=tx(lambda c:evo.within(F,OWNER,EQ,lambda x:[equipes.do_agente(x,roster.roster(x.c,x.org,F)[ag],'um')])),tarefas=T,**k)));return em_uso(op('importar',EQ,F=F,yaml=q,reusar=True)['id'])
it=[dict(texto='traz texto',confere='regra',regra='minimo_letras',valor=5)];D='Diga o prazo do pedido sem estoque para o caso {caso}.'
'''
def memoria():
    return {n:float(re.match(r'[\d.]+',m)[0])*(1024 if 'GiB' in m else 1) for l in t.docker('stats','--no-stream','--format','{{.Name}} {{.MemUsage}}',*W,box('api'),box('db')).splitlines() for n,m in [l.split(' ',1)]}
ESC=[('Minhas atividades','atividades/{F}',{}),('Demandas','filas/{F}',{}),('Agentes','admin/{F}',dict(area='Pessoas e agentes',op='lista',args={})),('Monitor','monitor/{F}',{}),('Fábrica ao vivo','cena/{F}',{})]
with Rede(t,['roteiro']) as r:
    g['r']=r;inicio=time.time()
    def nova(n):
        out=executa(MONTA_+f"""
a=ligada('Mistral','roteiro',['Análise'],preco=1)
E=equipe('par',[dict(apelido='ler',nome='Ler',descricao=D,agente='um',saida=dict(itens=it)),dict(apelido='dizer',nome='Dizer',descricao='Resuma o prazo do pedido sem estoque, caso {{caso}}.',agente='um',contexto=['ler'],saida=dict(itens=it))]);V=equipe('espera',[dict(apelido='so',nome='Só',descricao=D,agente='um',saida=dict(itens=it),pessoa=dict(quando='antes',faz='aprovar'))]) if {n}==0 else ''
print('DADOS',json.dumps(dict(F=F,E=E,V=V,H=HEAD['Operações'],O=HEAD['Produto'])))""");return json.loads(out.split('DADOS ')[1])
    MONTA_=MONTA.replace("tx(lambda c:evo.within(F,OWNER,EQ,lambda x:[equipes.do_agente(x,roster.roster(x.c,x.org,F)[ag],'um')]))","evo.within(F,OWNER,EQ,lambda x:[equipes.do_agente(x,roster.roster(x.c,x.org,F)[ag],'um')])")
    L=[nova(n) for n in range(5)]  # uma por vez: cinco programas de teste juntos não cabem na memória da API
    ok(f'Cinco fábricas prontas em {time.time()-inicio:.0f} s')
    q("insert into instance_settings(key,value,changed_by) values('vagas','"+json.dumps(dict(comuns=10,fabrica=4,setor=4,provedor=4,ferramenta=4))+"','Pdonoinstancia') on conflict(key) do update set value=excluded.value")
    def tela(n):
        """O tempo é medido dentro do contêiner, sem o custo de abrir o programa de teste."""
        f=L[0];out=t.python(r"""
import json,os,time,urllib.request as u
E=json.loads(os.environ['E']);H=json.loads(os.environ['H']);T={}
for _ in range(int(os.environ['N'])):
    for k,p,b in E:
        q=u.Request('http://127.0.0.1:8000/api/'+p,json.dumps(b).encode(),{'Content-Type':'application/json','Origin':'https://127.0.0.1:'+os.environ['FORGEIA_PORT'],'X-Lab':'1',**H});a=time.time();u.urlopen(q,timeout=60).read();T.setdefault(k,[]).append(round((time.time()-a)*1000))
print(json.dumps(T))""",E=json.dumps([[k,p.format(F=f['F']),b] for k,p,b in ESC]),H=json.dumps(f['O']),N=str(n));return {k:sorted(v)[len(v)//2] for k,v in json.loads(out).items()}
    DE='r.project in ('+','.join(repr(f['F']) for f in L)+')';calma=tela(7)
    comeca=lambda fs,n:t.python(f"""
import json,evo,equipes,partidas
for i in range({n}):
    for F,E in {[(f['F'],f['E']) for f in fs]!r}:evo.within(F,'Pdonoinstancia',partidas.AREA,lambda x:partidas.inicia(x,x.of(equipes.AREA).get('equipe',E),dict(caso=f'caso-{{i}}')))
""")
    comeca([dict(L[0],E=L[0]['V'])],20);fim=time.time()+60
    while time.time()<fim and int(q("select count(*) from team_tasks where estado='Pessoa' and "+DE.replace('r.','')))<20:time.sleep(.5)
    assert q("select count(*) from team_tasks where estado='Pessoa' and "+DE.replace('r.',''))=='20' and q("select count(*) from jobs where slot is not null")=='0';ok('Vinte tarefas esperam aprovação e nenhuma vaga está ocupada')
    t0=time.time()
    antes_p=len([x for x in r.seen() if x['metodo']=='POST']);comeca(L,20)
    ok(f'Cem partidas pedidas em {time.time()-t0:.1f} s');prontas=lambda:int(q("select count(*) from team_runs r where estado='Concluída' and fixo->>'nome'='par' and "+DE))
    pico=Counter();espera=[];ordem=[];parou=threading.Event();quem=Counter()
    def olha():
        while not parou.is_set():
            for n,m in memoria().items():pico[n]=max(pico[n],m)
            v=linhas("select project,count(*) n from jobs where state='executando' group by 1");espera.append(sum(i['n'] for i in v));ordem.append(max([i['n'] for i in v] or [0]));time.sleep(.3)
    th=threading.Thread(target=olha);th.start();carga=None;matou=None
    try:
        while (n:=prontas())<100:
            assert time.time()-t0<420,(n,linhas("select code,estado,motivo from team_runs r where estado not in ('Concluída') and fixo->>'nome'='par' and "+DE)[:4])
            if n>=20 and matou is None:
                antes={i['id'] for i in linhas("select id from jobs where state='executando'")};t.docker('kill','-s','KILL',W[1]);matou=time.time();presos=[i['id'] for i in linhas("select id from jobs where state='executando'")]
                ok(f'Executor 2 morto com {n} partidas prontas e {len(presos)} trabalhos em curso')
            if n>=45 and carga is None:t.docker('start',W[1]);carga=tela(7)
            time.sleep(.7)
    finally:parou.set();th.join()
    total=time.time()-t0;J=linhas("select j.id,j.project,j.code,j.tarefa,j.version,j.state,j.attempts,j.priority,j.audit,extract(epoch from j.claimed-j.pediu) espera,extract(epoch from j.claimed) c,extract(epoch from j.pediu) p from jobs j join team_runs r on r.project=j.project and r.code=j.code where r.fixo->>'nome'='par' and "+DE+" order by j.id")
    assert len(J)==200 and all(j['state']=='concluído' and j['version']==1 for j in J) and len({(j['project'],j['code'],j['tarefa']) for j in J})==200
    assert q("select count(*) from team_events e join team_runs r on r.id=e.run where r.fixo->>'nome'='par' and e.tipo='entrega' and "+DE)=='200'
    # Cada tarefa do roteiro tem exatamente duas voltas de modelo e duas ferramentas: a mais seria repetição, a menos seria perda.
    v=linhas("select t.job,sum((t.tipo='modelo')::int) m,sum((t.tipo='ferramenta')::int) f from agent_turns t join jobs j on j.id=t.job join team_runs r on r.project=j.project and r.code=j.code where r.fixo->>'nome'='par' and "+DE+" group by 1");assert len(v)==200 and {(i['m'],i['f']) for i in v}=={(2,2)},Counter((i['m'],i['f']) for i in v)
    caiu=[j for j in J if any('Prazo de posse' in str(a.get('erro','')) for a in j['audit'] if isinstance(a,dict))];assert caiu and {j['id'] for j in caiu}<=set(presos) and all(j['attempts']>1 for j in caiu)
    pedidos=len([x for x in r.seen() if x['metodo']=='POST'])-antes_p;assert 400<=pedidos<=400+len(caiu),pedidos;ok(f'200 tarefas, uma entrega cada. {len(caiu)} estavam com o executor morto e o outro as terminou. O provedor recebeu {pedidos} pedidos')
    # Fora da vez: na mesma fábrica, com a mesma prioridade e sem prazo, quem foi pedido antes foi atendido antes. Um segundo de folga: os dois executores pegam por turnos.
    fora=0
    for f in L:
        K=[j for j in J if j['project']==f['F'] and j['attempts']==1]
        for i,a in enumerate(K):fora+=any(b['c']<a['c']-.05 and b['p']>a['p'] for b in K[i+1:])
    assert fora==0,fora
    meio=sorted(j['c'] for j in J)[:100];M=Counter(j['project'] for j in J if j['c']<=meio[-1]);assert max(M.values())-min(M.values())<=8 and max(espera)<=10 and max(ordem)<=4,(M,max(espera),max(ordem));ok(f'Nenhum trabalho fora da vez. Nas cem primeiras tarefas, cada fábrica teve {sorted(M.values())}; no máximo {max(espera)} ao mesmo tempo e {max(ordem)} por fábrica')
    E=sorted(j['espera'] for j in J);ok(f'Tempo total {total:.0f} s; espera na fila: metade até {E[100]:.0f} s, 95% até {E[190]:.0f} s');ok('Pico de memória em MB: '+', '.join(f"{n.replace(t.project+'-','')} {m:.0f}" for n,m in sorted(pico.items())))
    ok('Telas em ms, sem carga → com carga: '+'; '.join(f'{k} {calma[k]} → {carga[k]}' for k in calma));assert max(carga.values())<3000
    assert q("select count(*) from team_tasks where estado='Pessoa' and "+DE.replace('r.',''))=='20';ok('As vinte esperas continuam no lugar')
    log=''.join(t.docker('logs',w) for w in W);assert 'Traceback' not in log,log[-1500:]
print(f'paralelo164 OK {time.time()-inicio:.0f} s')
