"""Atividades: uma visão conjunta de demandas, execuções, planos, tarefas de plano e delegações.
Aqui não há outro motor. A situação comum é calculada a partir da origem, e toda decisão é gravada pela origem, com as regras dela."""
from contextvars import ContextVar
from datetime import date,datetime,timedelta,timezone
from fastapi import HTTPException,Request
import access,ausencias,backlog,delegation,filas,jobs,listas,orch58,corridas,partidas,people,percurso,providers,responsaveis,roster
from agents import SPECIALTIES
from backlog import MATRIX,Z,A,V,D,I,T,U,L,E,F,S,P,R
from catalog import authorize,connect,dict_row,digest,identity,require,router
from time import monotonic

AREA='Atividades'
# Fuso da fábrica em uso neste pedido. Cada pedido tem o seu.
_zona=ContextVar('forgeia_zona',default='America/Sao_Paulo')
TIPOS=('Demanda','Execução','Plano','Tarefa de plano','Delegação','Ajuste de arquivo','Revisão de arquivo','Tarefa de equipe','Etapa de fluxo','Trabalho de setor')
# Quem cuida de cada tipo que nasce num executor: a mesma forma de listar, explicar e responder.
MOTORES={'Tarefa de equipe':partidas,'Etapa de fluxo':corridas,'Trabalho de setor':percurso}
ARQUIVO=('Ajuste de arquivo','Revisão de arquivo')
SITUACOES=('Na fila','Em andamento','Com dúvida','Aguardando aprovação','Devolvida','Pausada','Bloqueada','Finalizada','Cancelada')
FIM=('Finalizada','Cancelada')
VISOES={'decidir':'Para eu decidir','meus':'Meus setores e agentes','tudo':'Tudo'}
PRAZOS={'vencido':'Vencido','proximo':'Vence em 2 dias','com':'Com prazo','sem':'Sem prazo'}
DECISOES={'aprovar':'Aprovar','avancar':'Registrar etapa','reprovar':'Reprovar','devolver':'Devolver para revisão','responder':'Responder dúvida','reenviar':'Corrigir e reenviar','retomar':'Retomar','pausar':'Pausar','cancelar':'Cancelar'}
LOTE=('aprovar','pausar','retomar')
MAX_LOTE=20
TEXTO=350
WORK=(A,V,D,I,T)
STEP=('Especificar','Planejar','Programar','Integrar','Documentar')
ORDERS=dict(movimento='movimento',codigo=lambda x:(len(x['codigo']),x['codigo']),titulo='titulo',tipo='tipo',setor='setor_nome',agente='agente_nome',responsavel='responsavel_nome',situacao=lambda x:SITUACOES.index(x['situacao']),prioridade=lambda x:{'Alta':1,'Média':2,'Baixa':3}.get(x['prioridade'],4),prazo='prazo')
FEZ={'aprovar':'aprovou','avancar':'registrou a etapa','reprovar':'reprovou','devolver':'devolveu','responder':'respondeu','reenviar':'corrigiu e reenviou','retomar':'retomou','pausar':'pausou','cancelar':'cancelou'}


# ---------- Equivalência ----------
def de_demanda(state,action,run=()):
    """`run`: estados das execuções da versão atual."""
    if state==Z:return 'Finalizada'
    if state in ('Cancelada','Rejeitada'):return 'Cancelada'
    if state=='Devolvida':return 'Devolvida'
    if 'pergunta' in run:return 'Com dúvida'
    if state=='Bloqueada':return 'Pausada' if action=='Bloquear' else 'Bloqueada'
    if state=='Falha':return 'Bloqueada'
    if 'executando' in run:return 'Em andamento'
    if state in WORK:
        # O agente entregou e uma pessoa ainda precisa aceitar para a etapa andar.
        return 'Aguardando aprovação' if 'concluído' in run and not {'fila','pausado','falhas','aguardando'}&set(run) else 'Na fila'
    return 'Aguardando aprovação'
def de_execucao(state,ask=False,error=False):
    if state=='aguardando':return 'Com dúvida' if ask else 'Bloqueada'
    if state=='pausado':return 'Bloqueada' if error else 'Pausada'
    return {'fila':'Na fila','executando':'Em andamento','falhas':'Bloqueada','concluído':'Finalizada','respondido':'Finalizada','cancelado':'Cancelada'}[state]
def de_plano(status,waits=False):
    if status in ('Aprovado','Executando') and waits:return 'Bloqueada'
    return {'Aguardando aprovação':'Aguardando aprovação','Aguardando aprovação final':'Aguardando aprovação','Aprovado':'Na fila','Executando':'Em andamento','Pausado':'Pausada','Limite atingido':'Bloqueada','Intervenção humana':'Bloqueada','Devolvido':'Devolvida','Entregue':'Finalizada','Cancelado':'Cancelada'}[status]
def de_tarefa(status,feedback='',plan=''):
    if status=='fila':return 'Pausada' if plan=='Pausado' else 'Devolvida' if feedback else 'Na fila'
    return {'planejada':'Na fila','executando':'Em andamento','revisão':'Aguardando aprovação','aprovada':'Finalizada','falhas':'Bloqueada','bloqueada':'Bloqueada','laço detectado':'Bloqueada','cancelada':'Cancelada'}[status]
def de_arquivo(tipo,status,agente):
    if status=='Aberto':return 'Na fila' if agente else 'Aguardando aprovação' if tipo=='Revisão' else 'Devolvida'
    return {'Com dúvida':'Com dúvida','Concluído':'Finalizada','Cancelado':'Cancelada'}[status]
def de_delegacao(status,last=''):
    if status=='Intervenção humana':return 'Com dúvida' if last=='doubt' else 'Bloqueada'
    return {'Fila':'Na fila','Executando':'Em andamento','Pausada':'Pausada','Falha':'Bloqueada','Limite atingido':'Bloqueada','Ciclo interrompido':'Bloqueada','Entregue':'Finalizada','Cancelada':'Cancelada'}[status]


# ---------- Quem olha ----------
class Olhar:
    """A pessoa, o que ela pode gravar e quem ela substitui agora."""
    def __init__(o,c,project,person):
        o.c,o.project,o.person=c,project,person;o.role=backlog.context(c,project,person);o.org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id']
        r=access.row(c,project,person) if access.ACTIVE else None;o.admin=bool(r and r['admin']);o.acts=set(access.effective(c,r,resource='demandas')) if r else {'Ler','Editar','Executar'}
        strict=set(access.effective(c,r,'Restrita','demandas')) if r else o.acts|{'Exportar'};o.restrita,o.exporta='Ler' in strict,'Exportar' in strict
        if r and 'Aprovar entrega' in strict:o.acts.add('Aprovar entrega')
        o.limited=access.confined(c);lim=c.execute('SELECT lab_nodes() n,lab_agents() a').fetchone() if o.limited else dict(n=[],a=[])
        o.nodes,o.agents=set(lim['n'] or []),set(lim['a'] or []);o.replaces=ausencias.replaced(c,person);o.me={person}|o.replaces;o.rows={r['person']:r for r in people.factory(project).rows}
    def name(o,p):return (o.rows.get(p) or {}).get('name') or p or ''
    def on(o,p):r=o.rows.get(p);return bool(r and r['active'] and not r['blocked'])
    def every(o,fn):return access.aberta(o.c,fn) if o.limited else fn()
    def reaches(o,node,agent):return not o.limited or node in o.nodes or agent in o.agents


def planos(c,project):
    return [r['info'] for r in c.execute(listas.LATEST,(orch58.AREA,'plan',project,orch58.ENV))]
def delegacoes(c):
    return [r['i'] for r in c.execute("SELECT DISTINCT ON (info->'item'->>'id') info->'item' i FROM admin_log WHERE area=%s AND info ? 'item' ORDER BY info->'item'->>'id',seq DESC",(delegation.AREA,))]
def prazos(c):
    return {r['code']:r['d'] for r in c.execute("SELECT DISTINCT ON (info->>'code') info->>'code' code,info->>'prazo' d FROM admin_log WHERE area=%s AND action='prazo' ORDER BY info->>'code',seq DESC",(AREA,)) if r['d']}
def quando(t):return datetime.fromtimestamp(t,timezone.utc).isoformat() if t else None


def projeta(o,abertas=False,so=None):
    """Todas as atividades que a pessoa alcança, uma linha por item de origem. `abertas` deixa de fora o que já terminou. `so` limita a uma demanda."""
    c=o.c;fim=(Z,'Cancelada','Rejeitada');out=[]
    agents,where,nodes,due,owners,plans,tasks=o.every(lambda:(roster.roster(c,o.org,o.project),roster.places(c),roster.sectors(c),prazos(c),responsaveis.current(c,o.org,o.project,'Demandas'),[] if so else planos(c,o.project),[] if so else delegacoes(c)))
    place=lambda n:nodes.get(n,{}).get('name','')
    def row(**x):
        a=agents.get(x.get('agente') or '');x.setdefault('agente','');x.setdefault('setor','');x.update(setor_nome=place(x['setor']) or x.pop('equipe',''),agente_nome=(a and a['label']) or x.get('agente_nome') or '',solicitante_nome=o.name(x['solicitante']),responsavel_nome=o.name(x['responsavel']));x.pop('equipe',None);out.append(x)
    # Execuções primeiro: a situação da demanda depende das que estão na versão atual.
    # O registro inteiro da execução é grande; daqui sai só o que a lista mostra.
    J=c.execute(f"""SELECT j.id,j.code,j.version,j.specialty,j.state,j.emergency,j.requested_by,j.attempts,coalesce(j.audit->-1->>'utc',j.beat::text,j.available::text) utc,
        CASE WHEN j.state='aguardando' THEN coalesce((j.audit->-1->'saida') ? 'pergunta',false) ELSE false END ask,CASE WHEN j.state='pausado' THEN coalesce((j.audit->-1) ? 'erro',false) ELSE false END error,
        jsonb_array_length(jsonb_path_query_array(j.audit,'$[*].ator')) marks,ag.who,ag.nome FROM jobs j
        LEFT JOIN LATERAL (SELECT x->>'agent' who,x->>'author' nome FROM jsonb_array_elements(j.audit) WITH ORDINALITY t(x,n) WHERE x ? 'agent' ORDER BY n DESC LIMIT 1) ag ON true
        WHERE j.tarefa='' AND {"j.state NOT IN ('concluído','respondido','cancelado')" if abertas else 'true'} AND (%s::text IS NULL OR j.code=%s) ORDER BY j.id""",(so,so)).fetchall()
    run={}
    for j in J:run.setdefault((j['code'],j['version']),[]).append('pergunta' if j['ask'] else j['state'])
    # Sem junção: logo depois de uma carga grande, o banco ainda supõe a tabela pequena e a junção passava do tempo limite.
    X={};onde={r['code']:r['node'] for r in c.execute('SELECT code,node::text node FROM assignments WHERE org=%s AND (%s::text IS NULL OR code=%s)',(o.org,so,so))}
    for r in c.execute(f"""SELECT u.code,u.version,u.event->>'state' s,u.event->>'action' a,u.event->>'author' author,u.event->'editors' editors,u.event->>'utc' utc,left(u.event->'content'->>'problema',200) title,
        u.event->'content'->>'prioridade' prio,u.event->'content'->>'responsavel' resp FROM (SELECT DISTINCT ON(code) code,version,event FROM demand_events WHERE %s::text IS NULL OR code=%s ORDER BY code,version DESC) u""",(so,so)):
        r['node']=onde.get(r['code']);r['who']=owners.get(r['code']) or responsaveis.key(o.project,r['resp']);X[r['code']]=r
        if abertas and r['s'] in fim:continue
        sit=de_demanda(r['s'],r['a'],run.get((r['code'],r['version']),()))
        row(id='demanda-'+r['code'],tipo='Demanda',codigo=r['code'],titulo=r['title'],setor=r['node'] or '',solicitante=r['author'],responsavel=r['who'],situacao=sit,etapa=r['s'],prioridade=r['prio'],prazo=due.get(r['code']),movimento=r['utc'],versao=str(r['version']),
            origem=dict(tela='Demandas',registro=r['code']),autores=[r['author'],*(r['editors'] or [])],risco='Baixo' if r['s'] in (S,P,R) and r['prio']!='Alta' else 'Alto' if r['s'] in (E,F,L,U) or r['prio']=='Alta' else 'Médio',demanda=r['code'])
    for j in J:
        d=X.get(j['code']);a=agents.get(j['who'] or '',{})
        # Pela porta do agente a pessoa alcança a execução sem alcançar a demanda: o pedido não aparece.
        row(id=f"execucao-{j['id']}",tipo='Execução',codigo=f"{j['code']} · {j['id']}",titulo=j['specialty']+(' · '+d['title'] if d else ''),setor=where.get(j['who'] or '') or (d or {}).get('node') or '',equipe=SPECIALTIES.get(j['specialty'],''),agente=j['who'] or '',agente_nome=j['nome'] or '',solicitante=j['requested_by'],
            responsavel=a.get('human') or (d or {}).get('who') or j['requested_by'],situacao=de_execucao(j['state'],j['ask'],j['error']),etapa=j['state'],prioridade=(d or {}).get('prio') or 'Média',prazo=due.get(j['code']) if d else None,movimento=j['utc'],versao=digest([j['version'],j['marks'],j['state'] if j['state'] not in ('fila','executando') else ''])[:16],
            origem=dict(tela='Demandas',registro=j['code'],ver='trabalhos'),autores=[(d or {}).get('author')],atual=bool(d and d['version']==j['version']),risco='Alto' if j['emergency'] else 'Baixo',demanda=j['code'])
    for p in plans:
        mine=[t for t in p['tasks'] if t['agent']];seen=[t for t in mine if o.reaches(where.get(t['agent'],''),t['agent'])]
        if o.limited and not seen and p['requester']!=o.person:continue
        inside=len(seen)==len(mine);last=p['status'];sit=de_plano(last,bool(p.get('waits')))
        # Plano que passa por setores fora do alcance aparece só pelo que é daqui, sem o texto do pedido.
        if not (abertas and sit in FIM):
            row(id='plano-'+p['id'],tipo='Plano',codigo='Plano '+p['id'][:8],titulo=p['title'] if inside or p['requester']==o.person else 'Plano com setores fora do seu alcance',setor='',equipe='Vários setores' if len(p['areas'])>1 else p['areas'][0],solicitante=p['requester'],responsavel=p['requester'],situacao=sit,etapa=last,prioridade='Média',
                prazo=quando(p.get('deadline')),movimento=quando(p['at']),versao=digest([last if sit not in ('Na fila','Em andamento') else '',p['plan_version'],len(p['approvals'])])[:16],origem=dict(tela='Orquestração',registro=p['id']),autores=[p['requester'],*p.get('editors',[])],inteiro=inside,risco='Alto',plano=p['id'])
        for t in p['tasks']:
            if t['status']=='planejada' or o.limited and t not in seen:continue
            sit=de_tarefa(t['status'],t.get('feedback'),last)
            if abertas and sit in FIM:continue
            ran=t['runs'][-1]['at'] if t['runs'] else p['at']
            row(id=f"tarefa-{p['id']}.{t['id']}",tipo='Tarefa de plano',codigo='Plano '+p['id'][:8],titulo=t['title']+' · '+p['title'] if inside else t['title'],setor=where.get(t['agent'] or '','') ,equipe=t['area'],agente=t['agent'] or '',agente_nome=t['agent_name'],solicitante=p['requester'],responsavel=t['reviewer_human'],situacao=sit,etapa=t['status'],prioridade='Média',
                prazo=quando(p.get('deadline')),movimento=quando(max(ran,(t.get('approved') or {}).get('at') or 0)),versao=digest([t['status'],t['cycle'],t['reprocess'],last=='Pausado'])[:16],origem=dict(tela='Orquestração',registro=p['id']),autores=[],risco='Médio',plano=p['id'],tarefa=t['id'],revisor=t['reviewer_human'])
    for r in tasks:
        a=agents.get(r['owner'] or '',{});node=where.get(r['owner'] or '','');d=X.get(r['code'])
        if o.limited and not (d or r['owner'] and o.reaches(node,r['owner'])):continue
        sit=de_delegacao(r['status'],r['messages'][-1]['type'] if r['messages'] else '')
        if abertas and sit in FIM:continue
        row(id='delegacao-'+r['id'],tipo='Delegação',codigo=r['code']+' · '+r['id'][:8],titulo=r['function']+(' · '+d['title'] if d else ''),setor=node or (d or {}).get('node') or '',equipe=SPECIALTIES.get(r['function'],''),agente=r['owner'] or '',solicitante=(d or {}).get('author') or '',responsavel=a.get('human') or (d or {}).get('who') or '',situacao=sit,etapa=r['status'],prioridade='Alta' if r['emergency'] else 'Média',
            prazo=quando(r['deadline']),movimento=quando(r['messages'][-1]['utc'] if r['messages'] else r['created']),versao=digest([r['status'],r['steps']])[:16],origem=dict(tela='Coordenação',registro=r['id']),autores=[],risco='Médio',delegacao=r['id'],demanda=r['code'])
    if so:return out
    for t in (*partidas.linhas(o,abertas),*corridas.linhas(o,abertas),*percurso.linhas(o,abertas)):
        if not (abertas and t['situacao'] in FIM):row(**t)
    # Pedidos feitos sobre um arquivo. A decisão é tomada no próprio arquivo, com o conteúdo aberto.
    for r in c.execute(f"""SELECT r.*,f.nome,f.versao FROM file_requests r JOIN files f ON f.org=r.org AND f.id=r.arquivo AND (%s OR f.sensibilidade='Interna') {"WHERE r.situacao IN ('Aberto','Com dúvida')" if abertas else ''} ORDER BY r.criado DESC""",(o.restrita,)):
        a=agents.get(str(r['agente'] or ''),{})
        row(id='arquivo-'+str(r['id']),tipo='Ajuste de arquivo' if r['tipo']=='Ajuste' else 'Revisão de arquivo',codigo=r['nome'],titulo=r['texto'][:200],setor=str(r['node'] or ''),agente=str(r['agente'] or ''),solicitante=r['autor'],responsavel=r['pessoa'] or a.get('human') or r['autor'],
            situacao=de_arquivo(r['tipo'],r['situacao'],r['agente']),etapa=r['situacao'],prioridade='Média',prazo=None,movimento=r['mudou'].isoformat(),versao=digest([r['situacao'],r['texto']])[:16],origem=dict(tela='Arquivos',registro=str(r['entrega'] or r['arquivo'])),autores=[r['autor']],risco='Médio',arquivo=str(r['id']),destino=r['pessoa'],demanda=r['demanda'])
    return out


# ---------- O que cada pessoa pode decidir ----------
def pode(o,x,view=None):
    """Decisões possíveis agora para esta pessoa, na ordem em que a tela mostra. A origem confere de novo ao gravar."""
    s,out=x['etapa'],{};boss=o.role=='Operações' or o.admin
    def add(k,op,need='Editar',**m):
        if need in o.acts:out[k]=dict(op=op,**m)
    if x['tipo']=='Demanda':
        for (src,act),(who,dst,proof) in MATRIX.items():
            if src!=s or who!=o.role:continue
            if act in ('Aprovar','Validar','Rejeitar','Devolver') and o.person in x['autores']:continue
            if act=='Congelar' and view and view['enabled'] and x['codigo'] not in view['codes']:continue
            key={'Aprovar':'aprovar','Congelar':'aprovar','Validar':'aprovar','Rejeitar':'reprovar','Devolver':'devolver','Bloquear':'pausar','Retomar':'retomar','Cancelar':'cancelar'}.get(act,'avancar' if act in STEP else '')
            if key:add(key,act,'Aprovar entrega' if act=='Aprovar' and who=='Operações' else 'Editar',destino=dst,prova=proof)
        if x['situacao']=='Com dúvida' and o.role=='Autoria' and x['autores'][0] in o.me:add('responder','Editar',destino=A)
    elif x['tipo']=='Execução':
        if not x['atual']:return {}
        if x['situacao']=='Com dúvida' and o.role=='Autoria' and x['autores'][0] in o.me:add('responder','Editar',destino=A)
        if o.role in ('Operações','Autoria'):
            if s=='pausado' or x['situacao']=='Bloqueada' and s=='aguardando':add('retomar','retomar','Executar')
            if s=='falhas' and o.role=='Operações':add('retomar','reprocessar','Executar')
            if s in ('fila','executando'):add('pausar','pausar','Executar')
            if s in ('fila','executando','pausado','aguardando','falhas'):add('cancelar','cancelar','Executar')
    elif x['tipo']=='Plano':
        whole=x['inteiro']
        if s=='Aguardando aprovação' and o.role=='Engenharia' and o.person not in x['autores'] and whole:
            for k,op in (('aprovar','approve_plan'),('reprovar','reject_plan'),('devolver','return_plan')):add(k,op,'Ler')
            if not {'Editar','Executar'}&o.acts:out.clear()
        if s=='Aguardando aprovação final' and o.role=='Operações' and o.person not in x['autores'] and whole:add('aprovar','final','Aprovar entrega')
        if s=='Devolvido' and x['autores'][0] in o.me:add('reenviar','revise')
        if boss and whole:
            if s in ('Pausado','Intervenção humana','Limite atingido'):add('retomar','resume','Executar')
            if s in ('Aprovado','Executando'):add('pausar','pause','Executar')
        if s not in ('Entregue','Cancelado') and (boss and whole or o.person==x['autores'][0]):add('cancelar','cancel','Executar')
    elif x['tipo']=='Tarefa de plano':
        if s=='revisão' and (x['revisor'] in o.me or o.admin):add('aprovar','review','Ler');add('devolver','review','Ler')
        if s in ('falhas','bloqueada') and boss:add('retomar','reprocess','Executar')
        if not {'Editar','Executar'}&o.acts:out.clear()
    elif x['tipo'] in MOTORES:out=MOTORES[x['tipo']].pode(o,x) if {'Editar','Executar','Aprovar entrega'}&o.acts else {}
    elif x['tipo'] in ARQUIVO:
        if o.admin or x['autores'][0] in o.me:
            if s=='Com dúvida':add('responder','responder')
            if s in ('Aberto','Com dúvida'):add('cancelar','cancelar')
    else:
        mine=o.admin or x['responsavel'] in o.me and bool(x['agente'])
        if mine and x['situacao']=='Com dúvida':add('responder','resume','Executar')
        elif mine and x['agente'] and s in ('Pausada','Intervenção humana'):add('retomar','resume','Executar')
        if mine and s=='Executando':add('pausar','pause','Executar')
        if x['situacao'] not in FIM and (mine or o.role=='Operações'):add('cancelar','cancel','Executar')
    return {k:out[k] for k in DECISOES if k in out}


def espera(o,x,view=None):
    """Falta uma decisão, e quem olha é quem pode tomá-la."""
    if x['situacao'] in ('Em andamento','Finalizada','Cancelada'):return False
    can=pode(o,x,view)
    if x['tipo']=='Demanda':
        # A dúvida aparece uma vez só, na execução que perguntou.
        if x['situacao']=='Com dúvida':return False
        # Demanda pausada ou devolvida volta por quem escreveu, por quem substitui essa pessoa ou, se ela saiu, por qualquer pessoa da função.
        if 'retomar' in can and not {'aprovar','avancar'}&set(can):return x['autores'][0] in o.me or not o.on(x['autores'][0])
        return bool({'aprovar','avancar'}&set(can))
    if x['tipo']=='Tarefa de plano':return 'aprovar' in can and x['revisor'] in o.me
    if x['tipo'] in MOTORES:return bool(can)
    if x['tipo']=='Delegação':return 'responder' in can and x['responsavel'] in o.me
    if x['tipo'] in ARQUIVO:return x['etapa']=='Aberto' and x['destino'] in o.me or 'responder' in can and x['autores'][0] in o.me
    return bool({'aprovar','responder','reenviar'}&set(can))


def meus(o):
    """Setores sob a responsabilidade da pessoa, com o que está abaixo, e os agentes dela ou desses setores."""
    c=o.c;own=[str(r['id']) for r in c.execute('SELECT id FROM nodes WHERE owner_name=%s AND NOT archived',(o.person,))];inside=set(access.spread(c,own)) if own else set()
    agents={k for k,r in roster.roster(c,o.org,o.project).items() if r['human']==o.person}|{r['agent'] for r in c.execute('SELECT agent FROM agent_nodes WHERE node::text=ANY(%s)',(list(inside),))}
    return lambda x:o.limited or x['setor'] in inside or x['agente'] in agents or o.person in (x['responsavel'],x['solicitante'])


def no_prazo(x,want):
    d=x['prazo'];late=d and x['situacao'] not in FIM
    if want=='com':return bool(d)
    if want=='sem':return not d
    if not late:return False
    left=(fim_do_prazo(d)-datetime.now(timezone.utc)).total_seconds();return left<0 if want=='vencido' else 0<=left<=2*86400
def fim_do_prazo(d):
    """Prazo só com data vale até o fim do dia, no fuso da fábrica."""
    if len(d)==10:return datetime.combine(date.fromisoformat(d)+timedelta(days=1),datetime.min.time(),people.ZoneInfo(_zona.get()))
    return datetime.fromisoformat(d)
SECRETO=('arquivo','destino','autores','revisor','atual','inteiro','tarefa','plano','delegacao','demanda','partida','nome_tarefa','pedido','viva')
def limpa(o,x,view):return dict({k:v for k,v in x.items() if k not in SECRETO},decide=espera(o,x,view),atrasada=no_prazo(x,'vencido'),lote=[k for k in pode(o,x,view) if k in LOTE and x['risco']=='Baixo'])


def lista(o,args):
    _zona.set(people.factory(o.project).zone);args=dict(args);visao=args.pop('visao','tudo');modo=args.pop('modo','lista');require(visao in VISOES and modo in ('lista','quadro'),422,'Escolha uma das visões')
    p=listas.Pedido(args,ORDERS,dict(setor=None,agente=None,situacao=SITUACOES,prazo=tuple(PRAZOS),responsavel=None,tipo=TIPOS),'-movimento')
    view=filas.chosen(o.c);rows=projeta(o,abertas=visao=='decidir')
    if visao=='decidir':rows=[x for x in rows if espera(o,x,view)]
    elif visao=='meus':mine=o.every(lambda:meus(o));rows=[x for x in rows if mine(x)]
    pick=lambda k,n:sorted(({'id':a,'nome':b} for a,b in {(x[k],x[n]) for x in rows if x[k]}),key=lambda v:listas.folded(v['nome']))[:300]
    options=dict(setor=pick('setor','setor_nome'),agente=pick('agente','agente_nome'),responsavel=pick('responsavel','responsavel_nome'),situacao=list(SITUACOES),prazo=[dict(id=k,nome=v) for k,v in PRAZOS.items()],tipo=list(TIPOS))
    tests={k:(lambda x,v,k=k:x[k]==v) for k in ('setor','agente','situacao','responsavel','tipo')}|{'prazo':no_prazo};look=('codigo','titulo','setor_nome','agente_nome','solicitante_nome','responsavel_nome')
    wanted=p.filters.pop('situacao',None);every=listas.recorte(Todas(p),rows,'id',ORDERS,look,tests)['itens'];count={s:0 for s in SITUACOES}
    for x in every:count[x['situacao']]+=1
    if modo=='quadro':
        out=dict(colunas=[dict(situacao=s,total=count[s],itens=[limpa(o,x,view) for x in every if x['situacao']==s][:20]) for s in SITUACOES if s==(wanted or s)],total=sum(count.values()))
    else:
        found=[x for x in every if not wanted or x['situacao']==wanted];total=len(found);p.page=min(p.page,max(1,-(-total//p.size)));out=p.answer([limpa(o,x,view) for x in found[(p.page-1)*p.size:p.page*p.size]],total)
    return dict(out,contagem=count,opcoes=options,funcao=o.role,visao=visao,substitui=substitui(o))
class Todas:
    """O mesmo pedido, sem página: a contagem por situação usa a busca e os filtros da lista."""
    def __init__(t,p):t.p,t.page,t.size,t.search,t.filters,t.by,t.down=p,1,10**9,p.search,p.filters,p.by,p.down
    def answer(t,items,total):return dict(itens=items)


def substitui(o):
    """Quem a pessoa substitui agora e o que ela não pode decidir no lugar, por faltar a função."""
    out=[]
    for r in o.c.execute("SELECT person,until FROM absences WHERE substitute=%s AND state='Em curso' ORDER BY until",(o.person,)):
        job=people.job(o.project,r['person']) or (o.rows.get(r['person']) or {}).get('responsibility') or '';out.append(dict(pessoa=r['person'],nome=o.name(r['person']),ate=r['until'],funcao=job if job and job!=o.role else ''))
    return out


def contagem(o):
    """Números do menu: só o que está aberto, sem carregar o que já terminou."""
    view=filas.chosen(o.c);n=sum(espera(o,x,view) for x in projeta(o,True)) if o.acts-{'Ler','Exportar','Ver custo'} else 0
    return dict(decidir=n,avisos=o.c.execute('SELECT count(*) n FROM activity_notices WHERE person=%s AND seen IS NULL',(o.person,)).fetchone()['n'])


# ---------- Uma atividade ----------
def acha(o,key):
    """A atividade, só se estiver no alcance. Fora dele a resposta é a mesma de um código que não existe."""
    require(isinstance(key,str) and len(key)<=160,422,'Escolha uma atividade');kind,_,ref=key.partition('-');code=None
    if kind=='demanda':code=ref
    elif kind=='execucao':
        require(ref.isdigit() and len(ref)<=18,404,'Atividade não encontrada');r=o.c.execute('SELECT code FROM jobs WHERE id=%s',(int(ref),)).fetchone();require(r,404,'Atividade não encontrada');code=r['code']
    x=next((x for x in projeta(o,so=code) if x['id']==key),None);require(x,404,'Atividade não encontrada');return x


def trilha(o,x):
    """Decisões tomadas por esta tela, da mais nova para a mais antiga."""
    return [dict(r['info'],quando=r['created'],quem=r['actor']) for r in o.every(lambda:o.c.execute("SELECT actor,created,info FROM admin_log WHERE area=%s AND info->>'atividade'=%s ORDER BY seq DESC LIMIT 100",(AREA,x['id'])).fetchall())]


def ver(o,key):
    _zona.set(people.factory(o.project).zone);x=acha(o,key);view=filas.chosen(o.c);out=dict(limpa(o,x,view),substitui=substitui(o));more=dict(pedido=[],criterios=[],resultados=[],fontes=[],quem=[],linha=[],anterior=None,feito=[],pergunta='')
    c=o.c;n=o.name;line=more['linha'];done=more['feito'];code=x.get('demanda')
    def entrega(j):
        s=(j['result'] or {}).get('saida') or {};src=s.get('fontes',[]);who=s.get('agente')
        more['resultados'].append(dict(titulo=f"{j['specialty']} · versão {j['version']}",conteudo=providers.corpo(s),execucao=j['id']));more['fontes']+=[dict(titulo=f.get('titulo') or str(f.get('fonte','')).removeprefix('md:'),versao=f.get('versao'),trecho=str(f.get('trecho',''))[:600],obrigatoria=bool(f.get('obrigatoria'))) for f in src if isinstance(f,dict)]+[dict(titulo='Memória: '+m['assunto']+('' if m.get('citada') else ' (enviada, não citada)'),versao=None,trecho=m.get('trecho',''),obrigatoria=False) for m in s.get('memorias',[])]
        more['quem'].append(dict(nome=(who or {}).get('nome') or next((a['author'] for a in reversed(j['audit']) if 'author' in a),j['specialty']),codigo=(who or {}).get('codigo',''),versao=(who or {}).get('versao'),papel=j['specialty'],execucao=j['id']))
    def ask(j):
        last=j['audit'][-1] if j['audit'] else {};return (last.get('saida') or {}).get('pergunta','') if j['state']=='aguardando' else ''
    if x['tipo'] in ('Demanda','Execução'):
        events=[r['event'] for r in c.execute('SELECT event FROM demand_events WHERE code=%s ORDER BY version',(code,))]
        runs=c.execute('SELECT id,version,specialty,state,attempts,result,audit,engine,beat,available,requested_by FROM jobs WHERE code=%s AND (%s OR id=%s) ORDER BY id DESC LIMIT 50',(code,x['tipo']=='Demanda',int(key.split('-')[1]) if x['tipo']=='Execução' else 0)).fetchall()
        if events:
            last=events[-1];t=last['content'];more['pedido']=[('Problema',t['problema']),('Objetivo',t['objetivo']),('Quem usa',t['perfis']),('Passo a passo',t['fluxo']),('Referências',t['referencias']),('Depende de',', '.join(t['dependencias']))]
            more['criterios']=[t['regras'] or 'Regra ausente: sem regra, a demanda não anda.',*[f"{a} pede: {proof}." for (src,a),(_,_,proof) in MATRIX.items() if src==last['state'] and a in (*STEP,'Aprovar','Congelar','Validar')]]
            if len(events)>1:
                b=events[-2];more['anterior']=dict(versao=b['version'],situacao=b['state'],quem=n(b['actor']),quando=b['utc'],mudou=[dict(campo=k,antes=b['content'][k],depois=t[k]) for k in filas.FIELDS if b['content'].get(k)!=t.get(k)])
        if x['tipo']=='Demanda':
            line+=[dict(quando=e['utc'],quem=n(e['actor']),texto=f"{e['action']}: {e['state']}",detalhe=e['reason'],versao=e['version'],vencida=sorted(e.get('invalidated') or {})) for e in events]
            done+=[f'Aprovação de {k} na versão {v}, por {n(events[v-1]["actor"])}.' for k,v in last['decisions'].items()]+[f"O agente de {j['specialty']} já entregou o resultado da versão {j['version']}." for j in runs if j['state']=='concluído']
            if last['state']=='Devolvida' or last['action']=='Bloquear':more['motivo']=last['reason']
            if last['state']==Z:done.append('A publicação já foi registrada.')
        for j in runs:
            if j['state']=='concluído' and len(more['resultados'])<5:entrega(j)
            if ask(j) and j['version']==(events[-1]['version'] if events else j['version']):more['pergunta']=ask(j)
            if x['tipo']=='Execução':
                for a in j['audit']:
                    if 'agent' in a:line.append(dict(quando=a.get('utc'),quem=a.get('author',''),texto='Agente escolhido',detalhe=f"Cadastro versão {a.get('version',1)}"))
                    elif 'novaVersao' in a:line.append(dict(quando=a.get('utc'),quem=n(a.get('ator','')),texto=f"A demanda passou à versão {a['novaVersao']}",detalhe='Esta execução deixou de valer.'))
                    elif 'ação' in a:line.append(dict(quando=a.get('utc'),quem=n(a.get('ator','')),texto=str(a['ação']).capitalize(),detalhe=a.get('motivo','')))
                    elif 'provedor' in a:line.append(dict(quando=a.get('utc'),quem='Plataforma',texto='Aguardando provedor',detalhe=a.get('motivo','')))
                    elif 'parada' in a:line.append(dict(quando=a.get('utc'),quem='Plataforma',texto='Retida por parada de emergência',detalhe=''))
                    elif a.get('erro'):line.append(dict(quando=a.get('utc'),quem='Plataforma',texto='Tentativa não concluída',detalhe=str(a['erro'])[:300]))
                    elif (a.get('saida') or {}).get('pergunta'):line.append(dict(quando=a.get('utc'),quem='Agente',texto='Fez uma pergunta',detalhe=a['saida']['pergunta']))
                saved=c.execute('SELECT 1 FROM effects WHERE job=%s',(j['id'],)).fetchone() if o.acts else None
                done+=[f"{j['attempts']} tentativa(s) já usada(s)."] if j['attempts'] else []
                if saved and j['state']!='concluído':done.append('O agente já terminou o cálculo e o resultado parcial está guardado. Ele não será entregue se você cancelar.')
                if j['state']=='concluído':done.append('O resultado já foi entregue.')
                if not more['quem']:more['quem']=[dict(nome=x['agente_nome'] or j['specialty'],codigo='',versao=None,papel=j['specialty'],execucao=j['id'])]
    elif x['tipo'] in MOTORES:more.update(MOTORES[x['tipo']].detalhe(o,x));line=more['linha'];done=more['feito']
    elif 'plano' in x:
        p=next(p for p in o.every(lambda:planos(c,o.project)) if p['id']==x['plano']);tasks=[t for t in p['tasks'] if t['id']==x.get('tarefa')] if 'tarefa' in x else p['tasks'];places=o.every(lambda:roster.places(c)) if o.limited else {}
        whole=x['tipo']=='Tarefa de plano' or x['inteiro'] or p['requester']==o.person;seen=[t for t in tasks if whole or o.reaches(places.get(t['agent'] or '',''),t['agent'])]
        full=not o.limited or all(o.reaches(places.get(t['agent'],''),t['agent']) for t in p['tasks'] if t['agent']) or p['requester']==o.person
        more['pedido']=[('Pedido',p['request'] if full else 'O pedido passa por setores fora do seu alcance.'),('Áreas',', '.join(p['areas']) if full else x['setor_nome'])];more['criterios']=[y for t in seen for y in t['criteria']] if 'tarefa' in x else [f"{t['title']}: {t['criteria'][0]}" for t in seen]
        for t in seen:
            if t['output']:more['resultados'].append(dict(titulo=t['title'],conteudo=t['output']))
            more['quem'].append(dict(nome=t['agent_name'],codigo='',versao=None,papel=f"{t['persona_name']} · revisa: {t['reviewer_name']} ({n(t['reviewer_human'])})"))
            if 'tarefa' in x and x['situacao']=='Devolvida':more['motivo']=t['feedback']
            if 'tarefa' in x:line+=[dict(quando=quando(r['at']),quem=t['agent_name'],texto=f"Tentativa {r['attempt']} do ciclo {r['cycle']}: {r['result']}",detalhe=r['output'][:300]) for r in t['runs']]
            if t['status']=='aprovada':done.append(f"{t['title']} já foi feita e aprovada.")
            elif t['output']:done.append(f"{t['title']} já foi produzida.")
        if 'tarefa' not in x and full:
            line+=[dict(quando=quando(e['at']),quem='',texto=nomes(o,e['text']),detalhe='') for e in p.get('events') or []];done+=[f"{n(a['actor'])}: {a['decision']}"+(f" na versão {a['plan_version']}" if a.get('plan_version') else '')+'.' for a in p['approvals']]
            if p['used']['credits']:done.append(f"{p['used']['steps']} passos e {p['used']['credits']} créditos já foram usados.")
        if p['plan_version']>1:more['anterior']=dict(versao=p['plan_version']-1,situacao='Devolvido',quem='',quando=None,mudou=[])
        more['motivo']=next((a.get('reason','') for a in reversed(p['approvals']) if a['decision']=='devolvido'),'') if x['etapa']=='Devolvido' else ''
        if x['etapa']=='Devolvido':more['texto']=p['request']
    elif 'arquivo' in x:
        r=c.execute('SELECT r.*,f.nome,f.versao,f.tipo formato FROM file_requests r JOIN files f ON f.org=r.org AND f.id=r.arquivo WHERE r.id=%s',(x['arquivo'],)).fetchone();more['pedido']=[('Arquivo',f"{r['nome']} · versão {r['versao']}"),('Pedido',r['texto']),('Onde',r['ponto']),('Demanda',r['demanda'])];more['pergunta']=r['pergunta'] if r['situacao']=='Com dúvida' else ''
        more['criterios']=['A nova versão fica ligada a este pedido e precisa de outra decisão.' if r['tipo']=='Ajuste' else 'A decisão é tomada no arquivo e vale só para aquela versão.'];more['quem']=[dict(nome=x['agente_nome'] or x['responsavel_nome'],codigo='',versao=None,papel=x['tipo'])]
        for e in c.execute("SELECT pessoa,ato,versao,info,criado FROM file_events WHERE info->>'pedido'=%s ORDER BY id",(x['arquivo'],)):line.append(dict(quando=e['criado'].isoformat(),quem=n(e['pessoa']) or x['agente_nome'],texto=e['ato'],detalhe=e['info'].get('texto',''),versao=e['versao']))
        if r['entrega']:line.append(dict(quando=r['mudou'].isoformat(),quem=x['agente_nome'] or x['responsavel_nome'],texto='Entregou a nova versão',detalhe=''));done.append('A nova versão já foi entregue.')
    else:
        r=next(r for r in o.every(lambda:delegacoes(c)) if r['id']==x['delegacao']);more['pedido']=[('Demanda',r['code']),('Competência',r['function']),('Limites',f"{r['steps']} de 8 passos, {r['credits']} créditos usados")];more['criterios']=['A entrega traz evidência e respeita a política escolhida.'];more['quem']=[dict(nome=x['agente_nome'] or 'Ainda sem agente',codigo='',versao=None,papel=r['function'])]
        line+=[dict(quando=quando(m['utc']),quem=n(m.get('by','')),texto=m['summary'],detalhe=m.get('answer','')) for m in r['messages']];more['pergunta']=r['messages'][-1]['summary'] if x['situacao']=='Com dúvida' else ''
        if r['steps']:done.append(f"{r['steps']} passo(s) e {r['credits']} crédito(s) já foram usados.")
        if r.get('evidence'):done.append('A entrega já foi registrada.')
    if x['tipo'] in ('Demanda','Execução') and code:
        import arquivos
        more['arquivos']=arquivos.da_demanda(o,code,int(key.split('-')[1]) if x['tipo']=='Execução' else None);more['guarda']=[j['id'] for j in runs if j['state']=='concluído' and j['id'] not in {f['execucao'] for f in more['arquivos']}][:5] if {'Editar','Executar'}&o.acts else []
    # A decisão já aparece pela origem. Aqui entra só o que a origem não conta: prazo, ou decisão no lugar de outra pessoa.
    when=lambda v:datetime.fromisoformat(str(v)).timestamp() if v else 0
    known=[(l['quem'],when(l['quando'])) for l in line]
    for t in trilha(o,x):
        if not t.get('lugar') and any(q==n(t['quem']) and abs(w-when(t['quando']))<3 for q,w in known):continue
        line.append(dict(quando=t['quando'],quem=n(t['quem']),texto='Por esta tela: '+DECISOES.get(t['decisao'],t['decisao'])+(f" no lugar de {n(t['lugar'])}" if t.get('lugar') else ''),detalhe=t.get('texto','')))
    line.sort(key=lambda e:str(e['quando'] or ''),reverse=True)
    more['decisoes']=[dict(id=k,nome=nome(k,m,x),**explica(o,x,k,m)) for k,m in pode(o,x,view).items()]
    more['falta']=falta(o,x) if not more['decisoes'] and x['situacao'] not in FIM else ''
    more['pode_prazo']=x['tipo']=='Demanda' and x['situacao'] not in FIM and o.role in ('Produto','Autoria') and 'Editar' in o.acts
    return dict(out,**more)


def nomes(o,text):
    """O texto de origem guarda a chave da pessoa; a tela mostra o nome."""
    for k,r in o.rows.items():
        if k in text and k!=r['name']:text=text.replace(k,r['name'])
    return text
def nome(k,m,x):
    if k=='avancar':return m['op']
    if x['tipo']=='Demanda' and m['op'] in ('Congelar','Validar'):return m['op']
    return 'Reprocessar' if m['op'] in ('reprocessar','reprocess') else 'Aprovar entrega final' if m['op']=='final' else DECISOES[k]


def explica(o,x,k,m):
    """O efeito de cada decisão, dito antes de confirmar."""
    t=x['tipo'];d=m.get('destino');author=o.name(x['autores'][0]) if x['autores'] and x['autores'][0] else '';back='As aprovações desta versão deixam de valer e continuam no histórico.'
    ask=dict(texto='obrigatorio',rotulo='Motivo',ajuda='');need=lambda label,help='':dict(texto='obrigatorio',rotulo=label,ajuda=help);free=dict(texto='opcional',rotulo='Comentário',ajuda='Fica no histórico.')
    if t in MOTORES:return MOTORES[t].explica(x,k)
    if t=='Demanda':
        if k in ('aprovar','avancar'):return dict(need('O que você conferiu' if k=='aprovar' else m['prova'],'Fica como evidência. Esperado: '+m['prova'].lower()+'.'),efeito=f"{x['codigo']} passa de {x['etapa']} para {d}."+(' Registra a publicação na janela semanal, sem implantação real.' if d==Z else ''))
        return {'reprovar':dict(ask,perigo=True,efeito='Encerra a demanda. '+back),'devolver':dict(need('O que corrigir'),efeito=f'Volta para {author or "quem escreveu"} corrigir. '+back),'pausar':dict(ask,efeito='Para a demanda e interrompe as execuções desta versão. Ao retomar, ela volta para a análise. '+back),
            'retomar':dict(need('O que foi resolvido'),efeito='Volta para a análise, com nova versão.'),'cancelar':dict(ask,perigo=True,efeito='Encerra a demanda e interrompe as execuções. Nada mais é entregue por ela e não dá para reabrir. '+back),
            'responder':dict(need('Sua resposta','Entra nas regras da demanda, onde o agente lê.'),efeito='Cria uma nova versão da demanda, que volta para a análise, e pede de novo o trabalho ao agente. '+back)}[k]
    if t=='Execução':return {'responder':dict(need('Sua resposta','Entra nas regras da demanda, onde o agente lê.'),efeito='Cria uma nova versão da demanda, que volta para a análise, e pede de novo o trabalho ao agente. '+back),'pausar':dict(free,rotulo='Motivo',efeito='O agente para com segurança. O que ele estiver fazendo agora não é entregue.'),
        'retomar':dict(free,rotulo='Motivo',efeito='Volta para a fila'+(' com três novas tentativas.' if m['op']=='reprocessar' else ' e continua de onde é seguro.')),'cancelar':dict(ask,perigo=True,efeito='O agente para e nada mais é entregue por esta execução. Não dá para reabrir.')}[k]
    if t=='Plano':return {'aprovar':dict(free,efeito='Libera a execução das tarefas deste plano.' if m['op']=='approve_plan' else 'Encerra o plano como entregue. Uso externo continua proibido sem outra decisão.'),'reprovar':dict(ask,perigo=True,efeito='Encerra o plano. Nenhuma tarefa começa.'),'devolver':dict(need('O que corrigir'),efeito=f'Volta para {author} corrigir. Nada executa até uma nova aprovação.'),
        'reenviar':dict(need('Pedido corrigido'),longo=True,efeito='Cria outra versão do plano, que espera nova aprovação da Engenharia.'),'pausar':dict(free,rotulo='Motivo',efeito='Nenhuma tarefa nova começa até alguém retomar.'),'retomar':dict(free,rotulo='Motivo',efeito='As tarefas que faltam voltam a andar.'),
        'cancelar':dict(ask,perigo=True,efeito='As tarefas que faltam são canceladas e nada é entregue. As aprovações anteriores continuam no histórico.')}[k]
    if t=='Tarefa de plano':return {'aprovar':dict(free,efeito='Aceita esta entrega. As tarefas que dependem dela podem começar.'),'devolver':dict(need('O que corrigir'),efeito=f"Volta para {x['agente_nome']} refazer, em um novo ciclo."),'retomar':dict(free,rotulo='Motivo',efeito='Volta para a fila com três novas tentativas.')}[k]
    if t in ARQUIVO:return {'responder':dict(need('Sua resposta','Substitui o texto do pedido que o agente lê.'),efeito='O agente recebe a resposta e tenta de novo.'),'cancelar':dict(ask,texto='opcional',perigo=True,efeito='O pedido termina e o arquivo volta a esperar uma decisão.')}[k]
    return {'responder':dict(need('Sua resposta'),efeito='O agente recebe a resposta e continua.'),'pausar':dict(free,rotulo='Motivo',efeito='O agente para até alguém retomar.'),'retomar':dict(free,rotulo='Motivo',efeito='O agente continua do ponto em que parou.'),'cancelar':dict(ask,perigo=True,efeito='Encerra a delegação. O agente não entrega mais nada por ela.')}[k]


def falta(o,x):
    """Por que não há botão, e quem decide."""
    if x['tipo']=='Demanda':
        who=[w for (src,a),(w,_,_) in MATRIX.items() if src==x['etapa'] and a in (*STEP,'Aprovar','Congelar','Validar','Retomar')]
        if who and who[0]==o.role and o.person in x['autores']:return f'Você escreveu esta demanda. Outra pessoa com a função {who[0]} precisa decidir.'
        if who:return f'Quem decide esta etapa tem a função {who[0]}.'
    if x['tipo']=='Execução' and not x['atual']:return 'Esta execução é de uma versão anterior da demanda.'
    if x['tipo']=='Plano':
        if not x['inteiro']:return 'Este plano passa por setores fora do seu alcance. Quem responde pela fábrica inteira decide.'
        return {'Aguardando aprovação':'Quem decide é a Engenharia, e não quem pediu.','Aguardando aprovação final':'Quem decide é Operações, e não quem pediu.','Devolvido':f"Quem corrige é {o.name(x['autores'][0])}."}.get(x['etapa'],'Quem opera o plano é Operações.')
    if x['tipo'] in ARQUIVO:return 'Abra o arquivo para '+('decidir.' if x['tipo']=='Revisão de arquivo' else 'enviar a nova versão.') if x['destino'] in o.me else f"Quem faz é {x['agente_nome'] or x['responsavel_nome']}."
    if x['tipo'] in MOTORES:return MOTORES[x['tipo']].falta(o,x)
    if x['tipo']=='Tarefa de plano' and x['etapa']=='revisão':return f"Quem revisa é {o.name(x['revisor'])}."
    return f"Quem decide é {x['responsavel_nome'] or 'a pessoa responsável pelo agente'}." if x['tipo']=='Delegação' else 'Quem decide tem a função Operações ou Autoria.'


# ---------- Decidir ----------
def aconteceu(o,x):
    """Quem chegou antes e o que fez, para a segunda pessoa entender a recusa."""
    said=lambda who,what,at:f"{o.name(who)} {what} em {local(at)}. Agora está em “{x['situacao']}”. O que você escreveu não foi gravado."
    t=trilha(o,x)
    if x['tipo']=='Demanda':
        e=o.c.execute('SELECT event FROM demand_events WHERE code=%s ORDER BY version DESC LIMIT 1',(x['codigo'],)).fetchone()['event'];return said(e['actor'],f"registrou “{e['action']}”",e['utc'])
    if t:return said(t[0]['quem'],FEZ.get(t[0]['decisao'],'decidiu'),t[0]['quando'])
    return f"Esta atividade mudou em {local(x['movimento'])} e agora está em “{x['situacao']}”. O que você escreveu não foi gravado."
def local(at):
    d=at if isinstance(at,datetime) else datetime.fromisoformat(str(at));return d.astimezone(people.ZoneInfo(_zona.get())).strftime('%d/%m às %H:%M')


def modulo(o,area,op,**args):
    """Passa pela mesma porta do módulo de origem, com parada de emergência e dependências conferidas lá."""
    import admin
    return admin.run(o.c,o.project,o.person,admin.Operation(area=area,op=op,args=args,expected=access.version(o.c)))


def aplica(o,x,k,m,text,key):
    """Uma decisão na origem. Quem recusa é a origem; aqui só se traduz o pedido."""
    c=o.c;op=m['op'];reason=text or DECISOES[k]
    def demand(action,event,content=None):
        cmd=backlog.Command(action=action,code=event['code'],expected=event['version'],key=key,reason=reason[:TEXTO],evidence=reason[:500],content=content)
        return backlog.execute(c,o.project,o.person,cmd)
    if k=='responder' and x['tipo'] in ('Demanda','Execução'):
        code=x['demanda'];e=c.execute('SELECT event FROM demand_events WHERE code=%s ORDER BY version DESC LIMIT 1',(code,)).fetchone()['event'];old=e['content']['regras'];rules=(old+('' if not old or old[-1] in '.!?' else '.')+' '+text).strip()
        if len(rules)>TEXTO:listas.wrong(texto=f'As regras da demanda aceitam {TEXTO} caracteres e restam {max(0,TEXTO-len(old)-2)}. Encurte a resposta ou edite as regras na demanda')
        kind=c.execute("SELECT specialty FROM jobs WHERE code=%s AND version=%s AND state='aguardando' AND (%s=0 OR id=%s) ORDER BY id LIMIT 1",(code,e['version'],int(x['id'].split('-')[1]) if x['tipo']=='Execução' else 0,int(x['id'].split('-')[1]) if x['tipo']=='Execução' else 0)).fetchone()
        new=demand('Editar',e,backlog.Ticket(**{**e['content'],'regras':rules}))
        if kind and kind['specialty'] in jobs.allowed(new) and 'Executar' in o.acts:
            try:
                with c.connection.transaction():jobs.manage(c,o.project,o.person,jobs.Order(action='solicitar',code=code,version=new['version'],specialty=kind['specialty']))
                return f"Resposta gravada na versão {new['version']}. O agente recebeu o trabalho de novo."
            except HTTPException as err:return f"Resposta gravada na versão {new['version']}. O trabalho do agente precisa ser pedido na demanda: {err.detail}"
        return f"Resposta gravada na versão {new['version']}. A demanda voltou para a análise; peça o trabalho do agente quando ela chegar à etapa dele."
    if x['tipo']=='Demanda':
        e=c.execute('SELECT event FROM demand_events WHERE code=%s ORDER BY version DESC LIMIT 1',(x['codigo'],)).fetchone()['event'];new=demand(op,e);return f"{x['codigo']} agora está em {new['state']}."
    if x['tipo']=='Execução':
        ident=int(x['id'].split('-')[1]);j=c.execute('SELECT version,specialty FROM jobs WHERE id=%s',(ident,)).fetchone();jobs.manage(c,o.project,o.person,jobs.Order(action=op,code=x['demanda'],version=j['version'],specialty=j['specialty'],id=ident,reason=text))
        return {'pausar':'A execução parou.','retomar':'A execução voltou para a fila.','reprocessar':'A execução voltou para a fila.','cancelar':'A execução foi cancelada. Nada mais será entregue por ela.'}[op]
    if x['tipo'] in MOTORES:return o.every(lambda:MOTORES[x['tipo']].responde(c,o.org,o.project,o.person,x.get('partida') or x['corrida'],x.get('nome_tarefa') or x['no'],int(x['versao']),k,text))
    # Planos e delegações ficam no diário da fábrica inteira. O alcance desta pessoa já foi conferido ao achar a atividade.
    if x['tipo'] in ('Plano','Tarefa de plano'):
        args=dict(plan=x['plano'],reason=text)
        if op=='review':
            t=next(t for p in o.every(lambda:planos(c,o.project)) if p['id']==x['plano'] for t in p['tasks'] if t['id']==x['tarefa']);args.update(task=x['tarefa'],reviewer=t['reviewer'],decision='aprovar' if k=='aprovar' else 'devolver')
        elif 'tarefa' in x:args['task']=x['tarefa']
        elif op=='revise':args['request']=text
        o.every(lambda:modulo(o,orch58.AREA,op,**args));return {'aprovar':'Aprovado.','reprovar':'Reprovado. Nenhuma tarefa vai começar.','devolver':'Devolvido para correção.','reenviar':'Reenviado. A Engenharia precisa aprovar esta versão.','pausar':'O plano parou.','retomar':'Voltou para a fila.','cancelar':'O plano foi cancelado. Nada mais será entregue por ele.'}[k]
    if x['tipo'] in ARQUIVO:
        import arquivos
        return getattr(arquivos,op)(o,dict(pedido=x['arquivo'],texto=text))['frase']
    r=o.every(lambda:modulo(o,delegation.AREA,op,id=x['delegacao'],reason=text,**(dict(answer=text) if k=='responder' else {})))
    require(r['status']!='Limite atingido' or k=='cancelar',409,'O prazo ou o limite de passos desta delegação acabou. Cancele e crie outra');return {'responder':'Resposta enviada. O agente continua.','pausar':'A delegação parou.','retomar':'O agente continua.','cancelar':'A delegação foi cancelada.'}[k]


def decidir(o,args,lote=False):
    """Uma decisão, na versão que a pessoa viu, uma vez só."""
    _zona.set(people.factory(o.project).zone);require(set(args)<={'id','decisao','versao','texto','chave'} and all(isinstance(v,str) for v in args.values()),422,'Verifique os campos')
    key,k,seen,text,ident=args.get('id',''),args.get('decisao',''),args.get('versao',''),args.get('texto','').strip(),args.get('chave','').strip()
    require(k in DECISOES,422,'Decisão inexistente');require(8<=len(ident)<=80,422,'Falta a chave de envio');top=60000 if key.startswith('equipe-') and k=='reenviar' else 2000 if k=='reenviar' or key.startswith(('equipe-','fluxo-','setor-')) else TEXTO;require(len(text)<=top,422,f'Use até {top} caracteres')
    old=o.c.execute("SELECT info FROM admin_log WHERE area=%s AND actor=%s AND info->'values'->>'chave'=%s ORDER BY seq LIMIT 1",(AREA,o.person,ident)).fetchone()
    if old:
        i=old['info'];require((i['atividade'],i['decisao'],i['texto'])==(key,k,text),409,'Esta chave de envio já foi usada em outra decisão');return dict(i['result'],repetida=True)
    x=acha(o,key);view=filas.chosen(o.c);require(x['versao']==seen,409,aconteceu(o,x));can=pode(o,x,view)
    require(k in can,403,falta(o,x) if x['situacao'] not in FIM else f"Esta atividade já terminou: {x['situacao'].lower()}.");m=can[k];rule=explica(o,x,k,m)
    if rule['texto']=='obrigatorio' and len(text)<(1 if rule.get('opcoes') else 3):listas.wrong(texto='Preencha: '+rule['rotulo'].lower())
    if lote:require(k in LOTE and x['risco']=='Baixo',409,'Esta atividade não é de baixo risco. Decida nela mesma')
    phrase=aplica(o,x,k,m,text,ident)
    owner=x.get('revisor') or (x['responsavel'] if x['tipo']=='Delegação' else x['autores'][0] if k in ('responder','reenviar') or x['tipo']=='Demanda' and k=='retomar' else '')
    now=next((y for y in projeta(o,so=x.get('demanda') if x['tipo'] in ('Demanda','Execução') else None) if y['id']==key),None);result=dict(id=key,situacao=now['situacao'] if now else x['situacao'],versao=now['versao'] if now else '',frase=phrase)
    import admin
    admin.log(o.c,o.org,o.person,AREA,'decisao',dict(id=ident,atividade=key,tipo=x['tipo'],decisao=k,origem=m['op'],texto=text,antes=x['situacao'],depois=result['situacao'],versao=seen,lote=lote,lugar=owner if owner in o.replaces else None,values=dict(chave=ident),result=result))
    # A pendência desta pessoa acabou: o aviso dela sai da conta.
    o.c.execute('UPDATE activity_notices SET seen=now() WHERE person=%s AND ref=%s AND seen IS NULL',(o.person,key));return result


def em_lote(o,args):
    """Mesmo tipo, mesma decisão e baixo risco. Cada item é conferido e gravado à parte; a recusa de um não desfaz os outros."""
    items=args.get('itens');require(set(args)=={'itens','decisao','texto','chave'} and isinstance(items,list) and 1<=len(items)<=MAX_LOTE,422,f'Escolha de 1 a {MAX_LOTE} atividades')
    require(all(isinstance(i,dict) and set(i)=={'id','versao'} and all(isinstance(v,str) for v in i.values()) for i in items) and len({i['id'] for i in items})==len(items),422,'Verifique as atividades escolhidas')
    require(args['decisao'] in LOTE,422,'Em lote só dá para aprovar, pausar ou retomar');require(len({i['id'].split('-')[0] for i in items})==1,422,'Escolha atividades do mesmo tipo');out=[]
    for n,i in enumerate(items):
        try:
            with o.c.connection.transaction():out.append(dict(decidir(o,dict(i,decisao=args['decisao'],texto=args['texto'],chave=f"{args['chave']}:{i['id'][-30:]}"[:80]),True),ok=True))
        except HTTPException as e:out.append(dict(id=i['id'],ok=False,frase=e.detail if isinstance(e.detail,str) else ' '.join(e.detail.get('campos',{}).values()) or 'Recusada'))
    return dict(itens=out,feitas=sum(i['ok'] for i in out))


def prazo(o,args):
    """Prazo combinado da demanda. As execuções dela seguem o mesmo dia."""
    require(set(args)=={'id','versao','prazo'} and all(isinstance(v,str) for v in args.values()),422,'Verifique os campos');x=acha(o,args['id']);require(x['tipo']=='Demanda' and x['situacao'] not in FIM,409,'Só demanda aberta tem prazo combinado aqui');require(o.role in ('Produto','Autoria') and 'Editar' in o.acts,403,'Quem combina o prazo tem a função Produto ou Autoria')
    require(args['versao']==x['versao'],409,'A demanda mudou. Confira antes de combinar o prazo');d=args['prazo']
    if d:
        try:day=date.fromisoformat(d)
        except ValueError:listas.wrong(prazo='Use uma data válida')
        if day<ausencias.today(o.project):listas.wrong(prazo='Escolha hoje ou uma data depois')
    if d!=(x['prazo'] or ''):
        import admin
        admin.log(o.c,o.org,o.person,AREA,'prazo',dict(id=x['id'],atividade=x['id'],code=x['codigo'],prazo=d,decisao='prazo',texto=f"Prazo: {day.strftime('%d/%m/%Y')}" if d else 'Prazo retirado',antes=x['situacao']))
        o.every(lambda:o.c.execute("UPDATE jobs SET prazo=%s::date+1 WHERE project=%s AND code=%s AND tarefa='' AND state NOT IN ('concluído','respondido','cancelado')",(d or None,o.project,x['codigo'])))
    return dict(id=x['id'],prazo=d)


# ---------- Avisos ----------
def o_de(c,person):
    from types import SimpleNamespace
    return SimpleNamespace(c=c,person=person)
def avisos(o,args):
    """Só os da própria pessoa. Marcar como lido não apaga."""
    require(set(args)<={'ler'},422,'Verifique os campos');ids=args.get('ler')
    if ids is not None:
        require(isinstance(ids,list) and len(ids)<=200 and all(isinstance(i,str) for i in ids),422,'Verifique os avisos');o.c.execute('UPDATE activity_notices SET seen=now() WHERE person=%s AND id=ANY(%s) AND seen IS NULL',(o.person,ids));return dict(lidos=o.c.rowcount)
    rows=o.c.execute('SELECT id,kind tipo,ref atividade,note texto,created quando FROM activity_notices WHERE person=%s AND seen IS NULL ORDER BY created DESC,id LIMIT 50',(o.person,)).fetchall()
    return dict(itens=rows,total=o.c.execute('SELECT count(*) n FROM activity_notices WHERE person=%s AND seen IS NULL',(o.person,)).fetchone()['n'])


def avisa(c,project,now=None,solta=False):
    """Compara o que espera decisão com o que já foi avisado. Repetir não avisa de novo. O texto traz o código, nunca o conteúdo.
    Com `solta`, grava a cada décimo de segundo e devolve a trava da organização: quem está gravando não espera o passe inteiro."""
    now=now or datetime.now(timezone.utc);_zona.set(people.factory(project).zone);n=0;view=None;rows=None;desde=monotonic()
    recente=lambda x:x['movimento'] and now-datetime.fromisoformat(x['movimento'])<timedelta(days=1)
    vence=lambda x:x['prazo'] and x['situacao'] not in FIM and timedelta(days=-1)<=fim_do_prazo(x['prazo'])-now<=timedelta(days=1)
    vivo=lambda x:recente(x) or vence(x)
    for person in list(people.jobs(project)):
        if solta and monotonic()-desde>.1:c.connection.commit();desde=monotonic()
        people.enter(c,project,person);r=access.row(c,project,person);profiles=access.held(c,r)
        if 'Ler' not in access.effective(c,r,resource='demandas',profiles=profiles):continue
        access.confine(c,access.reach(c,profiles,'demandas',('Ler',)));o=Olhar(c,project,person);view=view or filas.chosen(c)
        # Quem enxerga a fábrica inteira divide a mesma leitura. Só o que mudou há pouco ou vence agora pode virar aviso novo.
        if o.limited:mine=projeta(o,True);soon=[x for x in mine if vivo(x)]
        else:
            if rows is None:rows=projeta(o,True);near=[x for x in rows if vivo(x)]
            mine,soon=rows,near
        batch=[]
        for x in soon:
            fresh=recente(x);waits=espera(o,x,view)
            if waits and fresh:
                kind='Resposta de agente' if x['situacao']=='Com dúvida' or x['tipo']=='Tarefa de plano' or x['etapa'] in WORK and x['situacao']=='Aguardando aprovação' else 'Decisão'
                batch.append((kind,x['id'],x['versao'],f"{x['codigo']}: "+('o agente respondeu e espera você' if kind!='Decisão' else 'espera uma decisão sua')))
            if vence(x) and (waits or person==x['responsavel']):batch.append(('Prazo',x['id'],x['prazo'],f"{x['codigo']}: o prazo "+('venceu' if fim_do_prazo(x['prazo'])<now else 'termina em até um dia')))
        for kind,ref,mark,note in batch:
            c.execute('INSERT INTO activity_notices(org,id,person,kind,ref,note) VALUES(%s,%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING',(o.org,digest([person,kind,ref,mark]),person,kind,ref,note[:200]));n+=c.rowcount
        # O que já foi decidido, por esta pessoa ou por outra, deixa de contar.
        # Confere só o que ainda está por ler, em vez de testar a fábrica toda por pessoa.
        left={r['ref'] for r in c.execute("SELECT DISTINCT ref FROM activity_notices WHERE person=%s AND seen IS NULL AND kind NOT IN ('Prazo','Alerta de agente')",(person,))}
        gone=left-{x['id'] for x in mine if x['id'] in left and espera(o,x,view)} if left else set()
        if gone:c.execute("UPDATE activity_notices SET seen=now() WHERE person=%s AND seen IS NULL AND kind NOT IN ('Prazo','Alerta de agente') AND ref=ANY(%s)",(person,list(gone)))
        access.confine(c,None)
    return n


def tick(connect,now=None):
    """Relógio do executor: uma fábrica por transação, e a falha em uma não impede as outras."""
    with connect() as db:found=people.system(db.cursor(row_factory=dict_row))
    for project,f in found.items():
        if not f.jobs or not f.active or not access.extras(project):continue
        mark=access._reads.set(True)
        try:
            with connect() as db:
                c=db.cursor(row_factory=dict_row);people.enter(c,project,next(iter(f.jobs)));avisa(c,project,now,True)
        except Exception as error:print('Avisos de atividade:',type(error).__name__,flush=True)
        finally:access._reads.reset(mark)


@router.post('/atividades/{project}')
def atividades(project:str,request:Request,body:dict|None=None):
    person=identity(request,project);body=dict(body or {});op=body.pop('op','lista');writes=op in ('decidir','lote','prazo');require(op in ('lista','ver','contagem','avisos','decidir','lote','prazo'),404,'Consulta inexistente')
    with access.vez(not writes),connect() as db:
        c=db.cursor(row_factory=dict_row);access.reading(not writes);authorize(c,request,project,person,'Ler','demandas')
        o=Olhar(c,project,person)
        if writes:
            require({'Editar','Executar'}&o.acts,403,'Seu perfil só consulta as atividades')
            # Para gravar, vale o alcance dos perfis que gravam, que pode ser menor que o de leitura.
            if access.ACTIVE:access.gate(c,project,person,'demandas',True,False,request.state.generation);o=Olhar(c,project,person)
        if op=='lista':return lista(o,body)
        if op=='ver':require(set(body)=={'id'},422,'Escolha uma atividade');return ver(o,body['id'])
        if op=='contagem':require(not body,422,'Verifique os campos');return contagem(o)
        if op=='avisos' and 'ler' not in body:return avisos(o,body)
        if op=='avisos':pass
        else:return decidir(o,body) if op=='decidir' else em_lote(o,body) if op=='lote' else prazo(o,body)
    # Marcar o próprio aviso não grava nada na fábrica: vale também para quem só consulta, já conferido acima.
    with connect() as db:
        c=db.cursor(row_factory=dict_row);people.enter(c,project,person);return avisos(o_de(c,person),body)
