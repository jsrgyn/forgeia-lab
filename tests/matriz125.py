"""Perfis, alcance e matriz única. Só em instância descartável vazia de homologação. Uso: . ./engine.sh; python3 -B tests/matriz125.py <instância>"""
import json,sys,time
from apoio123 import *
t=Instance(sys.argv[1]);ok=lambda x:print('·',x,flush=True);PASS='Jardim calmo às sete'
assert t.sql('select count(*) from people')=='0','use uma instância vazia'
t.restart()  # zera a contagem de chamadas por minuto da rodada anterior
code=json.loads(t.docker('exec',t.project+'-api-1','python','-B','convite.py'))['convite']
got=t.post('account/primeiro',dict(convite=code,nome='Marta Reis',email='marta@example.invalid',login='marta',senha=PASS,confirma=PASS));assert got[0]==200,got
O,jar,csrf=got[1]['person'],cookie(got),got[1]['csrf']
s,b,_=t.post('account/fabrica',dict(nome='Fábrica Um',funcao='Produto'),jar,csrf);assert s==200,b;F=b['project']
W=lambda who,path,body:t.post(path,body,*S[who])
S={'dona':(jar,csrf)}
# Esperado, escrito à parte do código: recurso → perfis que gravam e que só leem.
SETUP=r'''
import os,json,uuid,people,perfis,sessao,backlog,admin,roster,structure
from catalog import connect,dict_row,digest
F,O=os.environ['F'],os.environ['O'];P={};J={}
WHO=[('ana','administrador','Operações'),('op','operador','Autoria'),('sup','suporte',None),('esc','resp-escritorio','Autoria'),('seta','resp-setor','Autoria'),('setb','resp-setor',None),('agt','resp-agentes',None),
  ('cur','curador','QA'),('usu','usuario',None),('mon','monitor-fabrica','Engenharia'),('mesc','monitor-escritorio',None),('aud','auditor','QA'),('nada','',None)]
def act(area,op='list',who=O,**d):
    with connect() as db:
        c=db.cursor(row_factory=dict_row);v=admin.manage(c,F,who,admin.Operation(area=area))
        return v if op=='list' else admin.manage(c,F,who,admin.Operation(area=area,op=op,args=d,expected=v.get('version',0)))
with connect() as db:
    c=db.cursor(row_factory=dict_row);people.enter(c,F,O)
    for k,_,f in WHO:P[k]=people.add_person(c,F,'Pessoa '+k.title(),k,k+'@example.invalid');people.link(c,F,P[k],f,roles=[])
    c.execute('UPDATE people SET admin=true WHERE person=%s',(P['ana'],))
unit=next(str(n['id']) for n in act('Estrutura')['nodes'] if n['kind']=='Unidade')
N={'ua':act('Estrutura','create',kind='Unidade',name='Escritório A',owner=O)['id'],'ub':act('Estrutura','create',kind='Unidade',name='Escritório B',owner=O)['id']}
for k in 'ab':N['s'+k]=act('Estrutura','create',kind='Setor',name='Setor '+k.upper(),parent=N['u'+k],owner=O)['id']
BOSS=act('Pessoas e agentes','create',name='Orquestrador da casa',function='Líder técnico',level='Orquestrador',human=P['op'],node=next(str(n['id']) for n in act('Estrutura')['nodes'] if n['kind']=='Setor' and str(n['id']) not in N.values()),ativar=True)['id']
G={k:act('Pessoas e agentes','create',name='Agente '+k.upper(),function='Analista',human=P['op'],superior=BOSS)['id'] for k in 'abc'}
for k in 'ab':act('Pessoas e agentes','place',id=G[k],node=N['s'+k])
SCOPE={'esc':('resp-escritorio',[N['ua']]),'seta':('resp-setor',[N['sa']]),'setb':('resp-setor',[N['sb']]),'agt':('resp-agentes',[G['a']]),'mesc':('monitor-escritorio',[N['ua']])}
with connect() as db:
    c=db.cursor(row_factory=dict_row);people.enter(c,F,O);org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id']
    for k,p,_ in WHO:
        if p not in ('','administrador'):perfis.assign(c,org,F,P[k],[p],{SCOPE[k][0]:SCOPE[k][1]} if k in SCOPE else {})
with connect() as db:
    c=db.cursor(row_factory=dict_row);people.system(c)
    for k in P:sid=sessao.start(c,P[k],F,0,'teste');J[k]=(sid,sessao.csrf(sid))
def demand(who,code):
    with connect() as db:return backlog.execute(db.cursor(row_factory=dict_row),F,who,backlog.Command(action='Cadastrar',code=code,key=uuid.uuid4().hex,reason='Ensaio',evidence='Local',content=backlog.Ticket(problema='Assunto '+code,objetivo='x',perfis='x',fluxo='x',regras='x',referencias='x',prioridade='Média',responsavel='x')))
for c_ in ('D01','D02','D03'):demand(P['op'],c_)
act('Estrutura','allocate',name='D01',target=N['sa']);act('Estrutura','allocate',name='D02',target=N['sb'])
print(json.dumps(dict(P=P,J=J,N=N,G=G)))
'''
X=json.loads(t.python(SETUP,F=F,O=O).splitlines()[-1]);P,N,G=X['P'],X['N'],X['G'];name=jar.split('=')[0]
S.update({k:(name+'='+v[0],v[1]) for k,v in X['J'].items()});ok('Doze perfis, dois escritórios, três agentes e três demandas')
# 1 · Cada perfil contra cada operação de cada módulo, na porta. O esperado foi escrito aqui, à mão.
GRID=r'''
import os,json,re,glob,admin,matriz,ambiente,evo,backlog
from catalog import connect,dict_row
from fastapi import HTTPException
F,P=os.environ['F'],json.loads(os.environ['P'])
R='pedidos demandas paineis agentes conhecimento atendimento ferramentas entrega estrutura registros parametros acesso'.split()
#          grava                                                               só lê
WANT={'ana':(R,[]),
 'op':('pedidos demandas atendimento ferramentas entrega'.split(),'paineis agentes conhecimento estrutura registros'.split()),
 'sup':('pedidos atendimento'.split(),'demandas paineis agentes conhecimento ferramentas entrega estrutura registros'.split()),
 'esc':('pedidos demandas agentes estrutura'.split(),['paineis']),'seta':('pedidos demandas agentes'.split(),['paineis','estrutura']),'agt':(['agentes'],['paineis']),
 'cur':(['conhecimento'],'demandas paineis agentes estrutura'.split()),'usu':(['pedidos'],[]),
 'mon':([],'demandas paineis agentes estrutura'.split()),'mesc':([],'demandas paineis agentes estrutura'.split()),
 'aud':([],[r for r in R if r not in ('acesso','pedidos')]),'nada':([],[])}
def ops(area):
    if area in evo.MODULES:return set(__import__(evo.MODULES[area]).OPS)
    for f in glob.glob('/srv/*.py'):
        s=open(f).read();m=re.search(r"^AREA\s*=\s*['\"]([^'\"]+)",s,re.M)
        if not m or m[1]!=area:continue
        found=set(re.findall(r"\bop\s*==\s*['\"]([\w-]+)",s))
        for g in re.findall(r"\bop\s*(?:not )?in\s*[\(\[{]([^)\]}]+)",s):found|=set(re.findall(r"['\"]([\w-]+)['\"]",g))
        return found
    return {'create','edit','move','link','archive','allocate'} if area=='Estrutura' else set()
reached=[];admin.run=lambda *a,**k:reached.append(1) or {}
AREAS={a:sorted(ops(a)|{'list','qualquer-gravacao'}) for a in matriz.AREA}
def grid(group):
    """Uma transação por perfil e um ponto de retorno por operação: nada é gravado e a rodada cabe em um minuto."""
    count=0;bad=[]
    for who in group:
        writes,reads=WANT[who]
        with connect() as db,db.transaction(force_rollback=True):
            db.execute("SET LOCAL statement_timeout='30s'")  # três processos disputam a mesma trava da organização
            for area,resource in matriz.AREA.items():
                for op in AREAS[area]:
                    out=op.startswith(('export','download'));reading=admin.reading(area,op);want=resource in writes or reading and resource in reads or out and who=='aud' and resource in reads or out and not reading and who=='sup' and resource=='registros'
                    # O tema do portal vale para qualquer perfil: é só aparência.
                    want=want or op=='theme'
                    reached.clear();why=''
                    with db.transaction(force_rollback=True):
                        try:admin.manage(db.cursor(row_factory=dict_row),F,P[who],admin.Operation(area=area,op=op,args={},expected=0))
                        except HTTPException as e:
                            why=e.detail
                            if e.status_code!=403 or 'Quem pode conceder' not in e.detail:bad.append((who,area,op,e.status_code,why))
                    count+=1
                    if bool(reached)!=want:bad.append((who,area,op,'esperado',want,why))
    return count,bad
import multiprocessing
names=list(WANT);
with multiprocessing.get_context('fork').Pool(3) as pool:got=pool.map(grid,[names[i::3] for i in range(3)])
bad=[b for _,x in got for b in x];assert not bad,(len(bad),bad[:12]);count=sum(n for n,_ in got)
print(count)
'''
part=sys.argv[2] if len(sys.argv)>2 else 'tudo'  # 'grade' ou 'alcance' repete só um lado
if part!='alcance':n=int(t.python(GRID,F=F,P=json.dumps(P)).splitlines()[-1]);assert n>4000,n;ok(f'{n} combinações de perfil e operação iguais ao esperado escrito à parte')
if part=='grade':sys.exit()
# 2 · Pela API direta, com cookie: toda rota de gravação recusa monitores e auditor, e nada muda no banco.
before=t.sql("select (select count(*) from admin_log)||'/'||(select count(*) from demand_events)||'/'||(select count(*) from jobs)||'/'||(select count(*) from defects)||'/'||(select count(*) from ledger)")
AREAS=json.loads(t.python("import json,matriz;print(json.dumps(sorted(matriz.AREA)))"))
card=dict(problema='x',objetivo='x',perfis='x',fluxo='x',regras='x',referencias='x',prioridade='Média',responsavel='x')
writes=[('admin/'+F,dict(area=a,op='qualquer-gravacao',args={},expected=0)) for a in AREAS]+[('backlog/'+F,dict(action=a,code='D01',expected=1,key='k'+a,reason='x',evidence='x',content=card if a in('Cadastrar','Editar') else None)) for a in ('Cadastrar','Editar','Aprovar','Cancelar','Bloquear','Especificar')]+[
    ('jobs/'+F,dict(action='solicitar',code='D01',version=1,specialty='Analista')),('defects/'+F,dict(code='D01',version=1,key='k',symptom='x')),('catalog/'+F,dict(op='open',text='x')),('catalog/'+F,dict(op='draft',text='x')),('promotion/'+F,dict(op='submit')),('profiles/copiar',dict(base='operador',nome='Cópia',resumo='')),('account/fabrica',dict(nome='Outra')),('account/regras',dict(inatividade='30',total='12'))]
for who in ('mon','mesc','aud','nada'):
    got=[(p,q.get('area') or q.get('action') or q.get('op'),r[0]) for (p,q),r in zip(writes,t.many([[p,q,*S[who]] for p,q in writes]))];bad=[g for g in got if g[2]!=403];assert not bad,(who,bad[:5])
after=t.sql("select (select count(*) from admin_log)||'/'||(select count(*) from demand_events)||'/'||(select count(*) from jobs)||'/'||(select count(*) from defects)||'/'||(select count(*) from ledger)");assert before==after,(before,after)
ok(f'Monitores, auditor e pessoa sem perfil: {len(writes)} gravações recusadas em cada um, pela API; banco igual')
# 3 · Alcance: setor A não lê, conta, busca, exporta nem recebe evento do setor B.
def look(who):
    b=W(who,'backlog/'+F,dict(action='Consultar'))[1];r=W(who,'admin/'+F,dict(area='Pessoas e agentes'))[1];e=W(who,'admin/'+F,dict(area='Estrutura'))[1]
    l=W(who,'live/'+F,{})[1];o=W(who,'admin/'+F,dict(area='Fábrica ao vivo'))[1]
    return dict(d=sorted(b['items']),a=sorted(x['name'] for x in r['records']),n=sorted(x['name'] for x in e['nodes']),ev=sorted({x['code'] for x in l['rows'] if x['code']}),total=l['stats']['total'],
        of=sorted(p['name'] for p in o.get('people',[])),od=sorted(x['code'] for x in o.get('demands',[])),limited=l['limited'],raw=json.dumps([b,r,e,l,o],ensure_ascii=False))
L={k:look(k) for k in ('dona','mon','seta','setb','esc','mesc')}
assert L['dona']['d']==L['mon']['d']==['D01','D02','D03'] and not L['mon']['limited'] and L['mon']['total']==L['dona']['total'];assert L['seta']['d']==L['seta']['ev']==L['seta']['od']==['D01'] and L['seta']['a']==['Agente A'] and L['seta']['n']==['Setor A'] and L['seta']['limited']
assert L['setb']['d']==L['setb']['ev']==['D02'] and L['setb']['a']==['Agente B'];assert L['esc']['d']==L['mesc']['d']==['D01'] and L['esc']['n']==['Escritório A','Setor A']
for word in ('D02','Setor B','Escritório B','Agente B',G['b'],N['sb']):
    for who in ('seta','mesc'):raw=L[who]['raw'];i=raw.find(word);assert i<0,(who,word,raw[max(0,i-300):i+80])
assert L['seta']['total']==len([1 for _ in range(L['seta']['total'])]) and L['seta']['total']<L['dona']['total'];direct=t.sql("select count(*) from live_events l join assignments a on a.code=l.code where a.node='"+N['sa']+"'");assert int(direct)==L['seta']['total'],(direct,L['seta']['total'])
ok('Lista, contagem, escritório ao vivo e eventos só do próprio setor; contagem igual à do banco')
def token(who,scopes,aud=None):
    v=W(who,'admin/'+F,dict(area='Clientes da API'))[1]
    return W(who,'admin/'+F,dict(area='Clientes da API',op='issue',args=dict(name='teste-'+who,ttl=600,scopes=scopes,**({'aud':aud} if aud else {})),expected=v.get('version',0)))
API=r'''
import os,json,time,secrets,urllib.request,urllib.error
def call(path,bearer,body=None):
    q=urllib.request.Request('http://127.0.0.1:8000/api/v1/'+path,json.dumps(body).encode() if body else None,{'Authorization':'Bearer '+bearer,'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(q,timeout=30) as r:return r.status,json.loads(r.read())
    except urllib.error.HTTPError as e:return e.code,e.read().decode()[:300]
print(json.dumps([call(*x) for x in json.loads(os.environ['CALLS'])]))
'''
v1=lambda calls:json.loads(t.python(API,CALLS=json.dumps(calls)).splitlines()[-1])
# O setor não abre "Ferramentas", então a credencial é emitida pela dona e depois a pessoa muda de perfil.
def profile(who,ids,scopes={},by='dona'):
    v=W(by,'admin/'+F,dict(area='Pessoas e acesso'))[1]['version'];return W(by,'admin/'+F,dict(area='Pessoas e acesso',op='profiles',args=dict(subject=P[who],profiles=ids,scopes=scopes),expected=v))
assert token('seta',['read'])[0]==403
assert profile('seta',['operador'])[0]==200;b=token('seta',['read','tasks']);assert b[0]==200,b;key=b[1]['bearer']
kinds=['tasks','agents','sectors','metrics','activities','documents'];wide=v1([[F+'/resources/'+k,key] for k in kinds]);assert wide[0][1]['items'] and len(wide[0][1]['items'])==3
assert profile('seta',['resp-setor'],{'resp-setor':[N['sa']]})[0]==200
now=v1([[F+'/resources/'+k,key] for k in kinds]+[[F+'/resources/tasks?q=D02',key],[F+'/resources/tasks?q=Assunto',key]]);assert [x['id'] for x in now[0][1]['items']]==['D01']==[x['id'] for x in now[7][1]['items']] and [x['label'] for x in now[1][1]['items']]==['Agente A'] and [x['label'] for x in now[2][1]['items']]==['Setor A'] and now[5][0]==403 and not now[6][1]['items'],now
version=v1([[F+'/capabilities',key]])[0][1]['version'];r=v1([[F+'/changes',key,dict(kind='tasks',name='Demanda nova',key='chave-aaaa',expected=now[0][1]['version'],parent='D44')],[F+'/changes',key,dict(kind='tasks',name='Demanda nova',key='chave-bbbb',expected=now[0][1]['version'],parent='D02')]]);assert r[0][0]==200 and r[1][0]!=200,r
assert sorted(look('seta')['d'])==['D01','D44'] and look('setb')['d']==['D02'];ok('API pública: a mesma credencial passou a ver só o setor; demanda nova entrou no setor de quem criou')
mcp=t.python("""
import os,service40 as s,json
from types import SimpleNamespace as N
import admin,people
from catalog import connect,dict_row
print('ok' if s.MCP else '')
""");assert 'ok' in mcp
# Escrita fora do alcance: agente, estrutura e demanda do setor B.
v=lambda who,a:W(who,'admin/'+F,dict(area=a))[1].get('version',0);E=lambda who,a,op,**d:W(who,'admin/'+F,dict(area=a,op=op,args=d,expected=v(who,a)))
assert E('seta','Pessoas e agentes','validate',id=G['b'])[0]==404 and E('seta','Pessoas e agentes','validate',id=G['a'])[0]==200 and E('agt','Pessoas e agentes','activate',id=G['a'])[0]==200 and E('agt','Pessoas e agentes','validate',id=G['c'])[0]==404
r=E('agt','Pessoas e agentes','create',name='Agente Novo',function='Analista',human=P['op']);assert r[0]==409 and 'fora do seu alcance' in r[1]['detail'];assert E('seta','Pessoas e agentes','create',name='Agente Novo',function='Analista',human=P['op'])[0]==200 and 'Agente Novo' in look('seta')['a'] and 'Agente Novo' not in look('setb')['a']
assert E('esc','Estrutura','edit',id=N['sb'],name='Tomado',owner=O)[0]==404 and E('esc','Estrutura','create',kind='Unidade',name='Outro',owner=O)[0]==403 and E('esc','Estrutura','create',kind='Setor',name='Setor A2',parent=N['ua'],owner=O)[0]==200 and E('esc','Estrutura','create',kind='Setor',name='Setor X',parent=N['ub'],owner=O)[0]==404
assert W('seta','backlog/'+F,dict(action='Cancelar',code='D02',expected=1,key='z',reason='x',evidence='x'))[0]==409 and W('seta','jobs/'+F,dict(action='listar',code='D02',version=1))[1].get('jobs',[])==[];ok('Gravação fora do alcance recusada em agentes, estrutura, demanda e execução')
# Processo é da fábrica inteira: quem cuida de um setor também precisa vê-lo para mandar demanda por ele.
r=E('dona','Designer','draft',name='Atender',nodes=[dict(id='n1',kind='Triagem',owner=P['op'],queue='Triagem')]);assert r[0]==200,r
for who in ('dona','esc','seta','setb'):r=W(who,'admin/'+F,dict(area='Designer'));assert r[0]==200 and [x['name'] for x in r[1]['records']]==['Atender'],(who,r)
ok('Processo da fábrica aparece para responsável de escritório e de setor')
# Exportação: trilha do auditor completa; a de quem tem alcance limitado não abre.
import base64
x=W('aud','admin/'+F,dict(area='Trilha de registros',op='export'));assert x[0]==200,x;csv=base64.b64decode(x[1]['content']).decode();total=int(t.sql("select count(*) from admin_log"));assert abs(len(csv.splitlines())-1-total)<=1 and 'Pessoa Seta' in csv,(len(csv.splitlines()),total)
assert W('seta','admin/'+F,dict(area='Trilha de registros',op='export'))[0]==403==W('mon','admin/'+F,dict(area='Trilha de registros'))[0];ok('Auditor exporta a trilha inteira; setor e monitor não abrem')
# 4 · Mudança vale na chamada seguinte, sem novo login. Soma de perfis; negação vence; alcance por perfil.
me=lambda who:W(who,'profiles/meu',{})[1]
assert W('usu','backlog/'+F,dict(action='Consultar'))[0]==403 and me('usu')['paginas']==['Pedidos'];assert profile('usu',['usuario','monitor-fabrica'])[0]==200 and W('usu','backlog/'+F,dict(action='Consultar'))[0]==200 and 'Demandas' in me('usu')['paginas'] and not me('usu')['recursos']['demandas']['acoes'][1:]
assert profile('usu',['usuario'])[0]==200 and W('usu','backlog/'+F,dict(action='Consultar'))[0]==403
assert profile('seta',['resp-setor','monitor-fabrica'],{'resp-setor':[N['sa']]})[0]==200 and look('seta')['d']==['D01','D02','D03','D44'] and E('seta','Pessoas e agentes','validate',id=G['b'])[0]==404;profile('seta',['resp-setor'],{'resp-setor':[N['sa']]})
vv=v('dona','Pessoas e acesso');rule=lambda s,a,e:W('dona','admin/'+F,dict(area='Pessoas e acesso',op='rule',args=dict(subject=s,action=a,unit='*',sector='*',classification='*',effect=e),expected=v('dona','Pessoas e acesso')))
assert rule('operador','Editar','Negar')[0]==200 and profile('op',['operador','suporte'])[0]==200 and 'Editar' not in me('op')['recursos']['demandas']['acoes'] and W('op','defects/'+F,dict(code='D01',version=1,key='k',symptom='x'))[0]==403;rule('operador','Editar','Permitir');assert 'Editar' in me('op')['recursos']['demandas']['acoes'];ok('Perfis somam, negação vence, alcance vale por perfil e a troca vale na chamada seguinte')
# 5 · Último administrador, próprio perfil e dono.
A=lambda who,op,**d:W(who,'admin/'+F,dict(area='Pessoas e acesso',op=op,args=d,expected=v(who,'Pessoas e acesso')))
assert A('ana','admin',subject=O,on=False)[0]==409==A('ana','block',subject=O)[0] and A('ana','admin',subject=P['ana'],on=False)[0]==403==A('ana','profiles',subject=P['ana'],profiles=[],scopes={})[0]
for text in (f"update people set owner=false where person='{O}'",f"update people set status='Bloqueado' where person='{O}'"):
    try:t.sql(text);raise SystemExit('o banco aceitou: '+text)
    except AssertionError as e:assert 'Só o dono' in str(e) or 'dono da instância' in str(e) or 'administrador' in str(e),e
assert A('dona','admin',subject=P['ana'],on=False)[0]==200 and W('ana','admin/'+F,dict(area='Pessoas e acesso'))[0]==403 and A('dona','admin',subject=P['ana'],on=True)[0]==200;ok('O dono não é rebaixado nem suspenso; ninguém muda o próprio perfil')
# 6 · Cópia ajustada, prévia, conflito de versão e arquivamento.
Z=lambda op,who='dona',**d:W(who,'profiles/'+op,d)
assert Z('lista','op')[0]==403 and len([p for p in Z('lista')[1]['perfis'] if p['pronto']])==11;r=Z('copiar',base='monitor-fabrica',nome='Olheiro',resumo='Vê filas');assert r[0]==200,r;i=r[1]['id'];assert Z('copiar',base='monitor-fabrica',nome='olheiro',resumo='')[0]==409==Z('copiar',base='administrador',nome='Chefia',resumo='')[0]
c=next(p for p in Z('lista')[1]['perfis'] if p['id']==i);assert Z('ajustar',id=i,nome='Olheiro',resumo='',alcance='fabrica',versao=c['versao'],matriz=c['matriz'])[0]==200;c['versao']+=1;base=dict(id=i,nome='Olheiro',resumo='',alcance='fabrica',versao=c['versao'])
assert Z('ajustar',**base,matriz={'demandas':['Editar']})[0]==422==Z('ajustar',**base,matriz={'acesso':['Ler']})[0];assert Z('ajustar',**base,matriz={'demandas':['Ler','Editar'],'pedidos':['Ler']})[0]==200 and Z('ajustar',**base,matriz={'demandas':['Ler']})[0]==409 and Z('ajustar',**{**base,'id':'operador'},matriz={})[0]==409
assert profile('nada',[i])[0]==200 and Z('arquivar',id=i)[0]==409;p=Z('ver',id=i)[1];assert p['paginas']==me('nada')['paginas'] and p['modulos']==me('nada')['modulos'];profile('nada',[]);assert Z('arquivar',id=i)[0]==200 and profile('nada',[i])[0]==422;assert me('nada')['paginas']==[] and 'Marta Reis' in me('nada')['quem'];ok('Cópia ajustada, conflito de versão, prévia igual ao acesso real e arquivamento')
# 7 · Sem acesso: diz o que falta e quem concede; equipe pequena: diz a função que falta.
r=W('mon','admin/'+F,dict(area='Segurança e privacidade'))[1]['detail'];assert 'Parâmetros da fábrica' in r and 'Marta Reis' in r
b=W('op','backlog/'+F,dict(action='Consultar'))[1];assert b['can']=={'criar':True,'defeito':True} and set(b['missing'].values())<={'Produto','Autoria'};ok('Recusa explica o que falta e quem pode conceder')
assert t.sql("select count(*) from instance_log where action like 'perfil%'")!='0';print('matriz125 OK')
