"""Etapa 167 · trabalho por dois setores e duas equipes, com revisor de outro modelo, devolução, recusa de passagem e decisão de uma pessoa, contra o servidor de contrato. Sem serviço real.
Uso: . ./engine.sh; python3 -B tests/percurso167.py <instância>"""
import json,sys,time
sys.path.insert(0,'tests')
from equipe_base import *
g=prepara(sys.argv[1]);t,ok,ate,fim=(g[k] for k in ('t','ok','ate','fim'));q=t.sql
APOIO=AJUDA+r'''
import access,backlog,partidas,percurso,trabalhos,monitor
AR=percurso.AREA;EQ='Equipes de agentes'
X=lambda fn,who=OWNER:evo.within(F,who,AR,fn)
idt=lambda code:X(lambda x:x.c.execute('SELECT id FROM sector_works WHERE code=%s',(code,)).fetchone()['id'])
linha=lambda i:X(lambda x:percurso.trabalho(x,i));tr=lambda i:X(lambda x:{t['n']:t for t in percurso.trechos(x,i)});hist=lambda i,k:[h['info'] for h in X(lambda x:percurso.historia(x,i)) if h['tipo']==k]
def espera(i,n,*est,s=200):
    end=time.time()+s
    while time.time()<end:
        T=tr(i)
        if n in T and T[n]['estado'] in est:return T[n]
        time.sleep(.5)
    raise AssertionError((linha(i)['estado'],{k:(t['estado'],t['info'],t['parecer']) for k,t in T.items()}))
def decide(i,n,k,texto='Conferi',quem=None):
    t=tr(i)[n];quem=quem or X(lambda x:percurso.decide(x,percurso.trabalho(x,i),t))[0]
    with connect() as db:
        c=db.cursor(row_factory=dict_row);backlog.context(c,F,quem);org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'];return percurso.responde(c,org,F,quem,i,str(n),t['versao'],k,texto)
'''
with Rede(t,['roteiro']) as r:
    d=fabrica(g,r,['Análise','Revisão'],demandas=2);ate('D01',fim);ag=d['ag'];ENG=d['M'][d['a']+'|Revisão'];dentro=lambda c:g['dentro'](APOIO+f'ag={ag!r}\nENG={json.dumps(ENG)!r}\n'+c)
    print(T1:=dentro(r'''
op('liberar','Ferramentas dos agentes',F=F,ferramenta='calcular')
U=X(lambda x:next(str(n['id']) for n in x.c.execute("SELECT id FROM nodes WHERE kind='Unidade' AND NOT archived ORDER BY id")))
def setor(nome,dono,sub):op('create','Estrutura',F=F,kind='Setor',parent=U,name=nome,owner=dono,substitute=sub);return X(lambda x:str(x.c.execute("SELECT id FROM nodes WHERE name=%s",(nome,)).fetchone()['id']))
A1=setor('Redação '+S,P['Engenharia'],P['QA']);B1=setor('Jurídico '+S,P['QA'],P['Engenharia'])
ids=[ag]
for _ in range(3):op('duplicar','Pessoas e agentes',F=F,id=ag);ids.append(next(r['id'] for r in op('list','Pessoas e agentes',F=F)['records'] if r['id'] not in ids and r['status']=='Rascunho'))
for n,i in zip(('Redator','Parecerista','Revisor','Escritor'),ids):ed(i,name=n+' '+S,tools=['calcular'] if n=='Redator' else [],**(dict(engine=json.loads(ENG)) if n=='Revisor' else {}))
RED,PAR,REV,ESC=ids
rt=lambda e:'RT0'+json.dumps(dict(diz=dict(entrega=e)),ensure_ascii=False)+'RT';co=lambda tem,e:'CO'+json.dumps(dict(tem=tem,entrega=e),ensure_ascii=False)+'CO'
def poe(nome,sec,L):
    AG=[X(lambda x:equipes.do_agente(x.of(EQ),roster.roster(x.c,x.org,x.project)[i],f'a{n}')) for n,(i,_) in enumerate(L)]
    T=[dict(apelido=f't{n}',nome=f'Passo {n}',descricao='Escreva sobre o prazo do pedido sem estoque: {pedido} '+d,agente=f'a{n}',saida=dict(itens=[dict(texto='mínimo de letras: 5',confere='regra',regra='minimo_letras',valor=5)]),**(dict(contexto=[f't{n-1}']) if n else {})) for n,(_,d) in enumerate(L)]
    e=op('importar',EQ,F=F,yaml=formato.texto(formato.canonica(dict(versao=1,nome=nome+'-'+S,entradas=[dict(nome='pedido',descricao='Pedido')],agentes=AG,tarefas=T))),reusar=True)['id'];em_uso(e);evo.within(F,OWNER,EQ,lambda x:x.save('equipe',dict(x.get('equipe',e),setor=sec)));return e
poe('escrita',A1,[(RED,rt('Notas do pedido')),(ESC,rt('Folheto sem a informação pedida')+co('trinta dias','Folheto com prazo de trinta dias')+co('rodapé','Folheto com prazo de trinta dias e rodapé')+co('Falta a fonte','Folheto com prazo de trinta dias, rodapé e fonte'))])
poe('parecer',B1,[(PAR,rt('Parecer favorável ao texto'))])
b=dict(voltas=2,tolerancia=0,horas=24,aceite='pessoa',risco='Médio',orquestrador='')
op('padrao',AR,F=F,setor=A1,itens='Traz o prazo “trinta dias”',revisores=[ESC,REV],**b);op('padrao',AR,F=F,setor=B1,itens='Traz a palavra “parecer”',revisores=[PAR,REV],**b)
i=idt(op('novo',AR,F=F,titulo='Folheto '+S,texto='SEGREDO-DO-PEDIDO',setor=A1,depois=B1)['trabalho']);t=espera(i,1,'Pessoa');V=hist(i,'parecer');assert len(V)==2 and not V[0]['passa'] and V[0]['faltou']==['Traz o prazo “trinta dias”'] and V[1]['passa'],V
assert t['parecer']['revisor']['id']==REV and t['entrega']['texto']=='Folheto com prazo de trinta dias' and t['parecer']['itens'][0]['achado'],t
ok('Defeito barrado com o item apontado, corrigido na volta e conferido por agente de outro modelo, que não escreveu')
try:decide(i,1,'aprovar',quem=OWNER);raise SystemExit('quem pediu decidiu')
except HTTPException as e:assert e.status_code==403
decide(i,1,'devolver','Falta o rodapé');t=espera(i,1,'Pessoa');assert 'rodapé' in t['entrega']['texto'] and 'trinta dias' in t['entrega']['texto'],t['entrega'];decide(i,1,'aprovar')
t=espera(i,2,'Chegada');assert 'SEGREDO-DO-PEDIDO' not in json.dumps(t['entrada']);decide(i,2,'reprovar','Falta a fonte');t=espera(i,1,'Pessoa');assert 'fonte' in t['entrega']['texto'],t['entrega'];decide(i,1,'aprovar');espera(i,2,'Chegada');decide(i,2,'aprovar')
t=espera(i,2,'Pessoa');assert t['parecer']['revisor']['id']==REV and t['parecer']['passa'];decide(i,2,'aprovar');assert linha(i)['estado']=='Concluído';ok('Devolução da pessoa, recusa de passagem com motivo, segundo setor com outra equipe e decisão final')
print('IDS',json.dumps(dict(B1=B1,PAR=PAR,REV=REV,b=b)))'''));ids=next(l for l in T1.splitlines() if l.startswith('IDS '))[4:]
    print(dentro(f'globals().update(json.loads({ids!r}))\n'+r'''
# Dispensa por política no motor real: pedido de dentro passa sem pessoa; o mesmo pedido, vindo de fora, não.
import gov116
op('padrao',AR,F=F,setor=B1,itens='Traz a palavra “parecer”',revisores=[PAR,REV],**dict(b,risco='Baixo'));k=op('except_',gov116.AREA,F=F,action=gov116.ACEITE,risk='*',where='*',klass='*',agent='*',sector='*',level=gov116.LEVELS[3],hours=1,reason='Pareceres simples do setor',lugar=B1,amostra=5)['id']
import access
Q=[p for p,f in X(lambda x:access.jobs(x.project)).items() if f=='Operações' and p!=OWNER][0];op('except_decide',gov116.AREA,who=Q,F=F,id=k,result='aprovar',note='De acordo');solto=0
def corre(**k_):
    i=X(lambda x:percurso.chega(x,'pessoa','Parecer '+S,'Peço um parecer sobre o texto',rota=[B1],**k_)[0]['id']);X(lambda x:percurso.comeca(x,percurso.trabalho(x,i,True),[B1],'pessoa'));end=time.time()+200
    while time.time()<end and linha(i)['estado']=='Andando' and tr(i)[1]['estado']!='Pessoa':time.sleep(.5)
    return i
for _ in range(5):
    j=corre()
    if linha(j)['estado']=='Concluído':solto=1;assert hist(j,'aceito sem pessoa');break
    m=tr(j)[1]['info']['pedido']['motivo'];assert 'amostra' in m,(m,tr(j)[1]['entrega'],tr(j)[1]['parecer']);decide(j,1,'aprovar')
assert solto;j=corre(externo=True);assert 'de fora' in tr(j)[1]['info']['pedido']['motivo'],tr(j)[1]['info'];ok('No motor real, pedido de dentro com exceção passa sem pessoa; vindo de fora espera uma pessoa')
'''))
    C=corpos(r);rev=[c for c in C if 'Confira a entrega item por item' in json.dumps(c,ensure_ascii=False)];jur=[c for c in C if 'Parecer favorável' in json.dumps(c,ensure_ascii=False) and c not in rev];assert len(rev)>=5 and jur and not any('SEGREDO-DO-PEDIDO' in json.dumps(c,ensure_ascii=False) for c in jur+rev),(len(rev),len(jur));ok(f'{len(C)} pedidos ao contrato, {len(rev)} de revisão; o pedido original não chegou ao segundo setor nem ao revisor')
print('percurso167 OK')
