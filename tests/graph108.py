"""Etapa 108 · rota da entidade ao teste e ao manual, ciclo, retirada de vínculo, atualização incremental e nó sem permissão."""
import uuid
import evo,graph108 as M
go,no=caller(M.AREA);t=uuid.uuid4().hex[:6];I=lambda k:f'{k}.{t}'
def graph(extra=(),drop=()):
    N=[('sis','sistema','Vendas'),('mod','módulo','Clientes'),('ent','entidade','Cliente'),('tab','tabela','cliente'),('cam','campo','cliente.nome'),('dom','domínio','Texto 120'),('sql','consulta SQL','Q01'),('tel','tela','Cadastro'),('cls','classe','Cadastro'),('met','método','salvar'),('api','endpoint','GET /clientes'),('tes','teste','Busca por nome'),('man','manual','Manual do cadastro'),('req','requisito','R1'),('sec','integração','Folha restrita')]
    E=[('mod','pertence a','sis'),('ent','pertence a','mod'),('ent','representa','tab'),('cam','pertence a','tab'),('cam','tem domínio','dom'),('sql','lê','cam'),('tel','usa','sql'),('met','pertence a','cls'),('cls','usa','met'),('api','usa','met'),('met','lê','cam'),('tes','verifica','api'),('tes','verifica','req'),('man','documenta','tel'),('sec','usa','cam'),*extra]
    return dict(nodes=[dict(id=I(a),kind=k,name=n+' '+t,**({'class':'Sensível'} if a=='sec' else {})) for a,k,n in N if a not in drop],edges=[{'from':I(a),'rel':r,'to':I(b),**({'how':'inferida','confidence':.6} if a=='man' else {})} for a,r,b in E if a not in drop and b not in drop])
L=lambda g,who='Rui',rev='1',**k:go('load_file',who,source='erp '+t,revision=rev,graph=g,**k)
no(403,'','load_file','Lia',source='erp',revision='1',graph={});r=L(graph(),'Rui');assert r['novos']==30,r;r=L(graph(),rev='2');assert r==dict(novos=0,alterados=0,iguais=30,retirados=0),r
# Da entidade até o teste e a documentação, com a evidência de cada passo.
R=lambda a,b,w='Lia',**k:go('route',w,id=I(a),to=I(b),**k);r=R('ent','tes');print([p['relacao'] for p in r['rota']]);assert r['passos']==5 and all(p['tipo']=='observada' for p in r['rota']);r=R('ent','man');assert r['passos']==5 and r['rota'][-1]['tipo']=='inferida';no(404,'Sem rota','route','Lia',id=I('ent'),to=I('man'),observed=True)
V=lambda w='Lia',**k:(lambda r:{} if isinstance(r,str) else {n['no'].rsplit(' ',1)[0]:n for n in r})(go('neighbors',w,**dict(dict(id=I('cam'),way='entra',depth=1),**k))['vizinhos']);assert set(V())=={'Q01','salvar'};assert set(V(depth=3))>={'Cadastro','GET /clientes','Busca por nome','Manual do cadastro'};assert V(depth=3)['Manual do cadastro']['certeza']=='inferida';assert set(V(depth=3,kinds=['teste']))=={'Busca por nome'}
# Ciclo classe ↔ método aparece e não trava a travessia.
assert any('Cadastro '+t in c and 'salvar '+t in c for c in go('cycles','Lia')['ciclos'])
# Nó sem permissão: some da lista, da vizinhança e da rota, sem aviso que o revele.
assert 'Folha restrita' in V('Davi') and 'Folha restrita' not in V() and 'Folha' not in str(go('list','Lia'));no(404,'Nó indisponível','route','Lia',id=I('ent'),to=I('sec'));no(404,'Nó indisponível','neighbors','Lia',id=I('sec'));no(404,'Nó indisponível','neighbors','Lia',id='nao.existe')
# Nó oculto também não serve de ponte: o único caminho passa por ele.
g=graph();g['nodes']+=[dict(id=I('fim'),kind='relatório',name='Fim '+t)];g['edges']+=[{'from':I('fim'),'rel':'usa','to':I('sec')}];assert L(g,rev='3')['novos']==2;assert R('ent','fim','Davi')['passos']==4;no(404,'Sem rota','route','Lia',id=I('ent'),to=I('fim'))
# Retirar vínculo pela origem ou por pessoa muda a rota; reincluir volta.
h=graph(drop=('api',));r=L(h,rev='4');assert r['retirados']==5,r;no(404,'Sem rota','route','Lia',id=I('ent'),to=I('tes'));r=L(graph(),rev='5');assert R('ent','tes')['passos']==5
k=go('link','Rui',**{'from':I('tes'),'to':I('sql'),'rel':'verifica','how':'inferida','evidence':'Nome parecido'})['id'];assert R('ent','tes')['passos']==4 and not all(p['tipo']=='observada' for p in R('ent','tes')['rota']);no(409,'já registrada','link','Rui',**{'from':I('tes'),'to':I('sql'),'rel':'verifica','evidence':'abc'});go('unlink','Rui',id=k,note='Sem prova');assert R('ent','tes')['passos']==5
# Entradas inválidas, validade vencida e isolamento entre projetos.
bad=lambda txt,n=(),e=(),c=422:no(c,txt,'load_file','Rui',source='ruim '+t,revision='1',graph=dict(nodes=list(n),edges=list(e)));bad('Tipo de nó',[dict(id='abc',kind='x')]);bad('inexistente',e=[{'from':'zz.1','rel':'usa','to':'zz.2'}]);bad('confiança 1',e=[{'from':I('ent'),'rel':'usa','to':I('tab'),'how':'inferida','confidence':1}]);bad('já existe como',[dict(id=I('ent'),kind='tela')],c=409)
g=graph();next(n for n in g['nodes'] if n['id']==I('sql'))['valid_until']='2020-01-01';L(g,rev='6');assert set(V())=={'salvar'};no(404,'','neighbors','Eva','Boreal',id=I('ent'));assert t not in str(go('list','Eva','Boreal'));c=go('collect','Rui');print(c);c2=go('collect','Rui');assert c2['novos']==c2['alterados']==c2['retirados']==0,c2;go('list','Davi');print('graph108 OK')
