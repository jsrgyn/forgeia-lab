"""Fatos dos agentes: a porta única para dizer o que um agente fez. Sem conteúdo do trabalho e sem raciocínio do modelo.
O que muda na fila de demandas é captado pelo banco; aqui entram as fases de dentro da execução, os planos, as delegações, os ajustes de arquivo e as conversas."""
from psycopg import Error
from psycopg.types.json import Jsonb
from catalog import connect,dict_row,digest

# Fase que encerra a passagem do trabalho por este agente. O resto deixa o trabalho aberto com ele.
PASSAGEIRA=('Passando','Concluindo','Conversando','Ocioso')
FASES=('Recebendo','Lendo','Pesquisando','Pensando','Trabalhando','Conversando','Passando','Com dúvida','Aguardando aprovação','Revisando','Pausado','Bloqueado','Falha','Concluindo','Ocioso')
TIPOS=('Execução','Tarefa de plano','Delegação','Ajuste de arquivo','Conversa')


def registra(c,org,agente,tipo,atividade,fato,fase=None,marca='fato',nivel='Informação',de=None,para=None,texto='',demanda=None,execucao=None,tentativa=None,versao=None,info=None):
    """Na mesma transação de quem chama. Segredo aparente é retirado no banco, antes de gravar."""
    if not agente:return None
    return c.execute('SELECT agent_fact(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s::bigint,%s::int,%s::int,%s) n',(org,str(agente),tipo,atividade,fato,fase,marca,nivel,de,para,texto,demanda,execucao,tentativa,versao,Jsonb(info or {}))).fetchone()['n']


def fase(job,fato,nome,marca,texto='',**info):
    """Fase de dentro da execução, em transação própria: aparece na hora. Só vale enquanto o executor tem a posse; perder um aviso não derruba o trabalho."""
    import scheduler
    quem=next((a for a in reversed(job['audit']) if isinstance(a,dict) and 'agent' in a),None)
    if not quem:return
    try:
        with connect() as db:
            c=db.cursor(row_factory=dict_row);scheduler.scheduler(c)
            if not c.execute('SELECT 1 FROM jobs WHERE id=%s AND token=%s AND lease>clock_timestamp()',(job['id'],job['token'])).fetchone():return
            org=c.execute('SELECT org_id FROM lab_orgs WHERE project=%s',(job['project'],)).fetchone()['org_id']
            registra(c,org,quem['agent'],'Execução',f"execucao-{job['id']}",fato,nome,marca,texto=texto,demanda=job['code'],execucao=job['id'],tentativa=job['attempts'],versao=quem.get('version',1),info=info)
    except Error as error:print('Fato do agente:',type(error).__name__,flush=True)


def correcao(job):
    """Esta execução corrige uma entrega devolvida?"""
    import scheduler
    try:
        with connect() as db:
            c=db.cursor(row_factory=dict_row);scheduler.scheduler(c)
            return bool(c.execute("""SELECT 1 FROM agent_facts f JOIN jobs j ON j.id=f.execucao JOIN lab_orgs o ON o.org_id=f.org AND o.project=%s
                WHERE f.fato='devolvida' AND f.demanda=%s AND j.version<%s AND j.specialty=%s LIMIT 1""",(job['project'],job['code'],job['version'],job['specialty'])).fetchone())
    except Error:return False


# ---------- Tarefas de plano ----------
def de_tarefa(c,org,p,t,fato,fase=None,**k):
    return registra(c,org,t.get('agent'),'Tarefa de plano',f"tarefa-{p['id']}.{t['id']}",fato,fase,tentativa=t['attempts'] or None,**k)
def pediu(p,t):return digest([p['request'],t['feedback']])[:32]


# ---------- Delegações ----------
def de_delegacao(c,org,r,op,antes,actor):
    """`antes`: quem estava com a tarefa. `r` já traz a situação nova."""
    key='delegacao-'+r['id'];a=r['owner'];put=lambda who,fato,fase,**k:registra(c,org,who,'Delegação',key,fato,fase,demanda=r['code'],**k);s=r['status']
    if s in ('Ciclo interrompido','Limite atingido'):
        put(a,'laço' if s=='Ciclo interrompido' else 'bloqueada','Bloqueado',nivel='Erro',texto='Delegação circular ou longa demais: parou antes de repetir' if s=='Ciclo interrompido' else 'Limite de passos, prazo ou uso atingido');return
    if op in ('claim','delegate','transfer'):
        if antes and antes!=a:put(antes,'transferida','Passando',de=antes,para=a,texto=f"Passou {r['code']} para outro agente")
        put(a,'atribuída','Recebendo',de=antes or actor,para=a,texto=f"Recebeu {r['code']} como {r['function']}")
        if s=='Pausada':put(a,'pausada','Pausado',marca='início',nivel='Aviso',de=actor,texto='Espera uma pessoa retomar')
        else:put(a,'iniciada','Trabalhando',marca='início',texto='Começou a tarefa')
    elif op=='resume':put(a,'retomada','Trabalhando',marca='início',de=actor,para=a,texto='Voltou ao trabalho')
    elif op=='pause':put(a,'pausada','Pausado',marca='início',nivel='Aviso',de=actor,texto='Pausada por uma pessoa')
    elif op=='doubt':put(a,'pergunta','Com dúvida',marca='início',nivel='Aviso',de=a,para=actor,texto='Fez uma pergunta')
    elif op=='fail':put(a,'esgotada','Falha',nivel='Erro',texto='Não conseguiu concluir')
    elif op=='escalate':put(a,'bloqueada','Bloqueado',marca='início',nivel='Aviso',de=a,para=actor,texto='Encaminhada ao responsável humano')
    elif op=='deliver':put(a,'entregue','Passando',de=a,para=actor,texto='Entregou o resultado');put(a,'encerrada','Ocioso',texto='Entrega registrada, sem aprovação')
    elif op=='cancel':put(a,'cancelada','Ocioso',nivel='Aviso',de=actor,texto='Cancelada por uma pessoa')


# ---------- Situação de agora ----------
ATIVAS=('Lendo','Pesquisando','Pensando','Trabalhando','Revisando')
ORDEM=(*ATIVAS,'Com dúvida','Falha','Bloqueado','Recebendo','Aguardando aprovação','Pausado')
# Sinais breves: por quantos segundos ainda contam como a situação do agente.
BREVES={'Passando':10,'Concluindo':10,'Conversando':120}
RETENCAO=90
# Só o número do último fato de cada atividade é calculado na história toda (o dobro dele, mais um quando a fase é passageira). O texto vem depois, apenas dos que ficam.
ESTADO=f"""SELECT f.n,f.utc,f.agente,f.atividade,f.tipo,f.demanda,f.execucao,f.tentativa,f.fato,f.fase,f.marca,f.nivel,f.de,f.para,f.texto FROM (SELECT org,max(n*2+(fase=ANY(%s))::int) k FROM agent_facts
    WHERE fase IS NOT NULL AND marca<>'fim' AND utc>now()-interval '{RETENCAO} days' AND n<=coalesce(%s::bigint,n) GROUP BY org,atividade) u JOIN agent_facts f ON f.org=u.org AND f.n=u.k/2 WHERE u.k%%2=0 ORDER BY f.n"""
def abertas(c,ate=None):
    """O trabalho que está com cada agente: o último fato de cada atividade que ainda não terminou para ele. `ate`: como era naquele fato."""
    out={}
    for r in c.execute(ESTADO,(list(PASSAGEIRA),ate)):out.setdefault(r['agente'],[]).append(r)
    return out
def breves(c,ate=None,antigo=False):
    """O último sinal breve de cada agente. `antigo`: o tempo é contado a partir do fato `ate`, e não de agora."""
    agora=c.execute('SELECT utc t FROM agent_facts WHERE n<=%s ORDER BY n DESC LIMIT 1',(ate,)).fetchone() if antigo else c.execute('SELECT clock_timestamp() t').fetchone()
    if not agora:return {}
    return {r['agente']:r for r in c.execute("SELECT DISTINCT ON (agente) n,utc,agente,atividade,tipo,demanda,execucao,tentativa,fato,fase,marca,nivel,de,para,texto,extract(epoch FROM %s-utc)::float8 ha FROM agent_facts WHERE utc>%s-interval '150 seconds' AND n<=coalesce(%s::bigint,n) AND fase=ANY(%s) ORDER BY agente,n DESC",(agora['t'],agora['t'],ate,list(BREVES))) if r['ha']<BREVES[r['fase']]}
def situacao(status,open_,brief=None):
    """Uma situação por agente, sempre com o fato que a originou. O cadastro só responde quando não há trabalho com ele."""
    if open_:
        top=min(open_,key=lambda r:(ORDEM.index(r['fase']),-r['n']))
        if brief and top['fase'] not in ATIVAS and brief['n']>top['n']:return brief['fase'],brief
        return top['fase'],top
    if brief:return brief['fase'],brief
    return ('Ocioso' if status=='Ativo' else status),None
