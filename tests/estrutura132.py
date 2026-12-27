"""Etapa 132 · fábrica, escritórios, setores, responsáveis, fuso, afastamento e inativação com destino. Em instância descartável de homologação.
O relógio é passado como hora: nada espera o dia virar. Uso: . ./engine.sh; python3 -B tests/estrutura132.py <instância>"""
import sys
sys.path.insert(0,'tests')
from apoio123 import Instance
INSIDE=r'''
import json,time,uuid,os
from datetime import date,datetime,timedelta,timezone
from fastapi import HTTPException
import access,admin,ausencias,dependencias as D,evo,fabricas,people,responsaveis,roster,scheduler,sla102,structure,support89
from catalog import connect,dict_row
S=uuid.uuid4().hex[:5];ok=lambda t:print('·',t,flush=True);OWNER=os.environ['O']
def tx(fn,p=None,w=None,keep=True):
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        if p:people.enter(c,p,w)
        r=fn(c)
        if not keep:db.rollback()
        return r
def no(code,part,fn):
    try:fn()
    except HTTPException as e:
        text=json.dumps(e.detail,ensure_ascii=False);assert e.status_code==code and part in text,(e.status_code,text);return text
    raise AssertionError('não recusou: '+part)
def op(c,F,who,o,area='Estrutura',**a):return admin.manage(c,F,who,admin.Operation(area=area,op=o,args=a,expected=access.version(c)))
def inst(fn,*a,who=OWNER):
    def go(c):c.execute("SELECT set_config('lab.person',%s,true)",(who,));return fn(c,who,*a)
    return tx(go)

# 1 · Duas fábricas, com fusos diferentes, e gente própria em cada uma.
def crew(name,zone):
    def go(c):
        F=people.create_factory(c,OWNER,name+' '+S,'Geral','Produto',line='Alimentos',zone=zone);P={'dono':OWNER}
        for n,f in (('Íris Paz','Autoria'),('Noé Lima','Engenharia'),('Gil Costa','Operações'),('Nair Luz','QA')):
            k=n.split()[0];P[k]=people.add_person(c,F,f'{n} {name[-3:]} {S}');people.link(c,F,P[k],f,lead=True,roles=['operador'])
        return F,P
    return tx(go)
no(422,'fuso',lambda:tx(lambda c:people.create_factory(c,OWNER,'Sem fuso '+S,zone='Marte/Olimpo')))
A,PA=crew('Fábrica Sul','America/Sao_Paulo');B,PB=crew('Fábrica Oeste','America/Rio_Branco')
rows={r['id']:r for r in inst(fabricas.listing,dict(busca=S))['itens']};assert set(rows)=={A,B} and rows[B]['fuso_nome']=='Acre' and rows[A]['ramo']=='Alimentos',rows
def as_member(c):c.execute("SELECT set_config('lab.person',%s,true)",(PA['Íris'],));return c.execute('SELECT lab_instance() ok').fetchone()['ok']
assert tx(as_member) is False
ok('Duas fábricas com fuso, ramo e responsável')

# 2 · Ficha dos lugares; recusas iguais às da tela.
def build(c):
    ids={}
    ids['centro']=op(c,A,OWNER,'create',kind='Unidade',name='Centro',owner=PA['Íris'],place='Rua das Flores, 10',about='Sede')['id']
    ids['norte']=op(c,A,OWNER,'create',kind='Unidade',name='Norte',owner=PA['Noé'],place='Remoto')['id']
    ids['atende']=op(c,A,OWNER,'create',kind='Setor',name='Atendimento',parent=ids['centro'],owner=PA['Íris'],substitute=PA['Gil'],about='Responder clientes',hours=dict(dias=[0,1,2,3,4],inicio='08:00',fim='17:30'))['id']
    ids['compra']=op(c,A,OWNER,'create',kind='Setor',name='Compras',parent=ids['centro'],owner=PA['Noé'],about='Comprar')['id']
    ids['equipe']=op(c,A,OWNER,'create',kind='Equipe',name='Turno da manhã',parent=ids['atende'],owner=PA['Gil'],about='Primeiro turno')['id']
    return ids
N=tx(build,A,OWNER)
def refusals(c):
    new=lambda **k:op(c,A,OWNER,'create',**{**dict(kind='Setor',name='X',parent=N['centro'],owner=PA['Íris']),**k})
    no(422,'Escolha uma pessoa ativa',lambda:new(owner=PB['Íris']));no(422,'Escolha uma pessoa ativa',lambda:new(owner='Íris Paz'));no(422,'Escolha uma pessoa ativa',lambda:new(substitute=PB['Gil']))
    no(422,'outra pessoa',lambda:new(substitute=PA['Íris']));no(409,'incompatível',lambda:new(parent=N['equipe']));no(409,'incompatível',lambda:new(kind='Projeto',parent=N['atende']))
    no(422,'fim vem depois',lambda:new(hours=dict(dias=[1],inicio='18:00',fim='08:00')));no(422,'Marque os dias',lambda:new(hours=dict(dias=[9],inicio='08:00',fim='18:00')));no(422,'orquestrador ativo',lambda:new(orchestrator='nenhum'))
    no(409,'Ciclo',lambda:op(c,A,OWNER,'move',id=N['atende'],parent=N['atende']));no(409,'Ciclo',lambda:op(c,A,OWNER,'move',id=N['atende'],parent=N['equipe']));no(409,'incompatível',lambda:op(c,A,OWNER,'move',id=N['equipe'],parent=N['norte']))
    no(404,'indisponível',lambda:op(c,A,OWNER,'edit',id=str(c.execute('SELECT gen_random_uuid() u').fetchone()['u']),name='X',owner=PA['Íris']))
    v=op(c,A,OWNER,'ver',id=N['atende']);op(c,A,OWNER,'edit',id=N['atende'],name='Atendimento ao cliente',owner=PA['Íris'],versao=v['versao']);no(409,'Outra pessoa mudou',lambda:op(c,A,OWNER,'edit',id=N['atende'],name='Y',owner=PA['Íris'],versao=v['versao']))
    # O que a tela não manda fica como está.
    v=op(c,A,OWNER,'ver',id=N['atende']);assert v['sobre']=='Responder clientes' and v['substituto']==PA['Gil'] and v['horario']['fim']=='17:30' and v['tipo_nome']=='Setor',v
    k='envio-'+S;a=new(name='Uma vez',chave=k);assert new(name='Uma vez',chave=k)==a
tx(refusals,A,OWNER,keep=False)
def reader(c):no(403,'só consulta',lambda:op(c,A,PA['Íris'],'create',kind='Setor',name='X',parent=N['centro'],owner=PA['Íris']))
tx(reader,A,PA['Íris'],keep=False)
def cross(c):
    try:op(c,B,OWNER,'ver',id=N['atende'])
    except HTTPException as e:assert e.status_code==404
    else:raise AssertionError('viu lugar de outra fábrica')
tx(cross,B,OWNER,keep=False);ok('Ficha dos lugares; ciclo, tipo, versão, pessoa e lugar de outra fábrica recusados')

# 3 · Árvore por nível e lista concordam.
def tree(c):
    root=op(c,A,OWNER,'arvore')['itens'];mine=next(x for x in root if x['id']==N['centro']);assert mine['tipo']=='Escritório' and mine['abaixo']==2
    under=op(c,A,OWNER,'arvore',pai=N['centro'])['itens'];assert {x['id'] for x in under}=={N['atende'],N['compra']};no(422,'Verifique',lambda:op(c,A,OWNER,'arvore',pai=1))
    seen=set();todo=['']
    while todo:
        p=todo.pop();got=op(c,A,OWNER,'arvore',**(dict(pai=p) if p else {}))['itens'];seen|={x['id'] for x in got};todo+=[x['id'] for x in got if x['abaixo']]
    total=op(c,A,OWNER,'lista',filtros=dict(situacao='Ativo'),tamanho=100);assert seen=={x['id'] for x in total['itens']}
tx(tree,A,OWNER,keep=False);ok('Árvore e lista mostram os mesmos lugares')

# 4 · Responsável sem acesso: alerta na lista, na ficha e na prontidão; volta com o acesso.
def suspended(c):
    from usuarios import inside
    c.execute("UPDATE people SET status='Bloqueado' WHERE person=%s",(PA['Íris'],));people.refresh(c,A)
    l=op(c,A,OWNER,'lista');assert {a['id'] for a in l['avisos']}=={N['centro'],N['atende']},l['avisos'];v=op(c,A,OWNER,'ver',id=N['atende']);assert any('sem acesso' in x for x in v['falta']),v['falta']
    p={x['chave']:x for x in D.prontidao(c,A,OWNER)['problemas']};assert len(p['setor-sem-responsavel']['itens'])==2 and p['setor-sem-responsavel']['itens'][0]['nome'].split()[0] in ('Escritório','Setor'),p
    c.execute('UPDATE factories SET manager=%s WHERE project=%s',(PA['Íris'],A));people.refresh(c,A);assert 'fabrica-sem-responsavel' in {x['chave'] for x in D.prontidao(c,A,OWNER)['problemas']}
tx(suspended,A,OWNER,keep=False)
def fine(c):assert not op(c,A,OWNER,'lista')['avisos'] and 'setor-sem-responsavel' not in {x['chave'] for x in D.prontidao(c,A,OWNER)['problemas']}
tx(fine,A,OWNER,keep=False);ok('Responsável suspenso aparece na lista, na ficha e na prontidão')

# 5 · Responder pelo lugar não dá alcance; o administrador concede, e só ele.
def grants(c):
    c.execute('UPDATE principals SET roles=%s WHERE person=%s',(['usuario'],PA['Íris']))
    a=op(c,A,OWNER,'alcance',id=N['atende']);assert a=={'tem':False,'pode':True,'pessoa':a['pessoa'],'perfil':'Responsável por setor'},a
    assert op(c,A,OWNER,'conceder',id=N['atende'])['tem'];r=access.row(c,A,PA['Íris']);assert r['roles']==['usuario','resp-setor'] and r['scopes']=={'resp-setor':[N['atende']]},r
    assert op(c,A,OWNER,'alcance',id=N['atende'])['tem'];no(409,'já tem acesso',lambda:op(c,A,OWNER,'conceder',id=N['atende']))
    assert not op(c,A,OWNER,'alcance',id=N['compra'])['tem'] or access.row(c,A,PA['Noé'])['roles']==['operador']
    seen={x['id'] for x in op(c,A,PA['Íris'],'lista')['itens']};assert N['atende'] in seen and N['compra'] not in seen,seen
tx(grants,A,OWNER,keep=False)
# Quem cuida da estrutura, mas não administra a instância, vê o que falta e não concede.
def helper(c):
    c.execute("INSERT INTO profiles(id,name,scope,grants,created_by,changed_by) VALUES(%s,'Estrutura "+S+"','fabrica',%s,%s,%s)",('so-estrutura-'+S,json.dumps(dict(estrutura=['Ler','Estrutura'])),OWNER,OWNER));c.execute('UPDATE principals SET roles=%s WHERE person=%s',(['so-estrutura-'+S],PA['Gil']));c.execute('UPDATE principals SET roles=%s WHERE person=%s',(['usuario'],PA['Íris']))
    a=op(c,A,PA['Gil'],'alcance',id=N['atende']);assert not a['tem'] and not a['pode'],a
    no(403,'Só um administrador',lambda:op(c,A,PA['Gil'],'conceder',id=N['atende']))
tx(helper,A,OWNER,keep=False)
def alone(c):
    c.execute('UPDATE nodes SET owner_name=%s WHERE id::text=%s',(OWNER,N['atende']))
    # O dono administra tudo: já tem alcance, e não concede a si mesmo.
    assert op(c,A,OWNER,'alcance',id=N['atende'])['tem']
tx(alone,A,OWNER,keep=False);ok('Alcance separado da responsabilidade, concedido por administrador')

# 6 · Afastamento com relógio controlado.
AT=lambda d,h=12,z='America/Sao_Paulo':datetime(2027,2,d,h,tzinfo=people.ZoneInfo(z))
def away(c):
    import unittest.mock as m
    org=D.org_of(c);boss=lambda k:c.execute('SELECT owner_name o FROM nodes WHERE id::text=%s',(N[k],)).fetchone()['o'];people.enter(c,A,OWNER)
    def ask(**k):return ausencias.register(c,org,A,OWNER,{**dict(owner=PA['Íris'],substitute=PA['Nair'],scope='Férias',since=date(2027,2,10),until=date(2027,2,20)),**k},AT(1))
    for k,part in (({'substitute':PA['Íris']},'outra pessoa'),({'substitute':PB['Nair']},'pessoa ativa'),({'until':date(2027,2,9)},'depois do primeiro'),({'since':date(2026,1,1),'until':date(2026,1,2)},'já passou'),({'scope':''},'motivo'),({'until':date(2029,1,1)},'um ano')):no(422,part,lambda:ask(**k))
    key=ask()['id'];no(409,'já tem um afastamento',lambda:ask(since=date(2027,2,15),until=date(2027,2,25)));no(409,'substitui outra pessoa',lambda:ask(owner=PA['Nair'],substitute=PA['Gil']));no(409,'também estará fora',lambda:ask(owner=PA['Noé'],substitute=PA['Íris']))
    turn=lambda at:ausencias.turn(c,org,A,at);state=lambda:c.execute('SELECT * FROM absences WHERE id::text=%s',(key,)).fetchone()
    # 23h59 do dia anterior no fuso da fábrica: ainda não. Um minuto depois: passou.
    assert turn(datetime(2027,2,9,23,59,tzinfo=people.ZoneInfo('America/Sao_Paulo')))==dict(comecaram=0,terminaram=0,esperam=0) and boss('centro')==PA['Íris']
    assert turn(datetime(2027,2,10,0,0,tzinfo=people.ZoneInfo('America/Sao_Paulo')))['comecaram']==1
    # O setor com substituto próprio vai para ele; o resto, para o substituto do período.
    assert boss('centro')==PA['Nair'] and boss('atende')==PA['Gil'] and boss('compra')==PA['Noé'],(boss('centro'),boss('atende'))
    n=len(state()['items']);assert n==2 and turn(AT(11))['comecaram']==0 and len(state()['items'])==n
    told=[r['i'] for r in c.execute("SELECT info i FROM admin_log WHERE area='Notificações' AND info->>'event'='Afastamento'")];assert {t['person'] for t in told}=={PA['Nair'],PA['Gil']}
    # O que chega para a pessoa durante o período também passa. O que mudou de mãos não volta.
    c.execute('UPDATE nodes SET owner_name=%s WHERE id::text=%s',(PA['Íris'],N['norte']));turn(AT(12));assert boss('norte')==PA['Nair']
    c.execute('UPDATE nodes SET owner_name=%s WHERE id::text=%s',(PA['Noé'],N['centro']))
    # Último dia inteiro ainda é do substituto; sem acesso, a volta espera; com acesso, volta uma vez.
    assert turn(AT(20,23))['terminaram']==0 and boss('norte')==PA['Nair']
    c.execute("UPDATE people SET status='Bloqueado' WHERE person=%s",(PA['Íris'],));people.refresh(c,A);assert turn(AT(21,0))==dict(comecaram=0,terminaram=0,esperam=1)
    with m.patch.object(ausencias,'today',lambda p,at=None:date(2027,2,21)):assert 'afastamento-parado' in {x['chave'] for x in D.prontidao(c,A,OWNER)['problemas']}
    c.execute("UPDATE people SET status='Ativo' WHERE person=%s",(PA['Íris'],));people.refresh(c,A);assert turn(AT(21,1))['terminaram']==1 and state()['state']=='Encerrado'
    assert boss('norte')==PA['Íris'] and boss('atende')==PA['Íris'] and boss('centro')==PA['Noé'];assert turn(AT(22))==dict(comecaram=0,terminaram=0,esperam=0)
    acts=[r['action'] for r in c.execute("SELECT action FROM admin_log WHERE area='Estrutura' ORDER BY seq")];assert {'início do afastamento','fim do afastamento','transferir responsável'}<=set(acts)
    # Cancelar antes de começar e antecipar a volta.
    k2=ask(since=date(2027,3,1),until=date(2027,3,5))['id'];assert ausencias.finish(c,org,A,OWNER,k2)['situacao']=='Cancelado';no(409,'já terminou',lambda:ausencias.finish(c,org,A,OWNER,k2));no(404,'não encontrado',lambda:ausencias.finish(c,org,A,OWNER,'x'))
    k3=ask(since=date(2027,2,1),until=date(2027,2,5))['id'];assert boss('norte')==PA['Nair'];assert ausencias.finish(c,org,A,OWNER,k3)['devolvidas']==2 and boss('norte')==PA['Íris']
tx(away,A,OWNER,keep=False)
# A mesma hora é dia diferente em cada fuso.
def edge(c):
    at=datetime(2027,2,10,4,0,tzinfo=timezone.utc);people.enter(c,A,OWNER);a=ausencias.today(A,at);people.enter(c,B,OWNER);b=ausencias.today(B,at);assert (a,b)==(date(2027,2,10),date(2027,2,9)),(a,b)
tx(edge,keep=False)
# O executor faz sozinho, com a função que ele chama a cada minuto.
def put(c):return ausencias.register(c,D.org_of(c),A,OWNER,dict(owner=PA['Noé'],substitute=PA['Nair'],scope='Licença',since=date.today()+timedelta(5),until=date.today()+timedelta(6)))['id']
key=tx(put,A,OWNER);soon=datetime.now(timezone.utc)+timedelta(5,43200);ausencias.tick(connect,soon);who=lambda:tx(lambda c:c.execute('SELECT owner_name o FROM nodes WHERE id::text=%s',(N['compra'],)).fetchone()['o'],A,OWNER);assert who()==PA['Nair']
ausencias.tick(connect,soon+timedelta(3));assert who()==PA['Noé']
no(403,'simulação',lambda:tx(lambda c:op(c,A,OWNER,'relogio',since='2027-02-10'),A,OWNER,keep=False))
no(403,'só consulta',lambda:tx(lambda c:op(c,A,PA['Gil'],'afastar',owner=PA['Noé'],substitute=PA['Nair'],scope='Férias',since='2027-02-10',until='2027-02-11'),A,PA['Gil'],keep=False));ok('Afastamento: início, novos itens, volta, espera e antecipação, no fuso da fábrica')

# 7 · Inativar com prévia e destino obrigatório.
def retire(c):
    boss=op(c,A,OWNER,'create',area='Pessoas e agentes',name='Orq '+S,function='Líder técnico',level='Orquestrador',human=PA['Noé'],superior='',node=N['atende'],ativar=True)['id']
    assert boss in {x['id'] for x in op(c,A,OWNER,'opcoes')['orquestradores']};op(c,A,OWNER,'edit',id=N['compra'],name='Compras',owner=PA['Noé'],orchestrator=boss);assert op(c,A,OWNER,'ver',id=N['compra'])['orquestrador_nome']=='Orq '+S
    p=op(c,A,OWNER,'preview',id=N['atende']);assert p['descendentes']==1 and p['agentes']==1,p;g={x['nome'] for x in D.afetados(c,A,OWNER,'lugar',N['atende'])['grupos']};assert {'Lugares logo abaixo','Agentes que trabalham aqui'}<=g
    no(409,'1 lugar(es) logo abaixo, 1 agente(s)',lambda:op(c,A,OWNER,'archive',id=N['atende']));no(409,'incompatível',lambda:op(c,A,OWNER,'archive',id=N['atende'],target=N['norte']));no(409,'incompatível',lambda:op(c,A,OWNER,'archive',id=N['atende'],target='fabrica'))
    op(c,A,OWNER,'link',id=N['atende'],owner=PA['Gil'],duty='Membro',scope='Pedidos',since=str(date.today()))
    op(c,A,OWNER,'archive',id=N['atende'],target=N['compra']);v=op(c,A,OWNER,'ver',id=N['compra']);assert [x['id'] for x in v['abaixo']]==[N['equipe']] and [x['id'] for x in v['agentes']]==[boss] and v['vinculos'][0]['pessoa'],v
    # Só agentes: podem passar a trabalhar para a fábrica inteira.
    k=op(c,A,OWNER,'create',kind='Setor',name='Breve',parent=N['norte'],owner=PA['Noé'])['id'];c.execute('UPDATE agent_nodes SET node=%s WHERE agent=%s',(k,boss));no(409,'agente(s)',lambda:op(c,A,OWNER,'archive',id=k));op(c,A,OWNER,'archive',id=k,target='fabrica');assert not c.execute('SELECT 1 FROM agent_nodes WHERE agent=%s',(boss,)).fetchone()
tx(retire,A,OWNER,keep=False);ok('Inativação leva lugares, agentes e vínculos ao destino')

# 8 · Dois fusos: o mesmo evento, com o mesmo acordo, vence em horas diferentes e cada tela mostra a sua.
def limit(F,P):
    def go(c):
        people.enter(c,F,OWNER);cal=dict(zone=people.zone(),start=480,end=1080,days=[0,1,2,3,4],holidays=[]);d=sla102.due(cal,datetime(2027,2,10,12,0,tzinfo=timezone.utc),60);return d.astimezone(timezone.utc),evo.hora(d.isoformat()),evo.hora('2027-02-10T12:00:00+00:00'),c.execute("SELECT current_setting('lab.zone') z").fetchone()['z']
    return tx(go)
a,b=limit(A,PA),limit(B,PB);assert a==(datetime(2027,2,10,13,0,tzinfo=timezone.utc),'10/02/2027 10:00','10/02/2027 09:00','America/Sao_Paulo') and b==(datetime(2027,2,10,14,0,tzinfo=timezone.utc),'10/02/2027 09:00','10/02/2027 07:00','America/Rio_Branco'),(a,b)
assert access.entrance(OWNER,B)['zone']=='America/Rio_Branco' and access.entrance(OWNER,A)['zone']=='America/Sao_Paulo';ok('Mesmo evento, dois fusos, prazos certos')

# 9 · Fábrica: editar, versão, pessoa de fora, inativar e reativar.
f=inst(fabricas.record,dict(id=A));args=dict(id=A,versao=f['versao'],nome=f['nome'],sobre='Molhos e conservas',ramo='Alimentos',fuso='America/Sao_Paulo',responsavel=PA['Noé'])
no(422,'pessoa ativa',lambda:inst(fabricas.save,dict(args,responsavel=PB['Noé'])));no(422,'fuso',lambda:inst(fabricas.save,dict(args,fuso='X')));no(409,'Já existe',lambda:inst(fabricas.save,dict(args,nome=rows[B]['nome'])))
inst(fabricas.save,args);no(409,'Outra pessoa mudou',lambda:inst(fabricas.save,args));f=inst(fabricas.record,dict(id=A));assert f['responsavel_nome'].startswith('Noé') and f['historico'][0]['acao']=='Dados alterados'
no(422,'motivo',lambda:inst(fabricas.state,dict(id=A,versao=f['versao'],ativa=False,motivo='')));inst(fabricas.state,dict(id=A,versao=f['versao'],ativa=False,motivo='Entressafra'))
def closed(c):
    no(423,'inativa',lambda:op(c,A,OWNER,'draft',area='Biblioteca',name='X'));assert op(c,A,OWNER,'lista')['total']>3 and op(c,A,OWNER,'ver',id=N['centro']);op(c,A,OWNER,'edit',id=N['norte'],name='Norte 2',owner=PA['Noé'])
    import backlog
    no(423,'inativa',lambda:backlog.execute(c,A,PA['Íris'],backlog.Command(action='Cadastrar',code='D01',expected=0,key='k',reason='r',evidence='e',content=None)))
    assert D.prontidao(c,A,OWNER)['problemas'][0]['chave']=='fabrica-inativa'
tx(closed,A,OWNER,keep=False);assert access.entrance(OWNER,A)['open'] is False
# A fila espera: o executor não pega trabalho de fábrica inativa.
def queue(c):
    from psycopg.types.json import Jsonb
    people.enter(c,A,OWNER);c.execute("INSERT INTO demand_events VALUES(%s,'D99',1,%s,'k','f',%s)",(A,OWNER,Jsonb(dict(code='D99',version=1,state='Rascunho',role='Produto',actor=OWNER,project=A,hash='h'))));c.execute("INSERT INTO jobs(project,code,version,specialty,emergency,priority,requested_by,payload,audit) VALUES(%s,'D99',1,'Analista',false,1,%s,%s,'[]')",(A,OWNER,Jsonb(dict(setor='X'))))
    assert scheduler.claim(c) is None;people.enter(c,A,OWNER);c.execute('UPDATE factories SET active=true WHERE project=%s',(A,));got=scheduler.claim(c);assert got and got['code']=='D99',got
tx(queue,keep=False)
# Alocar não depende do que mudou em outro cadastro: a tela pode estar com a versão antiga.
def leva(c):
    from psycopg.types.json import Jsonb
    people.enter(c,A,OWNER);c.execute("INSERT INTO demand_events VALUES(%s,'D98',1,%s,'k98','f',%s)",(A,OWNER,Jsonb(dict(code='D98',version=1,state='Rascunho',role='Produto',actor=OWNER,project=A,hash='h'))));alvo=str(c.execute('SELECT id FROM nodes WHERE NOT archived LIMIT 1').fetchone()['id'])
    admin.manage(c,A,OWNER,admin.Operation(area='Estrutura',op='allocate',args=dict(name='D98',target=alvo),expected=0));assert str(c.execute("SELECT node FROM assignments WHERE code='D98'").fetchone()['node'])==alvo
tx(leva,keep=False);ok('Demanda alocada mesmo com o cadastro alterado por outra pessoa')
f=inst(fabricas.record,dict(id=A));inst(fabricas.state,dict(id=A,versao=f['versao'],ativa=True));assert access.entrance(OWNER,A)['open'];ok('Fábrica inativa recusa trabalho novo, mantém consulta e volta')
print('estrutura132 OK')
'''
i=Instance(sys.argv[1])
if i.sql('select count(*) from people where owner')=='0':i.sql("insert into people(person,name,login,owner) values('Pdonoinstancia','Marta Reis','marta',true)")
r=i.python(INSIDE,O=i.sql('select person from people where owner'));print(r);assert 'estrutura132 OK' in r
