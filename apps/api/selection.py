"""Opt-in read model. Only the existing Congelar transition selects a version."""
from catalog import digest, require


def batch(c, limit=100):
    if not 1 <= limit <= 1000:
        raise ValueError("Lote inválido")
    c.execute("""INSERT INTO org_events(project,org_id,code,version,event_hash)
        SELECT d.project,o.org_id,d.code,d.version,d.event->>'hash'
        FROM demand_events d JOIN lab_orgs o USING(project)
        LEFT JOIN org_events i USING(project,code,version)
        WHERE i.code IS NULL ORDER BY d.code,d.version LIMIT %s
        ON CONFLICT DO NOTHING""",(limit,))
    return c.rowcount


def valid(events):
    previous=None
    for i,event in enumerate(events,1):
        if (event['version']!=i or event['reviewedVersion']!=i-1 or
                event['reviewedHash']!=previous or
                event['hash']!=digest({k:v for k,v in event.items() if k!='hash'})):
            return False
        previous=event['hash']
    return True


def eligible(events,items):
    last=events[-1]
    if last['state']!='Elegível' or last['action']!='Documentar' or not last['evidence'].strip():
        return False
    people=[last['author']]
    prev=0
    for source,role in [('Especificação em revisão','Produto'),('Plano em revisão','Engenharia'),
                        ('Revisão de código','Engenharia'),('QA','QA')]:
        n=last['decisions'].get(source,0)
        if not prev<n<last['version']:
            return False
        e=events[n-1]
        if (e['source']!=source or e['role']!=role or e['action']!='Aprovar'
                or e['actor']==last['author'] or not e['evidence'].strip()):
            return False
        if role in ('Engenharia','QA') and source!='Plano em revisão':
            people.append(e['actor'])
        prev=n
    return len(set(people))==3 and all(items[d][-1]['state']=='Publicada em laboratório'
                                     for d in last['content']['dependencias'])


def read(c,items):
    if not c.execute("SELECT to_regclass('public.lab_orgs') AS t").fetchone()['t']:
        return None
    org=c.execute("SELECT org_id FROM lab_orgs").fetchone()
    if not org:
        return None
    last=c.execute("""SELECT enabled,revision,actor,created,reason FROM selection_flags
        ORDER BY revision DESC LIMIT 1""").fetchone() or dict(enabled=False,revision=0)
    index=c.execute("SELECT code,version,event_hash FROM org_events").fetchall()
    projected={(r['code'],r['version']):r['event_hash'] for r in index}
    expected={(k,e['version']):e['hash'] for k,events in items.items() for e in events}
    ready=projected==expected and all(valid(events) for events in items.values())
    codes=[k for k,events in items.items() if eligible(events,items)] if ready and last['enabled'] else []
    return dict(**last,org=str(org['org_id']),ready=ready,codes=codes)


def toggle(c,items,project,user,cmd):
    state=read(c,items)
    require(state,409,'Migração indisponível')
    require(cmd.key.strip() and cmd.reason.strip(),422,'Informe chave e motivo')
    enabled=cmd.action=='Ativar seleção'
    prior=c.execute("SELECT * FROM selection_flags WHERE request_id=%s",(cmd.key,)).fetchone()
    if prior:
        require((prior['enabled'],prior['revision'],prior['reason'],prior['actor'])==
                (enabled,cmd.expected+1,cmd.reason,user),409,'Chave divergente')
    else:
        require(state['revision']==cmd.expected and state['enabled']!=enabled,409,'Configuração desatualizada')
        require(not enabled or state['ready'],409,'Preenchimento incompleto ou histórico inválido')
        c.execute("""INSERT INTO selection_flags(project,org_id,revision,enabled,actor,reason,request_id)
            VALUES(%s,%s,%s,%s,%s,%s,%s)""",
            (project,state['org'],cmd.expected+1,enabled,user,cmd.reason,cmd.key))
    return dict(code='',version=cmd.expected+1,state=cmd.action)
