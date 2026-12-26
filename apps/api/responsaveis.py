"""O que está sob a responsabilidade de uma pessoa em uma fábrica, e a passagem para outra.
Cadastro operacional (setor, agente, base, chamado) muda no próprio registro. Onde o registro guarda autoria ou versão conferida
(documento, skill, ferramenta, demanda), ele fica intacto e `stewards` diz quem responde agora."""
from datetime import date
import people
from evo import ENV

CLOSED=('Cancelada','Rejeitada','Publicada em laboratório')
DONE=('Resolvido','Fechado','Encerrado','Cancelado')
KEPT={'Documentos','Skills','Ferramentas','Demandas'}


def _latest(c,org,area,shape,where='',args=()):
    """Última versão de cada item de uma área do diário."""
    return [r['i'] for r in c.execute(f"SELECT DISTINCT ON({shape}->>'id') {shape} i FROM admin_log WHERE org=%s AND area=%s AND {shape} ? 'id' {where} ORDER BY {shape}->>'id',seq DESC",(org,area,*args))]


def _all(c,org,project):
    """(grupo, referência, nome, responsável de origem) de tudo o que está vivo na fábrica."""
    import backlog,roster,rag81
    for r in c.execute('SELECT id,name,kind,owner_name FROM nodes WHERE org=%s AND NOT archived ORDER BY name',(org,)):yield 'Setores',str(r['id']),r['kind']+' · '+r['name'],r['owner_name']
    for r in c.execute('SELECT a.id,a.person,a.duty,n.name FROM affiliations a JOIN nodes n ON n.id=a.node AND n.org=a.org WHERE a.org=%s AND a.person IS NOT NULL AND (a.until_day IS NULL OR a.until_day>=%s)',(org,date.today())):yield 'Equipes',str(r['id']),r['duty']+' · '+r['name'],r['person']
    for r in roster.roster(c,org,project).values():yield 'Agentes',r['id'],r['name'],r['human']
    for r in rag81.states(c,org,project).values():yield 'Bases',r['alias'],r.get('name') or r['alias'],r['owner']
    docs={}
    for r in c.execute("SELECT info->>'slug' slug,info->>'title' title,info->>'owner' who FROM admin_log WHERE org=%s AND area='Biblioteca editorial' AND info ? 'owner' ORDER BY seq",(org,)):docs[r['slug']]=r
    for r in docs.values():yield 'Documentos',r['slug'],r['title'] or r['slug'],r['who']
    for r in _latest(c,org,'Skills',"(info->'item')"):
        if r.get('status')!='Inativa':yield 'Skills',r['id'],r['name'],r.get('author')
    for r in _latest(c,org,'Biblioteca',"(info->'item')"):
        if r.get('status')!='Revogado':yield 'Ferramentas',r['id'],r['name'],r.get('owner')
    for r in c.execute("SELECT DISTINCT ON(code) code,event FROM demand_events WHERE project=%s ORDER BY code,version DESC",(project,)):
        if r['event'].get('state') not in CLOSED:yield 'Demandas',r['code'],r['code']+' · '+str((r['event'].get('content') or {}).get('problema') or '')[:80],(r['event'].get('content') or {}).get('responsavel')
    for r in _latest(c,org,'Central de atendimento','info',"AND info->>'kind'='chamado' AND info->>'project'=%s AND info->>'env'=%s",(project,ENV)):
        if r.get('status') not in DONE:yield 'Chamados',r['id'],r['number']+' · '+r['title'][:80],r['owner']


def of(c,org,project,person):
    """Itens em aberto da pessoa. Vale o responsável atual e, sem ele, o do registro."""
    now={(r['kind'],r['ref']):r['person'] for r in c.execute('SELECT kind,ref,person FROM stewards WHERE org=%s',(org,))}
    mine={person,people.label(project,person)};out=[]
    for kind,ref,name,who in _all(c,org,project):
        if (now.get((kind,ref)) or who) in ({person} if (kind,ref) in now else mine):out.append(dict(grupo=kind,id=ref,nome=name))
    lead=next((r for r in people.factory(project).rows if r['person']==person and r['lead'] and r['responsibility']),None)
    if lead:out.append(dict(grupo='Função no processo',id=lead['responsibility'],nome='Responde por '+lead['responsibility']))
    return out


def hand(c,org,project,actor,person,to,items):
    """Passa os itens. Decisão, autoria e histórico continuam com quem os fez. Devolve o que não pôde passar."""
    import admin,rag81,roster
    left=[]
    for item in items:
        kind,ref=item['grupo'],item['id']
        if kind=='Setores':c.execute('UPDATE nodes SET owner_name=%s WHERE org=%s AND id=%s',(to,org,ref));area,info='Estrutura',dict(id=ref,de=person,para=to)
        elif kind=='Equipes':
            c.execute('UPDATE affiliations SET person=%s WHERE org=%s AND id=%s',(to,org,ref));area,info='Estrutura',dict(id=ref,de=person,para=to)
        elif kind=='Agentes':area,info=roster.AREA,dict(item=dict(roster.roster(c,org,project)[ref],human=to))
        elif kind=='Bases':rag81.store(c,org,project,dict(rag81.states(c,org,project)[ref],owner=to));area,info=rag81.AREA,dict(alias=ref,de=person,para=to)
        elif kind=='Chamados':
            old=next(r for r in _latest(c,org,'Central de atendimento','info',"AND info->>'kind'='chamado' AND info->>'id'=%s",(ref,)));area,info='Central de atendimento',dict(old,owner=to)
        elif kind=='Função no processo':
            if people.job(project,to)!=ref:left.append(item);continue
            c.execute('UPDATE queue_members SET lead=false WHERE project=%s AND responsibility=%s AND lead',(project,ref));c.execute('UPDATE queue_members SET lead=true WHERE project=%s AND person=%s',(project,to));people.refresh(c,project);area,info='Pessoas e acesso',dict(funcao=ref,de=person,para=to)
        else:
            assert kind in KEPT
            c.execute('INSERT INTO stewards(org,kind,ref,person,changed_by) VALUES(%s,%s,%s,%s,%s) ON CONFLICT(org,kind,ref) DO UPDATE SET person=excluded.person,since=now(),changed_by=excluded.changed_by',(org,kind,ref,to,actor));area,info='Pessoas e acesso',dict(grupo=kind,id=ref,de=person,para=to)
        admin.log(c,org,actor,area,'transferir responsável',info)
    return left
