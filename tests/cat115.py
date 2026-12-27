"""Etapa 115 · fluxo de QA exportado de Aurora e instalado em Boreal, pacote inválido, atualização, reversão e revogação com execução aberta."""
import base64,io,json,uuid,zipfile
import evo,cat115 as M,designer,skills,library,portable,prompt104,bi113,units,profiles83
go,no=caller(M.AREA);t=uuid.uuid4().hex[:6];D=lambda op,w='Ana',p='Aurora',**k:go(op,w,p,designer.AREA,**k);S=lambda op,w='Ana',p='Aurora',**k:go(op,w,p,skills.AREA,**k);L=lambda op,w='Ana',p='Aurora',**k:go(op,w,p,library.AREA,**k);W=lambda f,p='Aurora',w='Ana':evo.within(p,w,M.AREA,f)
def flow(extra=(),skill='',tool=''):
    N=[dict(id='a'+uuid.uuid4().hex[:8],kind='Triagem',owner='Carla',after=[],skill=skill,tool=tool,event='Receber entrega')];N.append(dict(id='b'+uuid.uuid4().hex[:8],kind='Decisão',owner='Carla',substitute='Ana',after=[N[0]['id']],event='Conferir evidência'))
    for e in extra:N.append(dict(id='c'+uuid.uuid4().hex[:8],kind='Evento',owner='Davi',after=[N[-1]['id']],event=e))
    r=D('simulate',name='QA '+t,nodes=N);D('publish',id=r['id']);D('activate',id=r['id']);return r['id']
def put(kind,i,w='Ana',lic='MIT',**k):
    r=go('publish',w,source=f'{kind}|{i}',purpose='Conferir entrega com evidência '+t,license=lic,notes='primeira versão',**k);v=M.vid(r['recurso'],r['versao']);no(403,'','review',w,id=v,result='aprovar',note='ok ok');go('review','Carla',id=v,result='aprovar',note='conferido');return v
# Ferramenta e skill próprias do projeto, aprovadas nos módulos delas.
tool=L('draft',name='Validar '+t,tab='Ferramentas',adapter=library.FORM)['id'];no(404,'aprovada no módulo','publish',source='Ferramenta|'+tool,purpose='xxxxx',license='MIT',notes='abc');[L(o,w,id=tool) for o,w in (('validate','Ana'),('review','Rui'),('publish','Ana'))]
loose=L('draft',name='Solta '+t,tab='Ferramentas',adapter=library.CAT)['id'];[L(o,w,id=loose) for o,w in (('validate','Ana'),('review','Rui'),('publish','Ana'))]
sk=S('draft',name='Conferir '+t,purpose='conferência '+t,instructions='Confira a demanda {demanda}.',examples='Exemplo',variables='demanda',sources='DNA',contracts='texto',tests='Um caso',scope='Organização',target='Aurora',tools=tool)['id'];S('review','Rui',id=sk);S('activate',id=sk)
T=put('Ferramenta',tool);K=put('Skill',sk);v=go('list')['sections'];assert W(lambda x:x.get('versao',K))['requires']=={T.split('@')[0]:1}
one=flow(skill=sk,tool=loose);P1=put('Processo',one);b=W(lambda x:x.get('versao',P1));assert {n['label'] for n in b['needs']}=={'QA','Produto','Solta '+t} and b['requires']=={K.split('@')[0]:1},b['needs'];R=P1.split('@')[0]
assert go('search',query=t,type='Processo')['total']==1 and go('search',query='zzz'+t)['total']==0;no(409,'Nada mudou','publish',source='Processo|'+one,purpose='Conferir entrega com evidência '+t,license='MIT',notes='de novo')
# Pacote: definição sem pessoas, identificadores locais nem segredos.
no(403,'','export','Carla',items=[R]);z=base64.b64decode(go('export',items=[R])['content']);Z=zipfile.ZipFile(io.BytesIO(z));txt=' '.join(Z.read(n).decode('utf8','ignore') for n in Z.namelist());assert sum(n.startswith('config/') for n in Z.namelist())==3
for bad in ('Carla','Ana','Davi','Rui',one,sk,tool,loose):assert json.dumps(bad) not in txt and (len(bad)<20 or bad not in txt),bad
enc=lambda r:base64.b64encode(r).decode();pk=enc(z);B=lambda op,w='Bia',**k:go(op,w,'Boreal',**k);bno=lambda c,m,op,w='Bia',**k:no(c,m,op,w,'Boreal',**k)
pv=B('preview','Ivo',package=pk);assert len(pv['itens'])==3 and all(i['efeito']=='criar em revisão' for i in pv['itens']) and not W(lambda x:x.items('versao').get(P1),'Boreal','Bia');bno(403,'','import','Ivo',package=pk)
# Pacotes inválidos: lixo, adulterado, com arquivo extra e corretamente assinado, mas com conteúdo proibido.
def rezip(edit,extra=None):
    o=io.BytesIO()
    with zipfile.ZipFile(o,'w',zipfile.ZIP_DEFLATED) as q:
        for n in Z.namelist():q.writestr(n,edit(n,Z.read(n)))
        for n,c in (extra or {}).items():q.writestr(n,c)
    return enc(o.getvalue())
for bad in ('%%%',enc(b'PK lixo'),rezip(lambda n,c:c.replace(b'Decis',b'Decix') if n.startswith('config/') else c),rezip(lambda n,c:c,{'instalar.sh':'echo oi'}),rezip(lambda n,c:c,{'../fora.txt':'x'})):bno(422,'','preview',package=bad);bno(422,'','import',package=bad)
def forged(change):
    """Pacote com assinatura legítima e conteúdo alterado antes de assinar."""
    def f(x):
        O={}
        for n in Z.namelist():
            if n.startswith('config/'):o=json.loads(Z.read(n));O[o['id']]=o
        r=next(k for k,o in O.items() if o['data']['tipo']=='Processo');change(O[r]);return portable.package(O,'Aurora',[r])
    return enc(W(f))
def edit(path,val):
    def f(o):
        d=o['data']
        for k in path[:-1]:d=d[k]
        d[path[-1]]=val
    return f
N=['body','nodes',0]
for path,val,msg in ((['body','script'],'rm','campos'),([*N,'owner'],'Ana','campos'),([*N,'permissions'],['Acesso'],'campos'),([*N,'kind'],'Executar shell','desconhecida'),([*N,'tool'],'con:conexao-x','Vínculo'),([*N,'release'],'Livre','inválida'),(['license'],'GPL inventada','Cabeçalho'),(['origin'],'Boreal','Cabeçalho'),(['requires'],{},'Dependências')):bno(422,msg,'preview',package=forged(edit(path,val)))
# Instalação em Boreal: revisão própria, dependências na ordem e conexões escolhidas no destino.
r=B('import',package=pk);assert len(r['em_revisao'])==3;assert B('import',package=pk)['em_revisao']=='nada novo';bno(409,'aprovação','activate',id=P1);bno(409,'dependências','review','Ivo',id=P1,result='aprovar',note='ok ok');[B('review','Ivo',id=i,result='aprovar',note='conferido') for i in (T,K,P1)]
m={'map_'+n['key']:{'QA':'Ivo','Produto':'Bia'}.get(n['label'],'') for n in b['needs']};con=next(k for k,q in m.items() if not q);bno(409,'dependência','activate',id=P1,**m)
i1=B('activate',id=T);tb=W(lambda x:x.get('instalacao',i1['ativacao']),'Boreal','Bia')['ref'];assert tb!=tool;bno(409,'conclua a aprovação','activate',id=K);[L(o,w,'Boreal',id=tb) for o,w in (('validate','Bia'),('review','Bruno'),('publish','Bia'))]
i2=B('activate',id=K);kb=W(lambda x:x.get('instalacao',i2['ativacao']),'Boreal','Bia')['ref'];S('review','Bruno','Boreal',id=kb);S('activate','Bia','Boreal',id=kb)
bno(409,'Mapeie: Solta','activate',id=P1,**m);bno(409,'escolha um item','activate',id=P1,**dict(m,**{con:loose}));bno(409,'escolha um item','activate',id=P1,**dict(m,**{con:tb,'map_papel-qa':'Carla'}));m[con]=tb;bno(403,'','activate','Ivo',id=P1,**m)
i3=B('activate',id=P1,scope='QA',**m);I=i3['ativacao'];ref=lambda:W(lambda x:x.get('instalacao',I),'Boreal','Bia')['ref'];r1=ref();q=W(lambda x:M.logged(x,designer.AREA)[r1],'Boreal','Bia');assert [n['owner'] for n in q['nodes']]==['Ivo','Ivo'] and q['nodes'][0]['tool']==tb and q['nodes'][0]['skill']==kb
# Isolamento: identificador de um projeto não existe no outro; escopo por setor vale no Designer.
assert not W(lambda x:M.logged(x,designer.AREA).get(r1)) and not W(lambda x:x.items('instalacao').get(I));no(404,'','start','Ana','Aurora',designer.AREA,id=r1,delivery='x')
no(403,'setor QA','start','Bia','Boreal',designer.AREA,id=r1,delivery='x');run=D('start','Ivo','Boreal',id=r1,delivery='Entrega '+t);assert run['status']=='Aberta'
# Atualização de v1 para v2 com execução aberta; reversão preserva as duas.
P2=put('Processo',flow(['Avisar operação'],skill=sk,tool=loose));assert P2==R+'@2' and go('compare',**{'from':P1,'to':P2})['etapas']['entram']==['Evento'];B('import',package=go('export',items=[P2])['content']);B('review','Ivo',id=P2,result='aprovar',note='conferido');bno(409,'Mapeie: Operações','activate',id=P2,scope='QA',**m)
u=B('activate',id=P2,scope='QA',**m,**{'map_papel-operacoes':'Teo'});assert u['execucoes_em_curso']==1;r2=ref();no(409,'','start','Ivo','Boreal',designer.AREA,id=r1,delivery='x');run2=D('start','Ivo','Boreal',id=r2,delivery='Outra '+t)
o=B('rollback',id=I,note='Aviso duplicado');assert o['versao']==1 and o['execucoes_em_curso']==2 and ref()==r1;get=lambda i:W(lambda x:M.logged(x,designer.AREA)[i],'Boreal','Bia');assert get(run['id'])['status']==get(run2['id'])['status']=='Aberta'
def finish(i):
    while get(i)['status']=='Aberta':
        g=get(i);n=designer.ready(g)[0];D('approve',n['owner'],'Boreal',id=i,node=n['id'],fingerprint=g['fingerprint'],evidence='conferido')
    return get(i)
assert finish(run2['id'])['status']=='Concluída' and len(get(run2['id'])['done'])==3;no(409,'','start','Ivo','Boreal',designer.AREA,id=r2,delivery='x');run3=D('start','Ivo','Boreal',id=r1,delivery='Terceira '+t)
# Revogação: chega ao destino pelo próximo pacote, bloqueia nova ativação e não apaga execução.
bno(409,'depende','retire',id=i2['ativacao'],note='fim do uso');go('revoke',id=P1,note='Critério de aceite errado');no(409,'não revogada','export',items=[P1]);x3=B('import',package=go('export',items=[P2])['content']);assert x3['revogadas_na_origem']==[P1] and x3['ativacoes_a_rever']==[I];bno(409,'aprovação','activate',id=P1,scope='QA',**m)
v=B('revoke',id=P1,note='Seguir a origem');assert v['ativacoes']==[I+': retirada'] and v['execucoes_em_curso']==2,v;no(409,'','start','Ivo','Boreal',designer.AREA,id=r1,delivery='x');assert finish(run['id'])['status']==finish(run3['id'])['status']=='Concluída';B('retire',id=i2['ativacao'],note='fim do uso');assert W(lambda x:M.logged(x,skills.AREA)[kb],'Boreal','Bia')['status']=='Inativa'
# Demais tipos: ida e volta na definição, licença restrita e origem alheia.
def rest(x):
    A=M.sources(x);out=[]
    for k in ('Agente','Modelo de fábrica','Persona','Relatório','Prompt'):
        for i,r in list(A[k].items())[:3]:q,n,req=M.pull(x,k,r);M.strict(k,r['name'],q,n,req);out.append(k)
    return A,out
A,out=W(rest);print('tipos conferidos:',sorted(set(out)));assert {'Agente','Modelo de fábrica'}<=set(out)
ag=next(iter(A['Agente']));g=put('Agente',ag,lic=M.LICENSES[0]) if not W(lambda x:[v for v in x.items('versao').values() if v['source']==ag]) else W(lambda x:next(v['id'] for v in x.items('versao').values() if v['source']==ag));no(403,'licença','export',items=[g])
who=W(lambda x:x.get('versao',g))['needs'][0];h=go('activate',id=g,**{'map_'+who['key']:'Ana'}) if not W(lambda x:M.current(x,g.split('@')[0])) else None
if h:n=W(lambda x:M.roster.roster(x.c,x.org,x.project)[x.get('instalacao',h['ativacao'])['ref']]);assert n['status']=='Rascunho' and n['level']=='Executor' and n['git'] is None;go('retire',id=h['ativacao'],note='fim do ensaio')
# Persona, prompt e relatório chegam ao outro projeto como rascunho ou revisão, nunca promovidos.
kept=lambda src:W(lambda x:next((v['id'] for v in x.items('versao').values() if v['source']==src and v['state']=='Aprovada' and v['license']=='MIT'),None))
def travel(k,i,**m):
    v=kept(i) or put(k,i);B('import',package=go('export',items=[v])['content'])
    if W(lambda x:x.get('versao',v),'Boreal','Bia')['state']=='Em revisão':B('review','Ivo',id=v,result='aprovar',note='conferido')
    q=W(lambda x:M.current(x,v.split('@')[0]),'Boreal','Bia')
    if q:B('retire',id=q['id'],note='novo ensaio')
    a=B('activate',id=v,**m);return a,W(lambda x:x.get('instalacao',a['ativacao'])['ref'],'Boreal','Bia')
def clear(k):
    # Só entra o que o filtro do pacote aceita: texto com cara de segredo exige revisão antes.
    def f(x):
        for i,r in reversed(list(M.sources(x)[k].items())):
            try:q,n,req=M.pull(x,k,r);M.strict(k,r['name'],q,n,req);return i,n
            except Exception:continue
    return W(f)
job=dict(Produto='Bia',Autoria='Eva',Engenharia='Bruno',QA='Ivo');job['Operações']='Teo';st=lambda f:W(f,'Boreal','Bia')
i,n=clear('Persona');a,ref_=travel('Persona',i,**{'map_'+n[0]['key']:job[n[0]['label']]});pf=st(lambda x:profiles83.state(x.c,x.project)['profile'][ref_]);assert pf['owner']==job[n[0]['label']] and pf['parents']==[] and pf['state'] in ('Rascunho','Inativo')
i,n=clear('Relatório');a,ref_=travel('Relatório',i);assert st(lambda x:x.get('versao',ref_,bi113.AREA))['state']=='Rascunho'
import aval105
i,n=clear('Prompt')
if not st(lambda x:x.items('suite',aval105.AREA)):go('suite','Ivo','Boreal',aval105.AREA,name='Suíte de Boreal')
suite=st(lambda x:M.choices(x,n[0]))[0]['id'];a,ref_=travel('Prompt',i,map_suite=suite);pv=st(lambda x:x.get('versao',ref_,prompt104.AREA));assert pv['state']=='Em revisão' and not st(lambda x:[c for c in x.items('canal',prompt104.AREA).values() if c['version']==ref_])
print('cat115 OK')
