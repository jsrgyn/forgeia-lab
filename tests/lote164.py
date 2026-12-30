"""Etapa 164 · economia e limites contra o servidor de contrato: lote com desconto, lote que vence, pedidos iguais, limite do provedor sem ocupar vaga e limite por conexão entre dois executores. Sem serviço real.
Uso: . ./engine.sh; python3 -B tests/lote164.py <instância com dois executores>"""
import json,re,sys,time
sys.path.insert(0,'tests')
from equipe_base import *
g=prepara(sys.argv[1]);t,ok,executa=g['t'],g['ok'],g['executa'];q=t.sql
MONTA=AJUDA+r'''
from fastapi import HTTPException as _H
_op=op
def op(*a,**k):
    # O executor grava ao mesmo tempo: quem perde a corrida relê e repete, como a tela pede.
    for n in range(6):
        try:return _op(*a,**k)
        except _H as e:
            if n==5 or 'Dados alterados' not in str(e.detail):raise
EQ='Equipes de agentes';it=[dict(texto='traz texto',confere='regra',regra='minimo_letras',valor=5)]
diz='Diga o prazo do pedido sem estoque. RT0{"diz":{"entrega":"O prazo é de cinco dias"}}RT '
def equipe(nome,extra=''):
    T=[dict(apelido='ler',nome='Ler',descricao=diz+extra,agente='um',saida=dict(itens=it))]
    return em_uso(op('importar',EQ,F=F,yaml=formato.texto(formato.canonica(dict(versao=1,nome=nome,titulo=nome,entradas=[dict(nome='caso')],agentes=evo.within(F,OWNER,EQ,lambda x:[equipes.do_agente(x,roster.roster(x.c,x.org,F)[ag],'um')]),tarefas=T))),reusar=True)['id'])
def comeca(E,n=1,**k):return [op('comecar',EQ,F=F,id=E,**{'e_caso':'um'},**k)['id'] for _ in range(n)]
'''
def j(i):return json.loads(q(f"select row_to_json(x) from (select j.*,r.estado partida,r.motivo from jobs j join team_runs r on r.project=j.project and r.code=j.code where r.id={i} order by j.id limit 1) x") or 'null')
def ate(i,fn,s=60):
    end=time.time()+s
    while time.time()<end:
        v=j(i)
        if v and fn(v):return v
        time.sleep(.2)
    v=j(i);raise AssertionError((i,v and (v['state'],v['partida'],v['motivo'],str(v['audit'][-2:])[-900:]),r.logs()[-600:]))
pronta=lambda v:v['partida']=='Concluída'
custo=lambda i:float(json.loads(q(f"select info->'valor' from agent_turns where job={j(i)['id']} and tipo='modelo'"))['USD'])
posts=lambda c,p='':[x for x in r.seen() if x['caso']==c and x['metodo']=='POST' and x['caminho'].endswith(p)]
def fabrica1(prov,caso,code):return json.loads(executa(MONTA+f"\na=ligada({prov!r},{caso!r},['Análise'],preco=10)\n"+code).split('DADOS ')[1])
with Rede(t,['roteiro','folga','lento']) as r:
    g['r']=r
    # 1 · Lote: custa a metade, espera sem vaga e volta sozinho. O que vence é refeito pelo caminho comum.
    d=fabrica1('Anthropic','roteiro',"E=equipe('lote');V=equipe('vence','LOTE-VENCE');print('DADOS',json.dumps(dict(F=F,c=comeca(E),l=comeca(E,demora=True),v=comeca(V,demora=True))))")
    c,l,v=d['c'][0],d['l'][0],d['v'][0]
    w=ate(l,lambda x:x['state']=='aguardando');assert w['slot'] is None and w['token'] is None and 'lote' in str(w['audit'][-1]),w['audit'][-1]
    ate(v,lambda x:x['state']=='aguardando');ate(c,pronta);reserva=q(f"select count(*) from jobs where project='{d['F']}' and state='executando'");assert reserva=='0'
    end=time.time()+60
    while time.time()<end and not all(pronta(j(i)) for i in (l,v)):q(f"update jobs set available=now() where project='{d['F']}' and state='aguardando'");time.sleep(1)
    ate(l,pronta,5);ate(v,pronta,5);a,b=custo(c),custo(l);assert a>0 and abs(b*2-a)<=2e-6,(a,b)
    L=[json.loads(x['corpo']) for x in posts('roteiro','/batches')];assert len(L)==2 and all(len(x['requests'])==1 for x in L),len(L)
    assert len(posts('roteiro','/messages'))==2,len(posts('roteiro','/messages'));m=str(j(v)['result']);assert 'refeito pelo preço comum' in m and 'Pedido em lote, com desconto' in str(j(l)['result']);assert abs(custo(v)-a)<=a*.1
    assert 'cobrado' not in str([x.get('recusa') for x in r.seen()]) and not [x for x in r.seen() if x.get('recusa')];ok(f'Lote: USD {b:.6f} contra USD {a:.6f} no preço comum, espera sem vaga e um pedido só. Lote vencido foi refeito pelo caminho comum, com aviso')
    # 2 · Com o ajuste “Reaproveitar resposta igual” ligado na fábrica, pedidos iguais ao mesmo tempo: um paga, os outros esperam a resposta dele sem vaga.
    d=fabrica1('Mistral','roteiro',"""E=equipe('iguais');tx(lambda c:c.execute("insert into scope_settings(org,level,target,param,value,changed_by) select org_id,'Fábrica','','cache','true','Pdonoinstancia' from lab_orgs where project=%s",(F,)),F,OWNER);print('DADOS',json.dumps(dict(F=F,c=comeca(E,5))))""");n0=len(posts('roteiro','/chat/completions'))
    R=[ate(i,pronta) for i in d['c']];n=len(posts('roteiro','/chat/completions'));reuso=sum('Resposta reaproveitada' in str(x['result']) for x in R);assert n+reuso==5 and n<5,(n,reuso,n0);ok(f'Cinco pedidos iguais em curso: {n} pago(s) e {reuso} aproveitaram a resposta')
    # 3 · Limite do provedor: devolve a vaga pelo tempo pedido e volta sozinho.
    d=fabrica1('Mistral','folga',"E=equipe('folga');print('DADOS',json.dumps(dict(F=F,c=comeca(E))))");i=d['c'][0];t0=time.time()
    w=ate(i,lambda x:'Limite do provedor' in str(x['audit'][-1]));assert w['slot'] is None and w['state'] in ('fila','aguardando'),w['state'];ate(i,pronta);ok(f'Provedor pediu seis segundos: a vaga ficou livre e o trabalho voltou sozinho em {time.time()-t0:.0f} s')
    # 4 · Limite por conexão: vale somando os dois executores.
    q("insert into instance_settings(key,value,changed_by) values('vagas','"+json.dumps(dict(comuns=10,fabrica=8,setor=8,provedor=2,ferramenta=2))+"','Pdonoinstancia') on conflict(key) do update set value=excluded.value")
    try:
        d=fabrica1('Mistral','lento',"C=[comeca(equipe('lento'+chr(97+n),'Caso '+str(n)))[0] for n in range(6)];print('DADOS',json.dumps(dict(F=F,c=C)))");M=0;end=time.time()+14;W=set()
        while time.time()<end:
            n=int(q(f"select count(*) from jobs where project='{d['F']}' and state='executando' and provedor<>'' and lease>now()"));M=max(M,n);time.sleep(.3)
        assert M==2,M;ok('Limite de duas chamadas por conexão respeitado pelos dois executores juntos, com seis trabalhos na fila')
    finally:
        q(f"update jobs set state='cancelado',slot=null,token=null,lease=null where project='{d['F']}' and state in ('fila','executando','aguardando')");q("delete from instance_settings where key='vagas'")
print('lote164 OK')
