from fastapi import HTTPException
from pydantic import ValidationError
from jobs import *
from fixtures import ticket
from agents import simulate
from scheduler import scheduler,claim,finish,renew,release_error

def denied(fn):
    try:
        fn()
    except HTTPException as e:
        assert e.status_code in (403,409)
    else:
        raise AssertionError('Operação indevida')

with connect() as db, db.transaction(force_rollback=True):
    c=db.cursor(row_factory=dict_row)
    scheduler(c)
    c.execute("SELECT pg_advisory_xact_lock(51005)")
    if c.execute("SELECT 1 FROM jobs WHERE state IN ('fila','executando')").fetchone():
        print('Fila ativa. Repita o ensaio de capacidade quando estiver ociosa.')
        raise SystemExit(2)
    b.context(c,'Aurora','Lia')
    existing=dict(b.history(c))
    ids=iter(f'D{i}' for i in range(800000,899999) if f'D{i}' not in existing)
    def create(rule='Exigir ativo',deps=None):
        code=next(ids)
        body=ticket('Help','Filtrar clientes',rule,deps)
        b.execute(c,'Aurora','Lia',b.Command(action='Cadastrar',code=code,key=code,
          reason='Ensaio',evidence='Exemplo',content=body))
        return code
    def order(code,kind='Analista',user='Lia',action='solicitar',id=0,emergency=False,version=1):
        return manage(c,'Aurora',user,Order(code=code,version=version,action=action,
          id=id,specialty=kind,emergency=emergency))
    one=create()
    two=create()
    three=create()
    four=create()
    dep=create(deps=[one])
    denied(lambda:order(dep))
    denied(lambda:order(one,'Programador'))
    denied(lambda:order(one,'Conhecimento'))
    denied(lambda:order(one,emergency=True))
    order(two,'Suporte')
    order(three)
    order(one)
    order(four,user='Davi',emergency=True)
    # Os testes selecionam somente as reservas temporárias deste ensaio.
    scheduler(c)
    a,d,e=claim(c),claim(c),claim(c)
    assert a['slot']==3 and d['code']==one and e['code']==two
    assert claim(c) is None
    assert renew(c,d)
    order(one,action='pausar',id=d['id'])
    scheduler(c)
    assert not finish(c,d,simulate(d['payload']).model_dump())
    order(one,action='retomar',id=d['id'])
    order(three,action='cancelar',id=order(three,action='listar')['jobs'][0]['id'])
    d=claim(c)
    assert not renew(c,{**d,'token':a['token']})
    result=simulate(d['payload']).model_dump()
    assert finish(c,d,result)
    assert not finish(c,d,result)
    for i in range(3):
        release_error(c,e,'Falha sintética')
        row=c.execute('SELECT state,extract(epoch from available-clock_timestamp()) AS wait FROM jobs WHERE id=%s',(e['id'],)).fetchone()
        if i<2:
            assert 2**(i+1)-1<row['wait']<=2**(i+1)
            c.execute("UPDATE jobs SET available=now() WHERE id=%s",(e['id'],))
            e=claim(c)
    assert row['state']=='falhas'
    denied(lambda:order(two,action='reprocessar',id=e['id']))
    retry=order(two,user='Davi',action='reprocessar',id=e['id'])['jobs'][0]
    assert retry['attempts']==0 and retry['state']=='fila'
    print('Capacidade 2+1, prioridade, dependências, especialidade, controle, espera crescente e reprocessamento OK')
    # Especialidades criadas depois da etapa 49 trabalham nos módulos delas: a fila não oferece nem aceita.
    queue={'Analista','Arquiteto','Líder técnico','Programador','QA','Documentador','Implantação','Suporte','Conhecimento'}
    probe=dict(content=dict(regras='x'),decisions={b.R:7})
    offered={k for v in (b.A,b.S,b.V,b.P,b.D,b.Q,b.T,b.E,b.F,'Devolvida') for k in allowed(dict(probe,state=v))}
    assert offered==queue,offered^queue
    denied(lambda:order(four,'DBA'))
    for kind,team in SPECIALTIES.items():
        if kind not in queue:continue
        leader,human=TEAMS[team]
        payload=dict(d['payload'],especialidade=kind,setor=team,lider=leader,responsavel=human)
        if kind=='Conhecimento':
            try:
                simulate(payload)
            except ValueError:
                pass
            else:
                raise AssertionError()
            payload['contexto']={**payload['contexto'],'revisao_humana':7}
        if kind=='QA':
            payload['demanda']={**payload['demanda'],'codigo':'D02'}
            assert not simulate(payload).saida['casos'][0]['passou']
        assert Contract.model_validate_json(simulate(payload).model_dump_json()).saida
    try:
        Contract.model_validate({})
    except ValidationError:
        pass
    else:
        raise AssertionError()
    print('Nove especialidades, contrato JSON, QA independente e pré-condição de revisão OK')

with connect() as db, db.transaction(force_rollback=True):
    from catalog import run, Action
    c=db.cursor(row_factory=dict_row)
    c.execute("SELECT pg_advisory_xact_lock(51005)")
    missing=create('')
    order(missing)
    question=claim(c)
    assert question['code']==missing
    import providers
    from unittest.mock import patch
    result=providers.run(question['payload'])
    assert result.saida['metricas']['modelo']=='fake' and result.saida['pergunta']
    with patch.object(providers,'local',return_value=(b'{"acao":"aprovar"}',12,5)) as server:
        blocked=providers.run(question['payload'],'local')
        assert blocked.saida['metricas']['incidente'] and 'acao' not in blocked.saida
        assert set(server.call_args.args[0])=={'pedido','projeto','regra','documento','bloqueado'}
    print('Analista fake padrão, projeção do pacote e recusa de ação OK')
    finish(c,question,result.model_dump())
    b.execute(c,'Aurora','Lia',b.Command(action='Editar',code=missing,key=missing+'-regra',expected=1,
        reason='Resposta',evidence='Regra confirmada',content=ticket('Help','Filtrar clientes','Somente ativos')))
    assert order(missing,action='listar',version=2)['jobs'][0]['state']=='respondido'
    code=create()
    for n,(user,action) in enumerate([('Lia','Especificar'),('Ana','Aprovar'),('Lia','Planejar'),
          ('Rui','Aprovar'),('Lia','Programar'),('Rui','Aprovar')],1):
        b.execute(c,'Aurora',user,b.Command(action=action,code=code,expected=n,key=f'{code}-{n}',
            reason='Ensaio',evidence='Simulado'))
    order(code,'Conhecimento',version=7)
    job=claim(c)
    assert job['specialty']=='Conhecimento'
    finish(c,job,simulate(job['payload']).model_dump())
    denied(lambda:order(code,action='rascunho',version=7,id=job['id']))
    order(code,user='Ana',action='rascunho',version=7,id=job['id'])
    doc=run(c,'Aurora','Ana',Action(op='state'))['documents'][-1]
    assert doc['body']['origem']['trabalho']==job['id'] and not doc['approval']
    approval=Action(op='approve',id=doc['id'],text='Revisão independente')
    denied(lambda:run(c,'Aurora','Ana',approval))
    assert run(c,'Aurora','Carla',approval)['id']
    print('Resposta material e proposta de DNA com aprovação independente OK')
