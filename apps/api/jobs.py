from typing import Literal
from fastapi import Request
from pydantic import BaseModel, Field
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb
import backlog as b
import motor, pessoal, providers
from agents import Contract, SPECIALTIES, TEAMS
from catalog import router, identity, require, resolve, digest, connect

class Order(BaseModel,extra='forbid'):
    action:Literal['listar','solicitar','pausar','retomar','cancelar','reprocessar','rascunho']='listar'
    code:str
    version:int
    specialty:str=''
    emergency:bool=False
    id:int=0
    reason:str=Field(default='',max_length=350)

def nomes(c,project,jobs):
    """Quem lê o resultado vê pessoas e agentes do cadastro, não a chave interna nem um nome de exemplo."""
    import access,roster
    pool=roster.roster(c,c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'],project) if access.extras(project) and any(j['result'] for j in jobs) else {}
    for j in jobs:
        if not j['result']:
            continue
        agent=(j['result']['saida'].get('agente') or {}).get('id')
        boss=pool.get((pool.get(agent) or {}).get('superior') or '')
        j.update(entrega=providers.corpo(j['result']['saida']),responsavel_nome=b.people.label(project,j['result']['responsavel']),
            chefe_nome=boss['label'] if boss else '' if agent else j['result']['lider'])

def allowed(event):
    state=event['state']
    if state in ('Cancelada','Rejeitada'):
        return []
    if not event['content']['regras']:
        return ['Analista']
    options=['Suporte']
    options+={
        b.A:['Analista'],b.S:['Analista'],b.V:['Arquiteto','Líder técnico'],
        b.P:['Líder técnico'],b.D:['Programador'],b.Q:['QA'],b.T:['Documentador'],
        b.E:['Implantação'],b.F:['Implantação'],'Devolvida':['Analista']
    }.get(state,[])
    if b.R in event['decisions']:
        options.append('Conhecimento')
    return options

# Documentos aprovados que todo trabalho leva consigo.
CONTEXT={'global':'regras globais','sistema':'regras do sistema','modulo':'regras do módulo','metamodelo':'modelo de dados','fisico':'relações do banco','codigo':'regras de código'}

def pinned(c,project,event):
    # Acesso somente às versões aprovadas do projeto, dentro da transação.
    c.execute("SELECT pg_advisory_xact_lock(hashtext(%s))",(project,))
    rows=c.execute("""SELECT DISTINCT ON (d.data->>'key') d.id,d.data,a.id approval
      FROM ledger d JOIN ledger a ON a.project=d.project AND a.kind='approval'
        AND a.data->>'document'=d.id::text
      WHERE d.project=%s AND d.module=%s AND d.kind='document'
      ORDER BY d.data->>'key', d.id DESC""",(project,b.people.module(project))).fetchall()
    docs={r['data']['key']:dict(id=r['id'],approval=r['approval'],version=r['data']['version'],
          hash=digest(r['data']),body=r['data']['body']) for r in rows}
    missing=[label for key,label in CONTEXT.items() if key not in docs]
    require(not missing,409,'Esta fábrica ainda não tem regras suficientes para executar. Cadastre e aprove: '+', '.join(missing))
    rules,conflict=resolve(docs)
    require(not conflict,409,'Conflito obrigatório no DNA')
    return dict(documentos=docs,regras=rules,revisao_humana=event['decisions'].get(b.R))

def reason(job):
    """Motivo da espera por provedor, ou vazio. Só vale o último registro do trabalho."""
    last=job['audit'][-1] if job['audit'] else {}
    return last.get('motivo','') if job['state']=='aguardando' and isinstance(last,dict) and 'provedor' in last else ''


def waits(c,project,ident):
    job=c.execute('SELECT state,audit FROM jobs WHERE project=%s AND id=%s',(project,ident)).fetchone()
    return bool(job and reason(job))


def manage(c,project,person,order,origem=''):
    role=b.context(c,project,person)
    c.execute("SELECT pg_advisory_xact_lock(hashtext(%s))",('fila:'+project,))
    if order.action not in ('listar','cancelar','pausar'):
        import gov116
        gov116.stop(c,project,person,team=SPECIALTIES.get(order.specialty,''),tool='Fila de trabalho')
    items=b.history(c)
    require(order.code in items,404)
    event=items[order.code][-1]
    require(event['version']==order.version,409,'Versão mudou. Atualize o backlog.')
    deps=event['content']['dependencias']
    blocked=[d for d in deps if items[d][-1]['state']!=b.Z]
    choices=[] if blocked else allowed(event)
    args=(project,order.code,order.version)
    if order.action=='solicitar':
        kind=order.specialty
        require(kind in choices,409,'Etapa ou dependência incompatível')
        require(role in ('Autoria','Operações') or (role=='QA' and kind=='QA'))
        require(not order.emergency or role=='Operações')
        team=SPECIALTIES[kind]
        leader,duty=TEAMS[team]
        human=b.people.responsible(project,duty,person)
        data=Contract.model_validate(dict(demanda=dict(projeto=project,codigo=order.code,
            versao=order.version,hash=event['hash']),entrada=event['content'],
            contexto=pinned(c,project,event),especialidade=kind,setor=team,lider=leader,responsavel=human,
            saida={},incertezas=[],evidencias=[event['evidence'],event['hash']],duracao_ms=0,erro=None))
        weight=c.execute("SELECT count(*) n FROM (SELECT DISTINCT ON(code) event->'content'->'dependencias' d FROM demand_events ORDER BY code,version DESC) u WHERE d ? %s",(order.code,)).fetchone()['n']*10
        weight+=dict(Alta=3,Média=2,Baixa=1)[event['content']['prioridade']]
        import access,roster,durable
        audit=roster.dispatch(c,project,kind,order.code) if access.extras(project) else []
        if origem and not motor.ambiente.trial():audit=[dict(origem=origem),*audit]
        c.execute("""INSERT INTO jobs(project,code,version,specialty,emergency,priority,requested_by,payload,audit)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING""",
            (*args,kind,order.emergency,weight,person,Jsonb(data.model_dump()),Jsonb(audit)))
        if c.rowcount and access.extras(project) and durable.config(c)=='durável':
            c.execute("""UPDATE jobs SET engine='durável' WHERE project=%s AND code=%s AND version=%s AND specialty=%s""",(*args,kind))
    elif order.action=='rascunho':
        require((c.execute('SELECT role FROM members WHERE project=%s AND person=%s',(project,person)).fetchone() or {}).get('role')=='autor')
        source=c.execute("""SELECT result FROM jobs WHERE project=%s AND code=%s AND version=%s
          AND id=%s AND specialty='Conhecimento' AND state='concluído'""",(*args,order.id)).fetchone()
        require(source and b.R in event['decisions'],409,'Falta proposta revisada')
        current=pinned(c,project,event)['documentos']['modulo']
        result=source['result']
        require(result['contexto']['documentos']['modulo']['id']==current['id'],409,'DNA mudou. Revise a proposta.')
        require(not c.execute("""SELECT 1 FROM ledger WHERE kind='document' AND data->>'key'='modulo'
          AND id>%s""",(current['id'],)).fetchone(),409,'Já existe revisão pendente')
        draft=dict(key='modulo',version=current['version']+1,critical=False,
            body={**current['body'],'proposta':result['saida']['proposta_DNA'],
                  'origem':dict(trabalho=order.id,revisao=event['decisions'][b.R],demanda=order.code)})
        c.execute("""INSERT INTO ledger(project,module,actor,kind,data)
            VALUES (%s,%s,%s,'document',%s)""",(project,b.people.module(project),person,Jsonb(draft)))
    elif order.action!='listar':
        require(role=='Operações' or (role=='Autoria' and order.action!='reprocessar'))
        # Trabalho que aguarda provedor volta à fila por decisão de uma pessoa, depois que houver um apto.
        if order.action=='retomar' and waits(c,project,order.id):
            held=c.execute('SELECT specialty,audit FROM jobs WHERE project=%s AND id=%s',(project,order.id)).fetchone();e=motor.atende(c,project,person,held['specialty'],motor.dono(held))
            require(e['apt'],409,e['reason'])
            # Ponte fechada: retomar é a escolha da pessoa por outro modelo.
            if motor.fixado(held)==pessoal.ID and not pessoal.estado(project,person)['trabalhos']:c.execute('UPDATE jobs SET audit=audit||%s WHERE project=%s AND id=%s',(Jsonb([dict(modelo_escolhido='',motivo_troca='Ponte pessoal fechada: a pessoa escolheu seguir com o modelo da fábrica',ator=person)]),project,order.id))
        states,target={'pausar':(['fila','executando'],'pausado'),'retomar':(['pausado','aguardando'] if waits(c,project,order.id) else ['pausado'],'fila'),
            'cancelar':(['fila','executando','pausado','aguardando','falhas'],'cancelado'),
            'reprocessar':(['falhas'],'fila')}[order.action]
        if order.action in ('retomar','reprocessar'):
            held=c.execute("SELECT id,project,code,specialty,requested_by,payload,state,attempts,audit FROM jobs WHERE project=%s AND id=%s",(project,order.id)).fetchone()
            require(not held or not any(gov116.covers(s,held) for s in gov116.stops(c,project)),423,'Trabalho retido por emergência')
        row=c.execute("""UPDATE jobs SET state=%s,slot=NULL,lease=NULL,token=NULL,
          attempts=CASE WHEN %s='reprocessar' THEN 0 WHEN state='executando' THEN attempts-1 ELSE attempts END,
          available=clock_timestamp(),
          audit=audit||jsonb_build_array(jsonb_strip_nulls(jsonb_build_object('ator',%s::text,'ação',%s::text,'utc',now(),'motivo',nullif(%s::text,''))))
          WHERE project=%s AND code=%s AND version=%s AND id=%s AND state=ANY(%s)
          RETURNING id""",(target,order.action,person,order.action,order.reason.strip(),*args,order.id,states)).fetchone()
        require(row,409,'Controle indisponível')
    jobs=c.execute("""SELECT id,version,specialty,emergency,state,attempts,available,beat,lease,
      result,audit,payload->'contexto' AS contexto FROM jobs WHERE project=%s AND code=%s ORDER BY id DESC LIMIT 100""",args[:2]).fetchall()
    for j in jobs:
        j['waits']=reason(j)
    nomes(c,project,jobs)
    return dict(jobs=jobs,choices=choices,blocked=blocked,role=role,engines={k:motor.atende(c,project,person,k) for k in choices})

@router.post('/jobs/{project}')
def route(project:str,order:Order,request:Request):
    person=identity(request,project)
    with connect() as db:
        from catalog import authorize
        c=db.cursor(row_factory=dict_row)
        authorize(c,request,project,person,'Ler' if order.action=='listar' else 'Executar','demandas')
        return manage(c,project,person,order,'tela')
