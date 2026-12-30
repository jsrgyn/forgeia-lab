"""Etapa 144 · configuração por escopo, isolamento entre setores e compartilhamento. Em instância descartável de homologação.
Tabela de casos escrita à mão para cada parâmetro nos dois modos; equivalência com governança, custos, roteamento e ligações; leitura direta no banco, pelo serviço e pela API.
Uso: . ./engine.sh; python3 -B tests/escopos144.py <instância>"""
import sys
sys.path.insert(0,'tests')
from apoio123 import Instance
INSIDE=r'''
import json,time,uuid,os
from datetime import datetime,timedelta,timezone
from fastapi import HTTPException
from psycopg.types.json import Jsonb
import psycopg
import access,admin,arquivos,bindings82,connections,escolha,escopos as E,evo,fin112,gov116,mem107,obs103,people,perfis,rag81,roster,routing,sessao
from catalog import connect,dict_row
S=uuid.uuid4().hex[:5];ok=lambda t:print('·',t,flush=True);OWNER=os.environ['O'];CF,ES,AG=E.AREA,'Estrutura','Pessoas e agentes'
class Volta(Exception):pass
def tx(fn,p=None,w=None,keep=True):
    try:
        with connect() as db:
            c=db.cursor(row_factory=dict_row)
            if p:people.enter(c,p,w)
            r=fn(c)
            if p:assert c.execute('SELECT lab_person() p').fetchone()['p']==w,'a transação terminou em nome de outra pessoa'
            if not keep:raise Volta
            return r
    except Volta:return r
def no(code,part,fn):
    try:fn()
    except HTTPException as e:
        text=json.dumps(e.detail,ensure_ascii=False);assert e.status_code==code and part in text,(e.status_code,text);return text
    raise AssertionError('não recusou: '+part)
def crew(name):
    def go(c):
        F=people.create_factory(c,OWNER,name+' '+S,'Geral','Produto');P={'dono':OWNER}
        for n,f,r in (('Íris Paz','Autoria',['curador','operador']),('Noé Lima','Engenharia',['curador']),('Gil Costa','Operações',['operador']),('Nair Luz','QA',['curador'])):
            k=n.split()[0];P[k]=people.add_person(c,F,f'{n} {name[-3:]} {S}');people.link(c,F,P[k],f,lead=True,roles=r)
        return F,P
    return tx(go)
A,P=crew('Fábrica Pomar');B,Q=crew('Fábrica Lagoa')
def run(c,o,area=CF,who=OWNER,F=None,velho=False,**a):return admin.manage(c,F or A,who,admin.Operation(area=area,op=o,args=a,expected=-1 if velho else access.version(c)))
def op(o,area=CF,who=OWNER,F=None,velho=False,**a):
    r=tx(lambda c:run(c,o,area,who,F,velho,**a),F or A,who)
    if isinstance(r,dict) and r.get('ticket'):
        for j in (r,*r.get('outros',[])):rag81.schedule(F or A,j.get('runner',who),j).result(25)
    return r
org=lambda c:c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id']
unit=op('create',ES,kind='Unidade',name='Sede',owner=OWNER)['id']
mk=lambda n,boss,kind='Setor',up=None,**k:op('create',ES,kind=kind,name=n,parent=up or unit,owner=P[boss],**k)['id']
S1,S2,S3=mk('Colheita','Íris',substitute=P['Nair']),mk('Vendas','Noé'),mk('Arquivo','Gil');TEAM=mk('Turno da manhã','Gil','Equipe',S1)
ORQ=op('create',AG,name='Olívia',function='Líder técnico',level='Orquestrador',human=P['Noé'],node=S1,ativar=True)['id'];ORQ2=op('create',AG,name='Otto',function='Líder técnico',level='Orquestrador',human=P['Noé'],node=S2,ativar=True)['id']
ag=lambda n,node,boss=None:op('create',AG,name=n,function='Analista',human=P['Íris'],superior=boss or ORQ,node=node,ativar=True)['id']
ana,bia=ag('Ana',TEAM),ag('Bia',S2,ORQ2);solto=op('create',AG,name='Solto',function='Analista',human=P['Íris'],superior=ORQ)['id'];ok('Duas fábricas, três setores, uma equipe, dois orquestradores e três agentes')

# 1 · Tabela de casos. a, b e c são três valores; nos restritivos, a é o mais aberto e c o mais fechado.
V=dict(formato_data=tuple(E.DATAS),memoria=(True,False,False),memoria_direta=(True,False,False),delega=(True,False,False),saida=(9000,5000,2000),pedidos_minuto=(9,5,2),modelo=('m-a','m-b','m-c'),temperatura=(.1,.5,.9),idioma=('Português (Brasil)','Inglês','Espanhol'),persona=('p-a','p-b','p-c'),verboso=(True,False,True),
    teto=(500,100,20.5),voltas=(30,5,2),chamadas=(9,5,2),tokens=(9000,5000,2000),minutos=(9,5,2),gasto=(9,5.5,2),peca=(9,5.5,2),modelo_reserva=('m-a','m-b','m-c'),cache=(True,False,True),ferramentas=(['x','y','z'],['x','y'],['x']),classe=('Pessoal','Interna','Pública'),protege_ordem=('avisar','pedir pessoa','bloquear'),**{k:('avisar','corrigir uma vez','pedir pessoa') for k in ('protege_pessoal','protege_endereco','protege_citacao','protege_pronto','protege_marca')},autonomia=('executar após aprovação','sugerir','observar'),provedores=(['OpenAI','Anthropic','DeepSeek'],['Anthropic','OpenAI'],['OpenAI']))
assert set(V)==set(E.PARAMS)
AT=dict(I=('Instância',''),F=('Fábrica',''),E=('Lugar',unit),S=('Lugar',S1),Q=('Lugar',TEAM),O=('Orquestrador',ORQ),A=('Agente',ana),X=('Lugar',S2),T=('Tarefa','D77'))
# (o que cada nível guarda; ! fixa) → (valor, nível de onde vem). Lido para a agente Ana, no Turno da manhã, no setor Colheita.
ESPEC=[('',None,None),('F:a','a','F'),('I:a','a','I'),('F:a S:b','b','S'),('F:a S:b A:c','c','A'),('I:a A:c','c','A'),('F:a E:b O:c','c','O'),('F:a S:b Q:c','c','Q'),('F:a X:b','a','F'),('F:a! S:b A:c','a','F'),('I:a! F:b S:c','a','I'),('F:a S:b! Q:c A:c','b','S'),('S:b A:c T:a','a','T')]
RESTR=[('',None,None),('F:b','b','F'),('I:a','a','I'),('F:b S:c','c','S'),('F:c S:a','c','F'),('F:a S:b A:c','c','A'),('I:b A:a','b','I'),('F:b E:a O:c','c','O'),('F:c Q:b','c','F'),('F:b X:c','b','F'),('F:b! S:a','b','F'),('F:b! S:c','c','S'),('S:a A:b T:c','c','T')]
def put(c,spec,k):
    c.execute('DELETE FROM scope_settings')
    for x in spec.split():
        at,v=x.rstrip('!').split(':');level,target=AT[at];c.execute('INSERT INTO scope_settings(org,level,target,param,value,fixed,changed_by) VALUES(%s,%s,%s,%s,%s,%s,%s)',(E.NIL if at=='I' else org(c),level,target,k,Jsonb(V[k]['abc'.index(v)]),x.endswith('!'),OWNER))
native=E.native
def read(c,k,agent=ana,task=True):
    pool=roster.roster(c,org(c),A);steps=E.chain(c,org(c),A,'agente',agent,pool=pool)
    if task:steps=steps+[E.step('Tarefa','D77','D77')]
    return E.effective(c,org(c),A,steps,(k,))[k]
def same(k,v):return sorted(v) if isinstance(v,list) else v
def table(c):
    E.native=lambda *a,**k:{};n=0
    for k,spec in E.PARAMS.items():
        for text,want,at in (ESPEC if spec['modo']=='especifico' else [r for r in RESTR if spec['tipo']!='sim' or ':b' not in r[0]]):
            put(c,text,k);r=read(c,k);v=spec['padrao'] if want is None else same(k,V[k]['abc'.index(want)]);assert same(k,r['valor'])==(sorted(v) if isinstance(v,list) else v) and (AT[at]==(r['origem']['nivel'],r['origem']['alvo']) if at else r['origem'] is None),(k,text,r);n+=1
            assert bool(r['fixado'])==('!' in text)
        # Setor inativo: deixa de definir o que é preferência, e o que ele proibia continua proibido.
        put(c,'F:a S:c',k);c.execute('UPDATE nodes SET archived=true WHERE id=%s',(S1,));r=read(c,k);want='a' if spec['modo']=='especifico' else 'c';assert same(k,r['valor'])==same(k,V[k]['abc'.index(want)]) and r['niveis'][-1]['ativo'] is False,(k,r);c.execute('UPDATE nodes SET archived=false WHERE id=%s',(S1,))
        # Agente que muda de setor: passa a valer o do setor novo. Sem setor, vale o da fábrica.
        put(c,'F:a S:b X:c',k);assert same(k,read(c,k)['valor'])==same(k,V[k][1]);c.execute('UPDATE agent_nodes SET node=%s WHERE agent=%s',(S2,ana));assert same(k,read(c,k)['valor'])==same(k,V[k][2]),k
        c.execute('DELETE FROM agent_nodes WHERE agent=%s',(ana,));assert same(k,read(c,k)['valor'])==same(k,V[k][0]);c.execute('INSERT INTO agent_nodes(org,agent,node) VALUES(%s,%s,%s)',(org(c),ana,TEAM));n+=4
    E.native=native
    # Duas listas que não se contêm: vale só o que está nas duas. Vazio é vazio, não é "sem limite".
    for a,b,w in ((['x','y'],['y','z'],['y']),(['x'],['z'],[])):
        c.execute('DELETE FROM scope_settings');[c.execute("INSERT INTO scope_settings(org,level,target,param,value,changed_by) VALUES(%s,'Lugar',%s,'provedores',%s,%s)",(org(c),t,Jsonb(v),OWNER)) for t,v in ((unit,a),(S1,b))];assert read(c,'provedores')['valor']==w
    return n
n=tx(table,A,OWNER,keep=False);ok(f'{n} casos iguais ao esperado, em {len(V)} parâmetros')
def chefia(c):
    pool=roster.roster(c,org(c),A);nodes=E.tree(c);assert [s['nivel'] for s in E.chain(c,org(c),A,'agente',ana,pool=pool)]==['Instância','Fábrica','Lugar','Lugar','Lugar','Orquestrador','Agente'];assert E.chief(pool,nodes,pool[ana],TEAM)==ORQ and E.chief(pool,nodes,pool[bia],S2)==ORQ2
    assert [s['tipo'] for s in E.chain(c,org(c),A,'lugar',TEAM)]==['Instância','Fábrica','Escritório','Setor','Equipe'];r=E.effective(c,org(c),A,E.chain(c,org(c),A,'agente',ana,pool=pool))
    assert r['autonomia']['origem']['fonte']=='Cadastro do agente' and r['autonomia']['valor']==pool[ana]['autonomy'] and r['ferramentas']['valor']==[];return r
tx(chefia,A,OWNER,keep=False)

# 2 · Mudar pela mesma porta da tela: versão, valor, trava para baixo e quem pode.
def edits(c):
    ver=lambda tipo='fabrica',who=OWNER,**k:run(c,'ver',who=who,tipo=tipo,**k)
    def put(param,valor,tipo='fabrica',who=OWNER,fixo=False,o='definir',**k):return run(c,o,who=who,tipo=tipo,param=param,versao=ver(tipo,who,**k)['versao'],**(dict(valor=valor,fixo=fixo) if o=='definir' else {}),**k)
    par=lambda k,v:next(p for p in v['parametros'] if p['id']==k)
    old=ver()['versao'];put('temperatura',.5);no(409,'Outra pessoa mudou',lambda:run(c,'definir',tipo='fabrica',param='temperatura',versao=old,valor=.7));x=par('temperatura',ver('agente',id=ana));assert (x['texto'],x['origem'],x['quem'],x['muda'])==('0,5','Fábrica Fábrica Pomar '+S,people.label(A,OWNER),True),x
    for k,v,t in (('temperatura',9,'de 0 a 2'),('temperatura','1','de 0 a 2'),('voltas',1.5,'de 1 a 100'),('voltas',True,'de 1 a 100'),('idioma','Latim','opção da lista'),('ferramentas',['nada'],'opções da lista'),('modelo','nenhum','opção da lista'),('verboso','sim','ligado ou desligado'),('provedores','OpenAI','opções da lista')):no(422,t,lambda:put(k,v))
    no(422,'desconhecido',lambda:run(c,'definir',tipo='fabrica',param='senha',versao=ver()['versao'],valor=1));no(422,'onde ver',lambda:run(c,'ver',tipo='planeta'));no(404,'Lugar',lambda:ver('lugar',id=str(uuid.uuid4())));no(404,'Agente',lambda:ver('agente',id='x'));no(422,'orquestrador',lambda:ver('orquestrador',id=ana))
    put('voltas',5);no(422,'O nível acima permite até: 5',lambda:put('voltas',8,'lugar',id=S1));put('voltas',3,'lugar',id=S1);x=par('voltas',ver('agente',id=ana));assert x['valor']==3 and x['origem']=='Setor Colheita' and [n['texto'] for n in x['niveis']]==['5','3'],x
    put('voltas',2);x=par('voltas',ver('agente',id=ana));assert x['valor']==2,'um limite novo acima vale na próxima leitura'
    put('idioma','Inglês',fixo=True);x=par('idioma',ver('lugar',id=S1));assert not x['muda'] and x['motivo'].startswith('Fixado em Fábrica') and x['fixado']['quem']==people.label(A,OWNER),x;no(409,'está fixado',lambda:put('idioma','Espanhol','lugar',id=S1));put('idioma','Inglês');put('idioma','Espanhol','lugar',id=S1);assert par('idioma',ver('agente',id=ana))['valor']=='Espanhol'
    put('idioma',None,'lugar',o='limpar',id=S1);assert par('idioma',ver('agente',id=ana))['valor']=='Inglês';no(404,'Não há valor próprio',lambda:put('idioma',None,'lugar',o='limpar',id=S1))
    put('teto',300,'orquestrador',id=ORQ);x=par('teto',ver('agente',id=ana));assert x['texto']=='300,00 BRL' and x['origem']=='Orquestrador Olívia',x;assert par('teto',ver('agente',id=bia))['texto']=='Sem limite'
    acts=[r['action'] for r in c.execute("SELECT action FROM admin_log WHERE area=%s ORDER BY seq",(CF,))];assert acts.count('definir')>=7 and 'limpar' in acts
    put('verboso',True,'instancia');assert par('verboso',ver('agente',id=ana))['origem']=='Instância'
tx(edits,A,OWNER,keep=False)
# Perfil que só consulta: a transação dele nem grava.
no(403,'',lambda:op('definir',who=P['Gil'],tipo='fabrica',param='voltas',versao=0,valor=1))
# Perfil que edita e executa em Agentes, mas sem Gerenciar modelo: a tela esconde os botões e o servidor recusa cada gravação.
def editor(c):
    import matriz
    c.execute("INSERT INTO profiles(id,name,summary,scope,grants,base,created_by,changed_by) VALUES(%s,%s,'','fabrica',%s,'operador',%s,%s)",('p-ed-'+S,'Edita '+S,Jsonb({k:list(v) for k,v in matriz.old_grants('Operador').items()}),OWNER,OWNER))
    perfis.assign(c,org(c),A,P['Gil'],['p-ed-'+S],{});people.enter(c,A,P['Gil']);v=run(c,'ver',who=P['Gil'],tipo='fabrica');assert not v['permissao']['gravar']
    for o,a in (('definir',dict(tipo='fabrica',param='voltas',versao=v['versao'],valor=1)),('limpar',dict(tipo='fabrica',param='voltas',versao=v['versao'])),('origem',dict(item='base:x',setor=S1)),('compartilhar',dict(item='base:x',para=S2,motivo='Motivo claro',dias=3)),('decidir',dict(id=S1,aprovar=True)),('encerrar',dict(id=S1))):no(403,'Gerenciar modelo',lambda:run(c,o,who=P['Gil'],**a))
    assert P['Gil'] not in E.able(c,A,[P['Gil']])
tx(lambda c:(editor(c),people.enter(c,A,OWNER)),A,OWNER,keep=False)
# O valor da instância é um só: duas fábricas ao mesmo tempo não perdem a gravação uma da outra.
import threading
vI=lambda F:op('ver',F=F,tipo='instancia')['versao'];v1,v2=vI(A),vI(B);res=[];held=threading.Event()
def first(c):run(c,'definir',tipo='instancia',param='voltas',versao=v1,valor=9);held.set();time.sleep(1)
th=threading.Thread(target=lambda:tx(first,A,OWNER));th.start();held.wait(5);no(409,'Outra pessoa mudou',lambda:op('definir',F=B,tipo='instancia',param='voltas',versao=v2,valor=8));th.join();op('limpar',tipo='instancia',param='voltas',versao=vI(A))
# A instância vale para as duas fábricas, e só administrador grava. Quem cuida de um setor muda só o dele e lê o que vem de cima.
def limited(c):
    c.execute("INSERT INTO scope_settings(org,level,target,param,value,changed_by) VALUES(%s,'Fábrica','','voltas','7',%s)",(org(c),OWNER));perfis.assign(c,org(c),A,P['Íris'],['resp-setor'],{'resp-setor':[S1]});people.enter(c,A,P['Íris'])
    v=run(c,'ver',who=P['Íris'],tipo='lugar',id=S1);x=next(p for p in v['parametros'] if p['id']=='voltas');assert x['valor']==7 and x['origem'].startswith('Fábrica') and x['muda'] and not v['admin'],x
    run(c,'definir',who=P['Íris'],tipo='lugar',id=S1,param='voltas',versao=v['versao'],valor=4);v=run(c,'ver',who=P['Íris'],tipo='agente',id=ana);assert next(p for p in v['parametros'] if p['id']=='voltas')['valor']==4
    no(404,'Lugar',lambda:run(c,'ver',who=P['Íris'],tipo='lugar',id=S2));no(403,'não muda este nível',lambda:run(c,'definir',who=P['Íris'],tipo='fabrica',param='voltas',versao=run(c,'ver',who=P['Íris'],tipo='fabrica')['versao'],valor=1));no(403,'não muda este nível',lambda:run(c,'definir',who=P['Íris'],tipo='instancia',param='voltas',versao=run(c,'ver',who=P['Íris'],tipo='instancia')['versao'],valor=1))
    # Direto no banco, com a identidade dela: nem a fábrica nem o outro setor aceitam gravação.
    people.enter(c,A,P['Íris']);access.gate(c,A,P['Íris'],'agentes',True)
    for level,target,o in (('Fábrica','',org(c)),('Lugar',S2,org(c)),('Instância','',E.NIL)):
        try:
            with c.connection.transaction():c.execute("INSERT INTO scope_settings(org,level,target,param,value,changed_by) VALUES(%s,%s,%s,'classe','\"Interna\"',%s)",(o,level,target,P['Íris']))
        except psycopg.Error:continue
        raise AssertionError('o banco deixou gravar em '+level)
tx(lambda c:(limited(c),people.enter(c,A,OWNER)),A,OWNER,keep=False);ok('Definir, travar para baixo, voltar a herdar e recusas, pela porta e no banco')

# 3 · Módulos ligados: sem configuração, nada muda; com ela, o resultado é o da regra equivalente que já existia.
def gov(c):
    x=evo.Ctx(c,org(c),A,OWNER,gov116.AREA,{},0,admin.log);grid=[(a,k,g) for a in gov116.ACTIONS if a!=gov116.LER for k in gov116.CLASSES for g in ('',ana,bia)];base={q:gov116.decide(x,*q)['nivel'] for q in grid};n=0
    for L in gov116.LEVELS:
        # Ação sem política nenhuma continua negada: a configuração só restringe, não abre.
        c.execute('DELETE FROM scope_settings');rule=dict({f:'*' for f in gov116.FIELDS},id='r',name='Regra',level=L,daily=None);want={q:gov116.decide(x,*q,extra=[rule])['nivel'] if base[q]!='observar' else 'observar' for q in grid}
        c.execute('DELETE FROM scope_settings');c.execute("INSERT INTO scope_settings(org,level,target,param,value,changed_by) VALUES(%s,'Fábrica','','autonomia',%s,%s)",(org(c),Jsonb(L),OWNER));got={q:gov116.decide(x,*q)['nivel'] for q in grid};assert got==want,[(q,got[q],want[q]) for q in grid if got[q]!=want[q]][:5];n+=len(grid)
        c.execute('DELETE FROM scope_settings');c.execute("INSERT INTO scope_settings(org,level,target,param,value,changed_by) VALUES(%s,'Lugar',%s,'autonomia',%s,%s)",(org(c),S1,Jsonb(L),OWNER));got={q:gov116.decide(x,*q)['nivel'] for q in grid};assert all(got[q]==(want if q[2]==ana else base)[q] for q in grid)
    # Ler com ferramenta liberada não é agir: a autonomia baixa não o impede, e uma política própria ainda o impede.
    c.execute('DELETE FROM scope_settings');c.execute("INSERT INTO scope_settings(org,level,target,param,value,changed_by) VALUES(%s,'Fábrica','','autonomia','\"observar\"',%s)",(org(c),OWNER));assert gov116.decide(x,gov116.LER,'Interna',ana)['nivel']==gov116.LEVELS[3] and gov116.decide(x,gov116.LER,'Interna',ana,extra=[dict({f:'*' for f in gov116.FIELDS},id='r',name='Regra',level='observar',daily=None)])['nivel']=='observar'
    c.execute('DELETE FROM scope_settings');assert {q:gov116.decide(x,*q)['nivel'] for q in grid}==base
    c.execute("INSERT INTO scope_settings(org,level,target,param,value,changed_by) VALUES(%s,'Lugar',%s,'classe','\"Interna\"',%s)",(org(c),S1,OWNER));a=next(k for k in gov116.ACTIONS);assert gov116.decide(x,a,'Pessoal',ana)['nivel']==gov116.LEVELS[0] and gov116.decide(x,a,'Interna',ana)['nivel']==base[a,'Interna',ana] and gov116.decide(x,a,'Pessoal',bia)['nivel']==base[a,'Pessoal',bia]
    return n
ok(f"Governança: {tx(gov,A,OWNER,keep=False)} decisões iguais às da política equivalente")
def cost(c):
    x=evo.Ctx(c,org(c),A,OWNER,fin112.AREA,{},0,admin.log);call=lambda agent,money,code='':dict(ts=time.time(),scope=dict(Agente=agent,Tarefa=code,**{'Organização':A}),money=dict(BRL=money),tokens=1,calls=1,seconds=1,unknown=0);rows=[call(ana,6),call(ORQ,3),call(bia,50),dict(call(ana,500),ts=time.time()-70*86400)]
    est=lambda m:dict(money=None if m is None else dict(BRL=m),tokens=1,calls=1,seconds=1);room=lambda agent,m,code='':fin112.room(x,dict(Agente=agent,Tarefa=code,**{'Organização':A}),est(m),rows=rows)[0]
    assert not room(ana,999) and not room(ana,None);n=0
    # Mesmo ponto de recusa do limite por agente que já existia, e do limite por fábrica.
    for level,target,scope,key,agent,spent in (('Agente',ana,'Agente',ana,ana,6),('Fábrica','','Organização','*',ana,59)):
        for m in (.5,4,4.01,41,41.01,900):
            c.execute('SAVEPOINT s');x._cache.clear();x.save('limite',dict(id='l1',scope_=scope,key=key,period='mês',currency='BRL',money=spent+4.0,tokens=None,calls=None,seconds=None,alert=80,strict=True,active=True));a=bool(room(agent,m));c.execute('ROLLBACK TO s');x._cache.clear()
            c.execute('DELETE FROM scope_settings');c.execute("INSERT INTO scope_settings(org,level,target,param,value,changed_by) VALUES(%s,%s,%s,'teto',%s,%s)",(org(c),level,target,Jsonb(spent+4),OWNER));b=bool(room(agent,m));assert a==b==(m>4),(level,m,a,b);n+=1
    # Um saldo por nível: o do setor soma a equipe e o orquestrador dele, e não soma o outro setor.
    c.execute('DELETE FROM scope_settings');c.execute("INSERT INTO scope_settings(org,level,target,param,value,changed_by) VALUES(%s,'Lugar',%s,'teto','10',%s),(%s,'Orquestrador',%s,'teto','10',%s)",(org(c),S1,OWNER,org(c),ORQ,OWNER));r=(room(ana,1),room(ana,1.5),room(bia,900));assert r[0]=='' and 'Setor Colheita' in r[1] and r[2]=='',r;c.execute("UPDATE scope_settings SET value='9.5' WHERE level='Orquestrador'");assert 'Olívia' in room(ana,1) and not room(ana,.4),'o teto do orquestrador soma o gasto dele e o de quem ele orquestra';assert 'desconhecido' in room(ana,None)
    return n+4
ok(f'Custos: {tx(cost,A,OWNER,keep=False)} saldos conferidos, com o mesmo ponto de recusa')
def route(c):
    prof={k:dict(embeddings=False,profile='Programação',connection='fake') for k in ('p1','p2')};rule=lambda rules:dict(name='x',mode='Preferência ordenada',budget=9,quota=9,quality=0,cost=0,latency=0,timeout=5,local='Sim',choices=['p1','p2'],rules=rules,revoked=[],until={},spent=0,holds={},calls=0);pick=lambda rules,**req:escolha.pela_politica(rule(rules),prof,{},dict(data='Sintética',**req),True,time.time())
    assert E.routed(c,org(c),A,ana)=={}
    # O modelo definido em um nível escolhe o mesmo que a regra daquele nível escolheria, e as regras mais específicas continuam na frente.
    for level,target,k in (('Fábrica','','Fábrica'),('Lugar',S1,'Setor'),('Agente',ana,'Agente')):
        c.execute('DELETE FROM scope_settings');c.execute("INSERT INTO scope_settings(org,level,target,param,value,changed_by) VALUES(%s,%s,%s,'modelo','\"p2\"',%s)",(org(c),level,target,OWNER));req=E.routed(c,org(c),A,ana);assert pick({},**req)==pick({k:['p2']})==dict(status='Selecionado',selected='p2',scope=k,rejected={},scores={}),(k,req);assert pick({'Etapa':['p1']},**req)==pick({'Etapa':['p1'],k:['p2']})
    c.execute("INSERT INTO scope_settings(org,level,target,param,value,changed_by) VALUES(%s,'Fábrica','','provedores','[\"Modelo local\"]',%s)",(org(c),OWNER));r=pick({},**E.routed(c,org(c),A,ana));assert r['selected'] is None and set(r['rejected'].values())=={'Provedor não permitido neste lugar'},r
    # Fixado acima: nem regra de sessão, nem escolha de quem pede, passam na frente. Sem agente informado, vale a fábrica.
    c.execute('DELETE FROM scope_settings');c.execute("INSERT INTO scope_settings(org,level,target,param,value,fixed,changed_by) VALUES(%s,'Fábrica','','modelo','\"p2\"',true,%s)",(org(c),OWNER));req=E.routed(c,org(c),A,'');r=pick({'Sessão':['p1'],'Agente':['p1']},session='p1',agent='p1',**req);assert (r['selected'],r['scope'])==('p2','Configuração fixada'),r
    c.execute("UPDATE scope_settings SET value='\"p9\"'");r=pick({},**E.routed(c,org(c),A,''));assert r['selected'] is None and r['rejected']=={'p9':'Fora da lista autorizada'},r
tx(route,A,OWNER,keep=False)
# Persona fixada na fábrica: o cadastro do agente recusa outra. Quem não pode usar a ferramenta não trava a fila.
def fixed(c):
    real=(roster.serves,roster.work,E.value,E.allows_tools);pool={i:dict(id=i,function='Teste',level='Executor',status='Ativo',validated=True,capacity=1,priority=p,tools=['t'],scope=A,name=i,code=i,version=1,service='') for i,p in (('um',9),('dois',1))}
    old=roster.roster
    try:
        roster.roster=lambda *a:pool;roster.serves=lambda c,r:None;roster.work=lambda c:[];E.allows_tools=lambda c,o,p,a,t:['t'] if a=='um' else [];assert roster.dispatch(c,A,'Teste')[0]['agent']=='dois'
    finally:roster.roster=old;roster.serves,roster.work,E.value,E.allows_tools=real
tx(fixed,A,OWNER,keep=False)
# Quem tem alcance de um setor e pode chamar modelo: a conta da fábrica entra inteira, sem aparecer para a pessoa.
def partial(c):
    x=evo.Ctx(c,org(c),A,OWNER,fin112.AREA,{},0,admin.log);x.save('reserva',dict(kind_='inferência',provider='P',item='i',scope={'Organização':A,'Agente':bia},est=dict(money=dict(BRL=95),tokens=1,calls=1,seconds=1),used=None,measure='',ts=time.time(),until=time.time()+99,state='Reservada',key='',rework=False,charged=None),'reservar saldo')
    c.execute("INSERT INTO scope_settings(org,level,target,param,value,changed_by) VALUES(%s,'Fábrica','','teto','100',%s)",(org(c),OWNER));perfis.assign(c,org(c),A,P['Nair'],['resp-setor'],{'resp-setor':[S1]});people.enter(c,A,P['Nair']);access.gate(c,A,P['Nair'],'agentes',False);assert access.confined(c)
    y=evo.Ctx(c,org(c),A,P['Nair'],fin112.AREA,{},0,admin.log);assert not fin112.ledger(y) and len(fin112.whole(y))==1;assert 'passaria do teto' in fin112.room(y,dict(Agente=ana,**{'Organização':A}),dict(money=dict(BRL=6),tokens=1,calls=1,seconds=1))[0]
tx(lambda c:(partial(c),people.enter(c,A,OWNER)),A,OWNER,keep=False)
# No chat, o agente responde com a configuração do cadastro dele, e não com o apelido da sala.
def talk(c):
    import chat110
    go=lambda o,**a:run(c,o,chat110.AREA,**a);R=go('create',name='Sala do ensaio',kind='Direta')['id'];go('agent',room=R,handle='Especialista',agent=ana);say=lambda t:go('post',room=R,text='@Especialista '+t)['respostas'][0]['situacao'];before=say('qual o prazo da colheita?')
    last=lambda:c.execute("SELECT info FROM admin_log WHERE area=%s AND tipo='requisicao' ORDER BY seq DESC LIMIT 1",(obs103.AREA,)).fetchone()['info'];assert last()['refs']['agente']==ana and last()['status']!='recusada',(before,last()['reason'])
    c.execute("INSERT INTO scope_settings(org,level,target,param,value,changed_by) VALUES(%s,'Lugar',%s,'autonomia','\"observar\"',%s)",(org(c),S1,OWNER));r=say('e agora, qual o prazo?');assert r=='Só observa, por Setor Colheita',r;c.execute("UPDATE scope_settings SET param='teto',value='0'");say('e o prazo de novo?');z=last();assert z['refs']['agente']==ana and z['refs']['apelido']=='Especialista' and z['status']=='recusada' and 'Setor Colheita' in z['reason'],z
tx(talk,A,OWNER,keep=False);ok('Fixado vence sessão, conta inteira para alcance limitado, ferramenta vetada não trava a fila e chat usa o cadastro do agente')
# Ferramentas: o cadastro do agente não passa do que os níveis acima permitem.
def tools(c):
    c.execute("INSERT INTO scope_settings(org,level,target,param,value,changed_by) VALUES(%s,'Lugar',%s,'ferramentas','[\"t1\",\"t2\"]',%s),(%s,'Fábrica','','ferramentas','[\"t2\",\"t3\"]',%s)",(org(c),S1,OWNER,org(c),OWNER));assert E.allows_tools(c,org(c),A,ana,['t1','t2','t3'])==['t1','t3'] and E.allows_tools(c,org(c),A,bia,['t2','t3'])==[] and E.allows_tools(c,org(c),A,bia,['t1'])==['t1']
tx(tools,A,OWNER,keep=False);ok('Roteamento e ferramentas ligados à mesma conta')

# 4 · Um item de cada tipo no setor Colheita, um da fábrica inteira, e quem lê.
def memo(subject,setor='',F=None,who=OWNER,rev=None,**k):
    i=op('propose',mem107.AREA,who=who,F=F,kind='longo prazo',scope='Projeto',subject=subject,text=subject+': colher antes do sol forte.',origin='Reunião',reviewer=rev or P['Noé'],**(dict(setor=setor) if setor else {}),**k)['id'];v=op('ver',mem107.AREA,who=rev or P['Noé'],F=F,id=i)['versao'];op('review',mem107.AREA,who=rev or P['Noé'],F=F,id=i,versao=v,result='aprovar',note='Conferi');return i
no(422,'setor ativo',lambda:memo('Sem setor assim',setor=unit));no(422,'não pertence a um setor',lambda:op('propose',mem107.AREA,kind='longo prazo',scope='Pessoal',subject='Minha nota',text='Só minha nota de teste.',origin='Reunião de ensaio',reviewer=P['Noé'],setor=S1))
MS,MG,MB=memo('Colheita das uvas',S1),memo('Colheita das maçãs'),memo('Colheita das peras',F=B,rev=Q['Noé'])
def publish(slug,text):d=op('draft','Biblioteca editorial',document=dict(slug=slug,folder='Manuais',title=slug,kind='Manual',priority=3,markdown=text,rag={}),base=0);return op('approve','Biblioteca editorial',who=P['Noé'],id=d['id'])
publish('guia-da-colheita','# Prazo\n\nA colheita das uvas dura quarenta dias.')
BASE=op('wizard','Conhecimento · RAG',name='Guia da colheita',description='',owner=P['Íris'],sensitivity='Interna',retention=365,chave='b1')['alias'];op('incluir','Conhecimento · RAG',who=P['Íris'],alias=BASE,documento='guia-da-colheita')
CON=op('create','IA · Conexões',provider='OpenAI',account='conta-colheita',teto=5,expires='2030-01-01');CON=tx(lambda c:next(k for k,v in connections.records(c).items() if v['account']=='conta-colheita'),A,OWNER)
def entrega(c):
    raw=b'Uvas: 40 caixas\n';h=arquivos.guarda(c,org(c),raw);i,_=arquivos.registra(c,org(c),nome='uvas.txt',formato='TXT',tamanho=len(raw),hash=h,origem=dict(de='envio'),chave='t144-'+S,autor=OWNER,node=TEAM);return str(c.execute('SELECT grupo FROM files WHERE id=%s',(i,)).fetchone()['grupo'])
FILE=tx(entrega,A,OWNER)
for item in ('base:'+BASE,'conexao:'+CON):op('origem',item=item,setor=S1)
no(409,'já está assim',lambda:op('origem',item='base:'+BASE,setor=S1));no(404,'indisponível',lambda:op('origem',item='memoria:'+MB,setor=S1))
# Base obrigatória fora do alcance do agente bloqueia o trabalho, com o motivo. Antes ela só sumiria da lista.
l=op('bind','Conhecimento e RAG',who=P['Íris'],alias=BASE,agent='',wide=True,scope='Agente',target=bia,mode='Obrigatório',priority=50,reason='Regra obrigatória')['id'];op('approve','Conhecimento e RAG',who=P['Noé'],alias=BASE,id=l)
must=lambda a:tx(lambda c:bindings82.resolve(c,org(c),A,OWNER,a,'Quantos dias dura a colheita das uvas?','o-'+uuid.uuid4().hex),A,OWNER);no(409,'base obrigatória Guia da colheita é de outro setor',lambda:must(bia))
op('revoke','Conhecimento e RAG',who=P['Noé'],alias=BASE,id=l);ok('Base obrigatória de outro setor bloqueia e diz qual é')
for t,k in (('Agente',bia),('Agente',ana)):
    l=op('bind','Conhecimento e RAG',who=P['Íris'],alias=BASE,agent='',wide=True,scope=t,target=k,mode='Automático',reason='Consulta prazos')['id'];op('approve','Conhecimento e RAG',who=P['Noé'],alias=BASE,id=l)
IT=dict(memoria=MS,base=BASE,conexao=CON,entrega=FILE);RAW=dict(memoria="SELECT count(*) n FROM conteudo107 WHERE id=%s",base='SELECT count(*) n FROM rag81 WHERE alias=%s',conexao="SELECT count(*) n FROM admin_log WHERE area='IA · Conexões' AND info->'item'->>'id'=%s",entrega='SELECT count(*) n FROM files WHERE grupo::text=%s')
ASK='Quantos dias dura a colheita das uvas?'
def sees(agent):
    """O mesmo item por quatro caminhos: tabela, memória lembrada, busca do agente e tela."""
    def go(c):
        o=org(c)
        with E.como_agente(c,agent):raw={k:c.execute(q,(IT[k],)).fetchone()['n']>0 for k,q in RAW.items()};[c.execute(f'SELECT count(*) FROM {t}') for t in ('file_requests','file_events','file_blobs','admin_log')];fn={k:E.seen(c,agent,k,IT[k]) for k in ('memoria','base','conexao')}
        assert all(raw[k]==fn[k] for k in fn),(raw,fn)
        lem=mem107.recall(evo.Ctx(c,o,A,OWNER,mem107.AREA,dict(query='Colheita das uvas',agente=agent),0,admin.log))['memorias'];assert (MS in [m['id'] for m in lem if isinstance(m,dict)])==raw['memoria'],lem
        # O motor monta o contexto com quem pediu vendo tudo: o agente só recebe a memória e a conexão do setor dele.
        import motor
        X=evo.Ctx(c,o,A,OWNER,motor.AREA,{},0,admin.log);do_motor=motor.lembra(X,dict(audit=[dict(agent=agent)],payload=dict(entrada=dict(objetivo='Colheita das uvas'))),'Interna');assert any('uvas' in s_ for s_,*_ in do_motor)==raw['memoria'],do_motor
        assert connections.reaches(X,connections.get(c,CON),agent)==raw['conexao']
        ativo=agent in rag81.agents(c,o,A);assert ativo or agent==solto,'agente do ensaio fora do grupo ativo'
        got=bindings82.resolve(c,o,A,OWNER,agent,ASK,'t-'+uuid.uuid4().hex) if ativo else None;assert any('quarenta dias' in json.dumps(p,ensure_ascii=False) for p in (got or {}).get('parts',[]))==(raw['base'] and agent in (ana,bia)),got
        with E.como_agente(c,agent):assert (CON in connections.records(c))==raw['conexao']
        v=run(c,'visao',id=agent);ids={(i['tipo'],i['id']) for i in v['itens']};assert {k:(k,IT[k]) in ids for k in IT}==raw,(ids,raw);assert ('memoria',MG) in ids and ('memoria',MB) not in ids
        assert sum(v['fora'].values())>=sum(not b for b in raw.values());return raw
    return tx(go,A,OWNER)
Y,N=dict.fromkeys(IT,True),dict.fromkeys(IT,False);assert sees(ana)==Y and sees(bia)==N and sees(solto)==N;ok('Memória, base, conexão e entrega: o setor lê, o outro setor e o agente sem setor não')
row=lambda a:next(x for x in op('lista','Conhecimento e RAG',filtros=dict(agente=a))['itens'] if x['base']==BASE);assert 'outro setor' in row(bia)['aviso'] and not row(ana)['aviso']
no(403,'outro setor',lambda:tx(lambda c:rag81.search(c,org(c),A,OWNER,rag81.states(c,org(c),A)[BASE],dict(agent=bia,question=ASK)),A,OWNER))

# 5 · Compartilhar: pedido, quem decide, prazo e fim. Vale na leitura seguinte.
ask=lambda k,who=OWNER,**a:op('compartilhar',who=who,**{**dict(item=k+':'+IT[k],para=S2,motivo='Vendas responde sobre a colheita',dias=10),**a})
# Quem responde pelo setor, mas só consulta agentes, não aparece como quem decide: a porta recusaria a decisão.
no(409,'Ninguém além de você',lambda:ask('memoria'))
tx(lambda c:[perfis.assign(c,org(c),A,P[n],['resp-setor','curador','operador'],{'resp-setor':[s]}) for n,s in (('Íris',S1),('Nair',S1),('Noé',S2))],A,OWNER)
for a,t in ((dict(para=S1),'outro setor ativo'),(dict(para=unit),'outro setor ativo'),(dict(motivo='x'),'de 5 a 300'),(dict(dias=0),'de 1 a 365'),(dict(dias=999),'de 1 a 365'),(dict(dias=True),'de 1 a 365')):no(422,t,lambda:ask('base',**a))
no(404,'não pertence a um setor',lambda:op('compartilhar',item='memoria:'+MG,para=S2,motivo='Não precisa disso',dias=3))
k=ask('memoria')['id'];assert sees(bia)==N,'pedido não abre nada';no(409,'Já existe um pedido',lambda:ask('memoria'));no(403,'Quem pediu não aprova',lambda:op('decidir',id=k,aprovar=True));no(403,'quem responde por Colheita',lambda:op('decidir',who=P['Noé'],id=k,aprovar=True))
v=op('setor',who=P['Íris'],id=S1);l=next(x for x in v['partilhas'] if x['id']==k);assert l['decide'] and l['situacao']=='Aguardando' and not next(x for x in op('setor',id=S1)['partilhas'] if x['id']==k)['decide']
op('decidir',who=P['Íris'],id=k,aprovar=True);assert sees(bia)==dict(N,memoria=True);no(409,'já foi decidido',lambda:op('decidir',who=P['Íris'],id=k,aprovar=False,nota='Mudei de ideia'));op('encerrar',who=P['Noé'],id=k);assert sees(bia)==N;ok('Pedido, aprovação por outra pessoa e fim valendo na leitura seguinte')
r=ask('base')['id'];no(422,'por que recusou',lambda:op('decidir',who=P['Nair'],id=r,aprovar=False));op('decidir',who=P['Nair'],id=r,aprovar=False,nota='Ainda em revisão');assert sees(bia)==N;ids=[]
for t in IT:i=ask(t)['id'];op('decidir',who=P['Nair'],id=i,aprovar=True);ids.append(i)
assert sees(bia)==Y and sees(solto)==N and not row(bia)['aviso']
# Pedido do setor que quer receber, feito por quem responde pela origem: quem pede não decide.
for i in ids:op('encerrar',id=i)
i=ask('memoria',who=P['Íris'])['id'];no(403,'Quem pediu não aprova',lambda:op('decidir',who=P['Íris'],id=i,aprovar=True));op('decidir',who=P['Nair'],id=i,aprovar=True);op('encerrar',id=i)
# Setor com uma só pessoa que responde por tudo: a recusa diz o que fazer.
def alone(c):c.execute('UPDATE nodes SET owner_name=%s,substitute=NULL WHERE id=ANY(%s)',(OWNER,[uuid.UUID(S1),uuid.UUID(unit)]));no(409,'Escolha um substituto',lambda:run(c,'compartilhar',item='base:'+BASE,para=S2,motivo='Vendas responde',dias=3))
tx(alone,A,OWNER,keep=False)
# Prazo: vence sem ninguém mexer. No banco, prazo e autoria não mudam e nada é apagado.
def curto(c,state='Aguardando',by=None,dec=None):k=uuid.uuid4();c.execute("INSERT INTO sector_shares(org,id,kind,item,from_node,to_node,reason,until,state,asked_by,decided_by) VALUES(%s,%s,'conexao',%s,%s,%s,'Prazo de ensaio',now()+interval '3 seconds',%s,%s,%s)",(org(c),k,CON,S1,S2,state,by or P['Íris'],dec));return str(k)
def forge(fn,who=OWNER,F=None):
    try:tx(fn,F or A,who)
    except psycopg.errors.InsufficientPrivilege:return
    raise AssertionError('o banco aceitou um registro em nome de outra pessoa')
# Ninguém pede nem decide por outra pessoa, nem cria já aprovado, mesmo escrevendo direto no banco.
forge(curto);forge(lambda c:curto(c,'Ativo',OWNER,P['Nair']));k=tx(curto,A,P['Íris']);sign=lambda c:c.execute("UPDATE sector_shares SET state='Ativo',decided_by=%s,decided=now() WHERE id=%s",(P['Nair'],k));forge(sign);tx(sign,A,P['Nair'])
def lift(c):c.execute("INSERT INTO scope_settings(org,level,target,param,value,changed_by) VALUES(%s,'Fábrica','','verboso','true',%s)",(org(c),P['Íris']));c.execute("UPDATE scope_settings SET org=%s,level='Instância' WHERE param='verboso' AND level='Fábrica'",(E.NIL,))
forge(lift,P['Íris'])
one=lambda a:tx(lambda c:E.seen(c,a,'conexao',CON),A,OWNER);assert one(bia);time.sleep(3.2);assert not one(bia) and next(x for x in op('setor',id=S1)['partilhas'] if x['id']==k)['situacao']=='Vencido'
def firm(sql,*v):
    try:tx(lambda c:c.execute(sql,v),A,OWNER)
    except psycopg.Error:return
    raise AssertionError('o banco aceitou: '+sql)
firm("UPDATE sector_shares SET until=now()+interval '9 days' WHERE id=%s",k);firm("UPDATE sector_shares SET state='Ativo' WHERE id=%s",r);firm('DELETE FROM sector_shares WHERE id=%s',k);firm("INSERT INTO sector_shares(org,id,kind,item,from_node,to_node,reason,until,state,asked_by,decided_by) SELECT org,gen_random_uuid(),kind,item,from_node,to_node,reason,now()+interval '1 day','Ativo',asked_by,asked_by FROM sector_shares WHERE id=%s",k);ok('Prazo vencido, recusa e registro que não muda')
# O agente que muda de setor passa a ler o do setor novo, na hora.
def moves(c):
    c.execute('UPDATE agent_nodes SET node=%s WHERE agent=%s',(S1,bia));assert E.seen(c,bia,'memoria',MS);c.execute('UPDATE agent_nodes SET node=%s WHERE agent=%s',(S2,ana));assert not E.seen(c,ana,'memoria',MS)
tx(moves,A,OWNER,keep=False)
# Soltar para a fábrica inteira é de quem responde pelo setor, e encerra o que estava aberto.
no(403,'Só quem',lambda:op('origem',who=P['Noé'],item='memoria:'+MS,setor=''));i=ask('memoria')['id'];op('origem',who=P['Íris'],item='memoria:'+MS,setor='');assert sees(solto)==dict(N,memoria=True) and next(x for x in op('setor',id=S1)['partilhas'] if x['id']==i)['situacao']=='Encerrado';op('origem',item='memoria:'+MS,setor=S1);assert sees(solto)==N
# Agente não corrige arquivo de outro setor.
def fix(c):
    f=c.execute('SELECT * FROM files WHERE grupo::text=%s',(FILE,)).fetchone();return arquivos.trabalha(c,A,org(c),dict(arquivo=f['id'],agente=bia,id=uuid.uuid4(),texto='trocar "a" por "b"',autor=OWNER))
no(409,'de outro setor',lambda:tx(fix,A,OWNER,keep=False));ok('Mudar de setor, soltar para a fábrica e correção de arquivo')

# 6 · Fábrica A e fábrica B: pelo serviço, pela API com cookie e no banco com a identidade de B.
def other(c):
    n={t:c.execute(f'SELECT count(*) n FROM {t}').fetchone()['n'] for t in ('scope_settings','item_homes','sector_shares','rag81','files')};n['memoria']=c.execute('SELECT count(*) n FROM conteudo107 WHERE id=%s',(MS,)).fetchone()['n'];return n
op('definir',tipo='fabrica',param='voltas',versao=op('ver',tipo='fabrica')['versao'],valor=6);assert not any(tx(other,B,OWNER).values()),tx(other,B,OWNER);a=tx(other,A,OWNER);assert a['scope_settings']==1 and a['item_homes']==3 and a['sector_shares']>5
no(404,'Setor',lambda:op('setor',F=B,id=S1));no(404,'Agente',lambda:op('visao',F=B,id=ana));no(404,'Lugar',lambda:op('ver',F=B,tipo='lugar',id=S1));no(404,'',lambda:op('encerrar',F=B,id=k));assert next(p for p in op('ver',F=B,tipo='fabrica')['parametros'] if p['id']=='voltas')['origem']=='Padrão da plataforma'
def jar(c):people.system(c);out={};[out.update({n:(s:=sessao.start(c,p,F,0,'teste'),sessao.csrf(s))}) for n,p,F in (('dona',OWNER,A),('iris',P['Íris'],A),('vizinha',Q['Íris'],B))];return out
print('DADOS '+json.dumps(dict(A=A,B=B,S1=S1,S2=S2,ana=ana,bia=bia,MS=MS,BASE=BASE,J=tx(jar))));print('escopos144 OK')
'''
t=Instance(sys.argv[1])
if t.sql('select count(*) from people where owner')=='0':t.sql("insert into people(person,name,login,owner) values('Pdonoinstancia','Marta Reis','marta',true)")
r=t.python(INSIDE,O=t.sql('select person from people where owner'));import json
print('\n'.join(l for l in r.splitlines() if not l.startswith('DADOS')));assert 'escopos144 OK' in r
# A mesma resposta pela API, com cookie de cada pessoa.
D=json.loads(next(l for l in r.splitlines() if l.startswith('DADOS'))[6:])
body=lambda o,area='Configuração por escopo',**a:dict(area=area,op=o,args=a,expected=0)
def api(who,F,b):
    sid,csrf=D['J'][who];s,x,_=t.post('admin/'+F,b,'forgeia_staging_'+t.name+'='+sid,csrf);return s,x
s,x=api('dona',D['A'],body('visao',id=D['bia']));assert s==200 and D['MS'] not in [i['id'] for i in x['itens']],(s,x)
s,x=api('dona',D['A'],body('visao',id=D['ana']));assert s==200 and {D['MS'],D['BASE']}<={i['id'] for i in x['itens']},(s,x)
for F,b in ((D['A'],body('ver',tipo='fabrica')),(D['B'],body('ver',tipo='lugar',id=D['S1'])),(D['B'],body('visao',id=D['ana'])),(D['B'],body('setor',id=D['S1']))):s,x=api('vizinha',F,b);assert s in (401,403,404),(s,x)
print('· API com cookie: fábrica B não lê A, e setor A não aparece para agente do setor B');print('escopos144 e API OK')
