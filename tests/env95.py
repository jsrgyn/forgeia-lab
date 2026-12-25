"""Etapa 95 · pedido, limites, renovação e permissões no portal (os contêineres são conferidos em host:efemero95)."""
import evo,ci93,env95 as M
go,no=caller(M.AREA);C=ci93.AREA
for e in evo.within('Aurora','Davi',M.AREA,lambda x:[e for e in x.items('ambiente').values() if e['state'] in M.OPEN and e['state']!='Encerrando']):
    go('end','Davi',id=e['id'])
    if e['state']=='Ativo':M.host('record',project='Aurora',id=e['id'],state='Encerrado')
for e in M.host('desired'):M.host('record',project=e['project'],id=e['id'],state='Encerrado')
p=go('project','Rui',area_=C,name='Prévia')['id'];r=go('push','Rui',area_=C,id=p,type='pr',branch='feature/Tela Nova')['execucao'];bad=dict(ci93.SAMPLE);bad['frete.py']='def (';q=go('push','Rui',area_=C,id=p,type='pr',branch='x',files=bad)['execucao']
no(409,'compilar','request','Rui',run=q);E=[go('request','Rui',run=r,minutes=30) for _ in range(M.MAX)];assert len({e['nome'] for e in E})==M.MAX and E[0]['nome'].startswith('feature-tela-nova-');no(409,'Limite','request','Rui',run=r)
no(422,'240','request','Rui',run=r,minutes=999);no(409,'ativo','renew','Rui',id=E[0]['id']);no(404,'','request','Bruno','Boreal',run=r);no(404,'','end','Bruno','Boreal',id=E[0]['id']);no(422,'Operação','host','Davi',command='desired')
assert {e['id'] for e in M.host('desired')}>={e['id'] for e in E};M.host('record',project='Aurora',id=E[0]['id'],state='Ativo',evidence={'registro':'senha: abcdef123456'});assert 'abcdef' not in str(go('list','Rui'))
go('renew','Rui',id=E[0]['id'],minutes=10);go('renew','Rui',id=E[0]['id'],minutes=10);no(409,'duas','renew','Rui',id=E[0]['id']);no(403,'','expire','Rui',id=E[0]['id']);go('expire','Davi',id=E[0]['id']);no(409,'prazo','renew','Rui',id=E[0]['id']);assert next(e for e in M.host('desired') if e['id']==E[0]['id'])['due']
M.host('record',project='Aurora',id=E[0]['id'],state='Encerrado');[go('end','Rui',id=e['id']) for e in E[1:]];print('env95 OK')
