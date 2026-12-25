from backlog import *
from fixtures import ticket,seed
from psycopg.errors import InsufficientPrivilege
from pydantic import ValidationError

def denied(fn,status):
    try:
        fn()
    except HTTPException as err:
        assert err.status_code==status,err
    else:
        raise AssertionError('Comando indevido aceito')

with connect() as db, db.transaction(force_rollback=True):
    c=db.cursor(row_factory=dict_row)
    seed(c)
    before=history(c)
    seed(c)
    assert before==history(c)
    assert before['D02'][8]['source']==Q and before['D02'][8]['state']=='Devolvida'
    assert before['D03'][0]['pending']==['D02'] and not before['D04'][0]['content']['regras']
    code=next(f'D{i}' for i in range(900000,999999) if f'D{i}' not in before)
    def call(user,action,v,key=None,content=None):
        cmd=Command(code=code,action=action,expected=v,key=key or f'{code}-{v}-{action}',
                    reason='ensaio',evidence='prova local',content=content)
        return execute(c,'Aurora',user,cmd)
    body=ticket('Teste','Verificar regras','Filtro')
    call('Lia','Cadastrar',0,content=body)
    call('Lia','Especificar',1)
    denied(lambda:call('Agente','Aprovar',2),403)
    denied(lambda:call('Lia','Aprovar',2),403)
    try:
        Command(action='Aprovar',role='Produto')
    except ValidationError:
        pass
    else:
        raise AssertionError()
    approval=call('Ana','Aprovar',2)
    assert approval==call('Ana','Aprovar',2)
    assert len(history(c)[code])==3
    denied(lambda:call('Ana','Aprovar',2,'nova'),409)
    denied(lambda:call('Ana','Aprovar',3,'dupla'),409)
    denied(lambda:call('Lia','Programar',3),409)
    call('Lia','Planejar',3)
    denied(lambda:call('Lia','Programar',4),409)
    call('Rui','Aprovar',4)
    edit=call('Lia','Editar',5,content=body.model_copy(update={'regras':'Mudou'}))
    assert edit['invalidated']=={S:3,P:5} and not edit['decisions']
    denied(lambda:call('Lia','Programar',6),409)
    call('Lia','Especificar',6)
    denied(lambda:call('Ana','Aprovar',2,'antiga'),409)
    denied(lambda:call('Ana','Aprovar',7,f'{code}-2-Aprovar'),409)
    for n,(user,action) in enumerate([('Ana','Aprovar'),('Lia','Planejar'),('Rui','Aprovar'),
            ('Lia','Programar'),('Rui','Aprovar'),('Lia','Integrar'),('Carla','Aprovar'),
            ('Lia','Documentar'),('Davi','Congelar'),('Carla','Validar'),('Carla','Aprovar'),
            ('Davi','Aprovar')],7):
        if (user,n)==('Carla',13):
            # Etapa 96: sem decisão na Central de qualidade a fila recusa a aprovação de QA.
            denied(lambda:call(user,action,n),409)
            import admin,evo,qual96
            org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'];sha,dig='a'*40,'sha256:'+'b'*64
            go=lambda who,op,**k:getattr(qual96,op)(evo.Ctx(c,org,'Aurora',who,qual96.AREA,k,0,admin.log))
            go('Ana','requirement',code=code,title='Filtro',criteria='Mostra ativos\nRecusa vazio')
            for k,t,s in (('CA1','mostra','positivo'),('CA2','recusa','negativo')):go('Carla','case',requirement=code,criterion=k,name=t,scenario=s,steps='abc',expected='abc')
            go('Carla','report',format='junit',sha=sha,digest=dig,environment='ensaio',content='<testsuite><testcase name="mostra"/><testcase name="recusa"/></testsuite>')
            go('Carla','decide',requirement=code,sha=sha,digest=dig,result='aprovar',note='Critérios atendidos')
        final=call(user,action,n)
    assert final['state']==Z
    report_cmd=Report(code=code,version=final['version'],key='teste-'+code,symptom='Filtro incorreto')
    denied(lambda:register_defect(c,'Aurora','Lia',report_cmd.model_copy(update={'version':1})),409)
    denied(lambda:register_defect(c,'Aurora','Agente',report_cmd),403)
    register_defect(c,'Aurora','Lia',report_cmd)
    denied(lambda:register_defect(c,'Aurora','Lia',report_cmd),409)
    query=Command(action='Consultar')
    assert any(d['code']==code for d in execute(c,'Aurora','Ana',query)['defects'])
    assert not any(d['code']==code for d in execute(c,'Boreal','Eva',query)['defects'])
    context(c,'Aurora','Lia')
    assert history(c)[code][-1]==final
    print('Defeito após publicação, versão, duplicidade, isolamento e histórico intacto OK')
    events=history(c)[code]
    for i,event in enumerate(events):
        assert event['hash']==digest({k:v for k,v in event.items() if k!='hash'})
        if i:
            assert event['reviewedHash']==events[i-1]['hash']
            assert event['reviewedVersion']==i
    # A consulta de privilégios de linha não altera dados.
    assert not c.execute("SELECT EXISTS(SELECT 1 FROM pg_policies WHERE tablename='demand_events' AND cmd IN ('ALL','UPDATE','DELETE')) AS allowed").fetchone()['allowed']
    context(c,'Boreal','Eva')
    assert code not in history(c)
    c.execute("SELECT set_config('lab.person','Lia',true)")
    assert not history(c)
    print('Fixtures, autoria, agente, plano, idempotência, versão antiga, invalidação, cadeia SHA-256, RLS e fluxo integral OK')
