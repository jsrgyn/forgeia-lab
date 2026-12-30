"""Etapa 161 · memória e conhecimento com o servidor de contrato, em instância descartável: a memória da execução 1 muda a 2, a matriz de alcance no banco, na API e no que foi enviado, e a busca por significado com um provedor. Sem serviço real.
Uso: . ./engine.sh; python3 -B tests/memoria161.py <instância>"""
import json,sys,time
sys.path.insert(0,'tests')
from equipe_base import *
g=prepara(sys.argv[1]);t,ok,ate,fim,pede=(g[k] for k in ('t','ok','ate','fim','pede'));q=t.sql;dado=lambda out:json.loads(out.split('X ',1)[1])
APOIO=AJUDA+r'''
import mem107,escopos,rag81,significado,admin,motor
ME='Memória e provas';ES='Estrutura'
def decide(i,who):v=op('ver',ME,F=F,who=who,id=i)['versao'];return op('review',ME,F=F,who=who,id=i,versao=v,result='aprovar',note='Conferi')
def memo(assunto,texto,nivel,alvo=''):
    r=op('propose',ME,F=F,kind='decisão',nivel=nivel,alvo=alvo,subject=assunto,text=texto,origin='Reunião de ensaio',reviewer=P['QA'])['id'];decide(r,P['QA']);return r
'''
with Rede(t,['roteiro']) as r:
    d=fabrica(g,r,['Análise']);F,ag,P=d['F'],d['ag'],d['P'];ate('D01',fim);dentro=lambda c:g['dentro'](APOIO+f'ag={ag!r}\n'+c)
    def nova(code,quem):
        # Copia o trabalho de D01 para o agente escolhido, com a versão atual do cadastro dele, como a fila faria.
        q(f"""insert into jobs(project,code,version,specialty,emergency,priority,requested_by,payload,audit) select project,'{code}',1,'Analista',false,1,requested_by,
          payload||jsonb_build_object('demanda',jsonb_build_object('projeto',project,'codigo','{code}','versao',1,'hash',(select event->>'hash' from demand_events where project='{F}' and code='{code}' and version=1))),
          (select jsonb_agg(a||jsonb_build_object('agent','{quem}','version',(select max((info->'item'->>'version')::int) from admin_log where area='Pessoas e agentes' and info->'item'->>'id'='{quem}'))) from jsonb_array_elements(audit) a where a ? 'agent') from jobs where project='{F}' and code='D01' and specialty='Analista'""")
    def roda(code,quem=ag):
        n=len(corpos(r));nova(code,quem);j=ate(code,fim);assert j['state']=='concluído',(code,j['audit'][-2:]);return j,corpos(r)[n:]
    # 1 · A execução 1 guarda; a 2 usa e cita; esquecida, deixa de influenciar.
    dentro("ed(ag,goal='USE-A-MEMORIA ao responder')")
    fala=lambda B:json.dumps(B,ensure_ascii=False)
    j,B=roda('D02');assert 'Sem memória sobre isto' in fala(j['result']['saida']) and 'memorias' not in j['result']['saida'],(j['state'],j['audit'][-1],fala(j['result']['saida'])[:600])
    guarda=json.dumps(dict(pede=[['guardar_memoria',dict(especie='erro e solução',assunto='Prazo do pedido',texto='O prazo do pedido sem estoque só vale depois da conferência do lote azul.')]]),ensure_ascii=False)
    dentro(f"ed(ag,goal={('RT0'+guarda+'RT')!r})");j,_=roda('D03');assert any('Guardar' in f for f in j['result']['saida']['metricas']['ferramentas']),(j['state'],j['audit'][-1],j['result'])
    i=dado(dentro("L=[m for m in op('lista',ME,F=F)['itens']];print('X',json.dumps(L))"));assert len(i)==1 and i[0]['situacao']=='Proposta' and i[0]['alcance']=='Agente',i;I=i[0]['id']
    # O agente leu um documento neste trabalho, então a memória espera uma pessoa. Até lá, não influencia.
    dentro("ed(ag,goal='USE-A-MEMORIA ao responder')");j,B=roda('D09');assert 'Sem memória sobre isto' in fala(j['result']['saida']) and 'lote azul' not in fala(B)
    dentro(f"i={I!r};decide(i,tx(lambda c:evo.Ctx(c,c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'],F,OWNER,ME,{{}},0,admin.log).items('memoria')[i]['reviewer'],F,OWNER))")
    j,B=roda('D04');s=j['result']['saida'];assert 'Segui o que já se sabia: O prazo do pedido' in fala(s) and s['memorias'][0]['id']==I and s['memorias'][0]['citada'] and 'lote azul' in fala(B),(j['state'],j['audit'][-1],fala(s)[:900])
    dentro(f"op('forget',ME,F=F,who=P['Operações'],id={I!r},note='Fim do ensaio')")
    j,B=roda('D05');assert 'Sem memória sobre isto' in fala(j['result']['saida']) and 'lote azul' not in fala(B);ok('A memória da execução 1 muda a 2, que a cita; esquecida, o texto não vai mais ao provedor e o resultado volta ao que era')
    # 2 · Matriz de alcance: banco, API e o que chegou ao servidor de contrato.
    X=dado(dentro(r'''
u=op('create',ES,F=F,kind='Unidade',name='Sede',owner=OWNER)['id'];s1,s2=[op('create',ES,F=F,kind='Setor',name=n,parent=u,owner=OWNER)['id'] for n in ('Colheita','Vendas')];eq=op('create',ES,F=F,kind='Equipe',name='Manhã',parent=s1,owner=OWNER)['id']
AG_='Pessoas e agentes';mk=lambda n,**k:op('create',AG_,F=F,name=n,function='Analista',human=P['Autoria'],ativar=True,**k)['id']
o1=op('create',AG_,F=F,name='Olívia',function='Líder técnico',level='Orquestrador',human=P['Engenharia'],node=s1,ativar=True)['id'];o2=op('create',AG_,F=F,name='Otto',function='Líder técnico',level='Orquestrador',human=P['Engenharia'],node=s2,ativar=True)['id']
A=dict(a=mk('Alba',superior=o1,node=eq),b=mk('Beto',superior=o1,node=s1),c=mk('Cora',superior=o2,node=s2))
T=lambda k:f'O prazo do pedido sem estoque segue o sinal {k}.'
N=[('fabrica','Fábrica',''),('setor','Setor',s1),('equipe','Equipe',eq),('orq','Orquestrador',o1),('agente','Agente',A['a']),('outro','Setor',s2)]
M={k:memo('Prazo do pedido '+k,T('marca'+k),n,a) for k,n,a in N}
def le(a):
    def go(c):
        o=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id']
        with escopos.como_agente(c,a):banco=[k for k,i in M.items() if c.execute('SELECT count(*) n FROM conteudo107 WHERE id=%s',(i,)).fetchone()['n']]
        return banco
    api=op('do_alcance',ME,F=F,agente=a);return tx(go,F,OWNER),[k for k,i in M.items() if i in [m['id'] for m in api['memorias']]]
print('X',json.dumps(dict(A=A,L={k:le(a) for k,a in A.items()})))'''))
    CERTO=dict(a=['fabrica','setor','equipe','orq','agente'],b=['fabrica','setor','orq'],c=['fabrica','outro']);assert all(X['L'][k]==[v,v] for k,v in CERTO.items()),X['L']
    # Os três fazem o mesmo trabalho. O que cada um recebe é lido no servidor de contrato.
    TUDO=['fabrica','setor','equipe','orq','agente','outro']
    viu={}
    for n,(k,a) in enumerate(X['A'].items(),6):_,B=roda(f'D{n:02}',a);viu[k]=[m for m in TUDO if 'marca'+m in fala(B)]
    assert viu==CERTO,viu;ok('Matriz de alcance igual no banco, na API e no que chegou ao provedor: '+'; '.join(f"{k}: {', '.join(v)}" for k,v in CERTO.items()))
    # 3 · Busca por significado com um provedor: o texto passa pela saída, o acerto é medido antes e depois.
    V=dado(dentro(r'''
CON='IA · Conexões';RA='Conhecimento · RAG';con=tx(lambda c:next(i for i,x in connections.records(c).items()),F,OWNER);op('liberar',CON,F=F,id=con,modelo='contrato-1',trabalhos=['Embeddings'],contexto=8000,saida=1000,preco_entrada=1,preco_saida=0,fonte='Tarifa de ensaio')
B=op('wizard',RA,F=F,name='Guia da loja',description='',owner=OWNER,sensitivity='Interna',agent='',chave='b161')['alias']
def mia(o,**a):
    x=op(o,RA,F=F,alias=B,**a)
    if x.get('ticket'):rag81.schedule(F,OWNER,x).result(40)
    return x
for t_,x in {'Retorno':'# Devolução\nO cliente pode devolver o vaso na loja.','Remessa':'# Despacho\nO despacho sai do galpão pela manhã.','Tabela':'# Tarifa\nA tarifa do adubo é combinada na feira.'}.items():mia('ingest',title=t_,body=x,category='Manuais',format='md',rights=True,license='Própria')
Q=[('como faço a troca','Retorno'),('qual o frete','Remessa'),('quanto o preço','Tabela')]
for a,b in Q:mia('sentido_perguntar',pergunta=a,documento=b)
st=lambda:tx(lambda c:rag81.states(c,c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'],F)[B],F,OWNER)
m=tx(lambda c:significado.modelos(evo.Ctx(c,c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'],F,OWNER,RA,{},0,admin.log),'Interna'),F,OWNER);x=mia('sentido_preparar',modelo=m[0]['id'])
for i in x['preparar']:significado.construir(F,x['runner'],B,i)
n=significado.estado(st())['novo'];mia('sentido_usar',id=n['id'],mesmo_assim=False)
with significado.perguntando(F,OWNER,'como faço a troca','',B):h=mia('search',question='como faço a troca',agent='')
print('X',json.dumps(dict(m=m,n=n,h=[i['source'] for i in h['hits']],aviso=h['aviso'])))'''))
    pedidos=[x for x in r.seen() if x['caminho']=='/v1/embeddings'];av=V['n']['avaliacao'];assert V['n']['estado']=='Pronto' and not V['n']['simulado'] and av['palavras']==0 and av['significado']==3 and V['h'][0]=='Retorno' and not V['aviso'] and len(pedidos)==3 and not any('recusa' in x for x in pedidos),(V,pedidos)
    # O razão guarda o gasto da busca, como o de qualquer chamada.
    assert int(q(f"select count(*) from admin_log where area='Custos e orçamento' and tipo='reserva' and info->>'project'='{F}' and info->>'kind'='embeddings'"))>=3 or int(q(f"select count(*) from admin_log where area='Custos e orçamento' and tipo='reserva' and info::text like '%embeddings%' and info->>'project'='{F}'"))>=3
    ok(f"Provedor de contrato: {len(pedidos)} pedidos à rota de embeddings; acerto de {av['palavras']} para {av['significado']} em {av['perguntas']} perguntas. Mecanismo provado; qualidade de modelo real não medida")
    log=r.logs();assert not any(k in log for k in r.keys.values());print('memoria161 OK',F)
