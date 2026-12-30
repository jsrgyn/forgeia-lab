from typing import Literal
from fastapi import Request
from pydantic import BaseModel, Field
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb
import backlog as b
import evo, falhas, motor, pessoal, protecao, providers
from agents import Contract, SPECIALTIES, TEAMS
from catalog import router, identity, require, resolve, digest, connect

class Order(BaseModel,extra='forbid'):
    action:Literal['listar','solicitar','pausar','retomar','cancelar','reprocessar','rascunho','conteudo','liberar']='listar'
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

def aviso(t):return ''.join('. Proteção: '+protecao.nota(a) for a in t['info'].get('protecao') or [])
def etapas(c,jobs):
    """Os passos de cada trabalho na rodada em curso, em números. O conteúdo tem consulta própria, com permissão."""
    P={}
    for t in c.execute("SELECT job,corrida,n,tipo,info,created,guarda IS NOT NULL AND ate>created+interval '1 minute' AND ate>now() AND tipo<>'entrega' AS conteudo FROM agent_turns WHERE job=ANY(%s) ORDER BY job,corrida,n",([j['id'] for j in jobs],)):P.setdefault(t['job'],[]).append(t)
    for j in jobs:
        L=[t for t in P.get(j['id'],[]) if t['corrida']==motor.rodada(j) and t['tipo']!='entrega'];i=lambda t:t['info']
        j['passos']=[] if motor.ambiente.trial() else [dict(n=t['n'],hora=t['created'],conteudo=t['conteudo'],texto=
            f"Contexto montado: {', '.join(p['parte'] for p in i(t)['partes'])}"+('. '+'; '.join(i(t)['cortes']) if i(t)['cortes'] else '')+aviso(t) if t['tipo']=='contexto' else
            'Uma pessoa respondeu' if t['tipo']=='pessoa' else
            f"Ferramenta: {i(t)['nome']}{', recusada' if i(t)['erro'] else ''}"+aviso(t) if t['tipo']=='ferramenta' else
            f"{i(t)['modelo']} · {i(t)['nome']}: {i(t)['tokens']} tokens, {i(t)['custo']}"+(f", pediu {len(i(t)['ferramentas'])} ferramenta(s)" if i(t)['ferramentas'] else ', bloqueado' if i(t).get('bloqueio') else ', voltou para correção' if i(t).get('corrigida') else ', fora do formato' if i(t).get('fora') else ', entregou')+aviso(t) if 'tokens' in i(t) else i(t)['modelo']) for t in L]
        last=next((a for a in reversed(j['audit']) if isinstance(a,dict) and a.get('erro')),None) if j['state']=='falhas' else None
        j['erro'],j['parcial']=(falhas.frase('posse') if last['erro']=='Prazo de posse expirado' else last['erro'],(last.get('saida') or {}).get('parcial')) if last else ('',None)
        end=j['audit'][-1] if j['audit'] else None;j['conferir']=dict(motivos=end['conferir'],entrega=providers.corpo(end['resultado']['saida'])) if j['state']=='aguardando' and isinstance(end,dict) and 'conferir' in end else None
def pessoais(c,project,person,jobs):
    """Troca marcador por dado pessoal nos resultados, só para quem pode ver e enquanto durar a guarda."""
    M={};rodada={j['id']:motor.rodada(j) for j in jobs}
    for r in c.execute("SELECT job,corrida,guarda->'marcas' m FROM agent_turns WHERE job=ANY(%s) AND tipo='entrega' AND guarda ? 'marcas' AND ate>now() ORDER BY n",([j['id'] for j in jobs],)):
        # O número do marcador recomeça a cada rodada: só vale o da atual.
        if r['corrida']==rodada[r['job']]:M.setdefault(r['job'],{}).update(r['m'])
    if not M:return
    x=evo.Ctx(c,c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'],project,person,protecao.AREA,{},0,lambda *a:None);may=protecao.ve(x)
    for j in jobs:
        if j['id'] not in M:continue
        j['pessoal']='Este resultado mostra dado pessoal. O modelo recebeu só marcadores.' if may else 'Dado pessoal aparece como marcador. Sua função não permite ver o valor.'
        if may:j.update({k:protecao.devolve(j[k],M[j['id']]) for k in ('entrega','conferir','parcial') if j.get(k)})
def gerencia(c,project,person):
    import access
    return not access.ACTIVE or 'Gerenciar modelo' in access.effective(c,access.row(c,project,person))
def conteudo(c,project,person,ident):
    """Modo verboso: o que foi enviado e recebido, só para quem gerencia modelo e enquanto durar a guarda."""
    import access
    access.check(c,project,person,'Gerenciar modelo');j=c.execute('SELECT id,audit FROM jobs WHERE project=%s AND id=%s',(project,ident)).fetchone();require(j,404)
    rows=c.execute("SELECT n,tipo,info,guarda FROM agent_turns WHERE job=%s AND corrida=%s AND guarda IS NOT NULL AND ate>created+interval '1 minute' AND ate>now() AND tipo<>'entrega' ORDER BY n",(ident,motor.rodada(j))).fetchall();require(rows,404,'Não há conteúdo guardado. Ligue o modo verboso na configuração do agente antes do trabalho')
    import admin
    admin.log(c,c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id'],person,motor.AREA,'ver conteúdo',dict(trabalho=ident,passos=len(rows)))
    return [dict(n=r['n'],tipo=r['tipo'],titulo={'contexto':'Enviado ao modelo','modelo':r['info'].get('modelo','Modelo'),'ferramenta':r['info'].get('nome',''),'pessoa':'Resposta de uma pessoa'}[r['tipo']],
        partes={k:v for k,v in (('Instrução',r['guarda'].get('instrucao')),('Pedido',r['guarda'].get('texto') if r['tipo']=='contexto' else ''),('Pedido à ferramenta',r['guarda'].get('argumentos')),('Resposta',r['guarda'].get('texto') if r['tipo']!='contexto' else ''),('Ferramentas pedidas',[p['nome'] for p in r['guarda'].get('pedidos') or []]),('Resumo do raciocínio',(r['guarda'].get('raciocinio') or 'O provedor não informou') if r['tipo']=='modelo' else '')) if v}) for r in rows]
def equipe(jobs,version):
    """Quem trabalhou nesta versão da demanda e com que modelo."""
    out=[]
    for j in reversed(jobs):
        m=((j['result'] or {}).get('saida') or {}).get('metricas') or {}
        if j['version']==version and m.get('conexao'):out.append(dict(trabalho=j['id'],especialidade=j['specialty'],agente=(j['result']['saida'].get('agente') or {}).get('nome',''),modelo=m['modelo'],conexao=m['conexao'],voltas=m.get('voltas'),tokens=m['tokens_entrada']+m['tokens_saida'],custo=m['custo'],troca=bool(m.get('troca'))))
    return out
def reason(job):
    """Motivo da espera por provedor, ou vazio. Só vale o último registro do trabalho."""
    last=job['audit'][-1] if job['audit'] else {}
    if job['state']!='aguardando' or not isinstance(last,dict):return ''
    return last.get('motivo','') if 'provedor' in last else 'Espera uma pessoa: '+last['pausa']['texto'] if 'pausa' in last else ''


def waits(c,project,ident):
    job=c.execute('SELECT state,audit FROM jobs WHERE project=%s AND id=%s',(project,ident)).fetchone()
    return bool(job and reason(job))


def manage(c,project,person,order,origem=''):
    role=b.context(c,project,person)
    c.execute("SELECT pg_advisory_xact_lock(hashtext(%s))",('fila:'+project,))
    if order.action=='conteudo':return dict(conteudo=conteudo(c,project,person,order.id))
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
        import atividades
        c.execute("""INSERT INTO jobs(project,code,version,specialty,emergency,priority,prazo,requested_by,payload,audit)
            VALUES (%s,%s,%s,%s,%s,%s,%s::date+1,%s,%s,%s) ON CONFLICT DO NOTHING""",
            (*args,kind,order.emergency,weight,atividades.prazos(c).get(order.code),person,Jsonb(data.model_dump()),Jsonb(audit)))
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
    elif order.action=='liberar':
        # A entrega que uma regra segurou só passa por outra pessoa que pode aprovar entregas.
        import access
        access.check(c,project,person,'Aprovar entrega');held=c.execute("SELECT requested_by,audit FROM jobs WHERE project=%s AND code=%s AND version=%s AND id=%s AND state='aguardando'",(*args,order.id)).fetchone();end=held['audit'][-1] if held and held['audit'] else {}
        require(isinstance(end,dict) and 'conferir' in end,409,'Não há entrega para conferir');require(held['requested_by']!=person or b.people.alone(c),403,'Quem pediu o trabalho não libera a entrega. Peça a outra pessoa');require(order.reason.strip(),422,'Escreva o que você conferiu')
        c.execute("UPDATE jobs SET state='concluído',result=%s,audit=audit||%s WHERE project=%s AND id=%s",(Jsonb(end['resultado']),Jsonb([{'ator':person,'ação':'liberar','motivo':order.reason.strip(),'utc':evo.now()}]),project,order.id))
    elif order.action!='listar':
        require(role=='Operações' or (role=='Autoria' and order.action!='reprocessar'))
        # Trabalho que aguarda provedor volta à fila por decisão de uma pessoa, depois que houver um apto.
        if order.action=='retomar' and waits(c,project,order.id):
            held=c.execute('SELECT specialty,audit FROM jobs WHERE project=%s AND id=%s',(project,order.id)).fetchone();e=motor.atende(c,project,person,held['specialty'],motor.dono(held))
            require(e['apt'],409,e['reason']);require('pausa' not in held['audit'][-1],409,'Este trabalho espera a decisão de uma pessoa')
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
    etapas(c,jobs)
    nomes(c,project,jobs)
    pessoais(c,project,person,jobs)
    from scheduler import vagas;v=vagas(c);return dict(vagas=v,equipe=equipe(jobs,order.version),verboso=not motor.ambiente.trial() and gerencia(c,project,person),jobs=jobs,choices=choices,blocked=blocked,role=role,engines={k:motor.atende(c,project,person,k) for k in choices})

@router.post('/jobs/{project}')
def route(project:str,order:Order,request:Request):
    person=identity(request,project)
    with connect() as db:
        from catalog import authorize
        c=db.cursor(row_factory=dict_row)
        authorize(c,request,project,person,'Ler' if order.action in ('listar','conteudo') else 'Executar','demandas')
        return manage(c,project,person,order,'tela')
