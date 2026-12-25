"""Etapa 91 · encaminhamento de legado e web, compilação pendente quando falta compilador e ADR versionado."""
import uuid
import evo,personas88,eng91 as M
go,no=caller(M.AREA);P=personas88.AREA;tag=uuid.uuid4().hex[:5]
go('install',area_=P,pack='91');cat=personas88.catalog('91');assert len(cat)==31,len(cat)
for a,c in cat.items():
    r=go('exercise',area_=P,persona=a)
    if r['nota']<100:go('gold_approve','Carla',area_=P,id=go('gold','Lia',area_=P,persona=a,scenario=c['scenario'],expected=c['gold'])['id']);r=go('exercise',area_=P,persona=a)
    assert r['nota']==100,(a,r)
assert {v[0] for v in M.TECH.values()}<=set(cat)
go('stack','Rui',technology='Delphi',version='11',compiler='dcc32 28',tools='FireDAC, DUnitX',standards='Unidades com prefixo do módulo');no(422,'version','stack','Rui',technology='Delphi',version='3.2',compiler='fpc',tools='',standards='não se aplica')
no(403,'sua e ativa','stack','Rui',technology='Delphi',version='11',compiler='dcc32',tools='',standards='padrão x',base='inexistente')
L=go('project','Lia',name='ERP legado '+tag,files='erp/Principal.dpr\nerp/uPedido.pas\nerp/uPedido.dfm\nvendor/rel.bpl\nsql/pedido.sql');print(L)
assert L['tecnologias']==['Delphi'] and any('Legados' in e for e in L['equipe']) and any('DBA' in e for e in L['equipe'])
W=go('project','Lia',name='Portal web '+tag,files='api/main.py\nweb/src/App.tsx\nweb/package.json\nopenapi/v1.yaml\napi/migrations/1.sql');print(W['equipe'])
for n in ('React','Python','Frontend','Backend','Full Stack','Integração'):assert any(n in e for e in W['equipe']),n
D=go('project','Lia',name='Unidades soltas '+tag,files='a/uCalc.pas\na/uTela.pas');assert D['tecnologias']==[] and 'Delphi ou Free Pascal' in D['duvida'] and not any('Especialista Delphi' in e for e in D['equipe'])
assert M.detect(['x.lpr','x.pas'])[0].keys()=={'Free Pascal'}
r=go('build','Rui',id=L['id'],technology='Delphi');assert r['status']=='Compilação pendente' and 'não está instalado' in r['detail'];assert not go('ready',id=L['id'])['compilado']
assert go('build','Rui',id=W['id'],technology='Python',source='def f(:\n pass')['status']=='Falhou' and go('build','Rui',id=W['id'],technology='Python',source='def f():\n return 1')['status']=='Sintaxe verificada'
s=go('ready',id=W['id']);assert not s['compilado'] and any('React' in p for p in s['pendencias']) and not any('Python' in p for p in s['pendencias']),s
no(409,'pendente','external','Carla',id=W['id'],technology='Python',result='passou',toolchain='x86',evidence='não se aplica');go('external','Carla',id=L['id'],technology='Delphi',result='passou',toolchain='dcc32 11 em máquina licenciada',evidence='Relatório fictício '+tag);assert go('ready',id=L['id'])['compilado']
adr=dict(slug='fila-'+tag,title='Usar fila no banco',context='Volume baixo e uma única equipe',decision='Manter a fila no PostgreSQL',options='Broker dedicado',consequences='Menos componentes para operar',rollback='Trocar o adaptador de fila')
a=go('adr','Lia',**adr,base=0);no(403,'','adr_decide','Lia',id=a['id'],result='aceitar',note='minha');go('adr_decide','Rui',id=a['id'],result='aceitar',note='Coerente');no(409,'mais nova','adr','Lia',**adr,base=0)
b=go('adr','Lia',**dict(adr,decision='Adotar broker quando passar de mil por minuto'),base=1);go('adr_decide','Rui',id=b['id'],result='aceitar',note='Limite medido')
st={c['key']:c['badge'] for c in go('list','Rui')['sections'][2]['cards']};assert st[a['id']]=='v1 · Substituída' and st[b['id']]=='v2 · Aceita',st
assert '11' in next(c for c in go('list','Rui')['sections'][1]['cards'] if c['key']==L['id'])['lines'][0]
go('install','Bia','Boreal',P,pack='91');no(404,'','ready','Bruno','Boreal',id=L['id']);assert not any(c['key']==L['id'] for c in go('list','Bruno','Boreal')['sections'][1]['cards'])
print('eng91 OK')
