"""Um cadastro de sistemas: o que estava na Central de APIs e na Central de integrações passa a existir em Sistemas externos, desligado.
Nada é apagado: os registros antigos continuam no diário. Credencial não é copiada, porque a antiga era derivada e nunca foi de um sistema real."""
import json,re
from datetime import date,timedelta
from hashlib import sha256
from urllib.parse import urlsplit
import sqlalchemy as sa
from alembic import op
revision='0036'
down_revision='0035'
TOUCHED=('admin_log','lab_orgs','event_outbox','live_clock')
AUTH={'nenhuma':'Nenhuma','chave':'Chave em cabeçalho','bearer':'Bearer','basic':'Usuário e senha','oauth2-cliente':'OAuth de cliente'}
KEYS=('metodo','caminho','params','entrada','graphql','visao','sql','tipos','original')


def operacao(nome,metodo,caminho,params,entrada,le,rotulo,graphql=None):
    o=dict(nome=nome,rotulo=(rotulo or nome)[:120],entrada=entrada,le=le,liberada=False,campos=[],revisar='',metodo=metodo,caminho=caminho,params=params,**({'graphql':graphql} if graphql else {}))
    # Mesma conta de catalog.digest e sistemas.contrato, escrita aqui para a migração não depender do código do dia.
    return dict(o,hash=sha256(json.dumps({k:o.get(k) for k in KEYS},sort_keys=True,separators=(',',':')).encode()).hexdigest()[:12])
def base(ident,nome,project,env,author,tipo,origem,motivo,acesso,ops,exemplo=False):
    now=date.today();at=now.isoformat()+'T00:00:00+0000'
    return dict(id=ident,kind='sistema',evo=1,project=project,env=env,at=at,created=at,author=author,nome=nome[:60],tipo=tipo,sobre='Veio de '+origem,classe='Interna',validade=(now+timedelta(365)).isoformat(),estado='Desligado',motivo=motivo,exemplo=exemplo,ops=ops,tabelas={},mapa=[],acesso=acesso,conferido=None,falha='',versao=1,origem=origem)
def das_apis(c):
    auth=AUTH.get(c.get('auth'));u=urlsplit(c.get('base_url') or '');mock=bool(c.get('mock'));ok=u.scheme=='https' and u.hostname and '.' in u.hostname and auth
    acesso=dict(auth=auth or 'Bearer') if mock else dict(nome=(u.hostname or '').lower(),porta=u.port or 443,base=u.path.rstrip('/'),auth=auth or 'Bearer',**({'cabecalho':'X-API-Key'} if auth=='Chave em cabeçalho' else {}),**({'token':dict(nome=u.hostname.lower(),porta=u.port or 443,caminho=urlsplit(c.get('token_url') or '/token').path or '/token',escopo='')} if ok and auth=='OAuth de cliente' else {}))
    ops={n:operacao(n,o['method'],o['path'],o.get('params') or [],o['input'],bool(o['method']=='GET' or o.get('read')),o.get('summary'),o.get('graphql')) for n,o in (c.get('operations') or {}).items() if not o.get('webhook')}
    motivo='Veio da Central de APIs. Guarde a credencial, confira e ligue.' if mock or ok else 'O endereço antigo não pode ser usado: a saída exige HTTPS e nome público. Cadastre outro sistema.'
    return ('GraphQL' if c.get('type')=='GraphQL' else 'REST'),motivo,acesso,ops,mock
def upgrade():
    db=op.get_bind()
    for t in TOUCHED:op.execute(f'ALTER TABLE {t} NO FORCE ROW LEVEL SECURITY')
    put=lambda org,actor,info:db.execute(sa.text("INSERT INTO admin_log(org,actor,area,action,info) SELECT CAST(:o AS uuid),:a,'Sistemas externos','migrar',CAST(:i AS jsonb) WHERE NOT EXISTS(SELECT 1 FROM admin_log WHERE org=CAST(:o AS uuid) AND area='Sistemas externos' AND registro=:r)"),dict(o=str(org),a=actor,i=json.dumps(info,ensure_ascii=False),r=info['id']))
    rows=db.execute(sa.text("SELECT DISTINCT ON (org,info->>'env',info->>'id') org,actor,info FROM admin_log WHERE area='Central de APIs' AND info->>'kind'='connection' ORDER BY org,info->>'env',info->>'id',seq DESC")).fetchall();done=0
    for org,actor,c in rows:
        if c.get('type')=='Webhook' or c.get('status')=='Revogada':continue
        tipo,motivo,acesso,ops,mock=das_apis(c);put(org,actor,base('api-'+sha256(str(c['id']).encode()).hexdigest()[:12],c['name'],c['project'],c['env'],c.get('author') or actor,tipo,'Central de APIs',motivo,acesso,ops,mock));done+=1
    old=db.execute(sa.text("SELECT DISTINCT ON (a.org,a.info->'entry'->>'alias') a.org,a.actor,a.info->'entry' e,o.project FROM admin_log a JOIN lab_orgs o ON o.org_id=a.org WHERE a.area='Central de integrações' AND a.info ? 'entry' ORDER BY a.org,a.info->'entry'->>'alias',a.seq DESC")).fetchall()
    for org,actor,e,project in old:
        env=(e.get('destination') or '').removeprefix('local:') or 'simulation';d=e['definition'];rest=d['protocol']=='OpenAPI';vazio=dict(type='object',properties={},additionalProperties=False)
        ops={} if d['protocol']=='AsyncAPI' else {n:operacao(n,'GET' if o['read'] and rest else 'POST',o['path'],[],vazio,o['read'],n,None if rest else next((q for q in d['description']['operations'] if re.match('query '+n+r'\b',q)),None)) for n,o in e['operations'].items()}
        # O receptor antigo era local e respondia só a si mesmo: não há endereço para levar.
        put(org,actor,base('int-'+sha256(e['alias'].encode()).hexdigest()[:12],e['alias'],project,env,actor,'GraphQL' if d['protocol']=='GraphQL' else 'REST','Central de integrações','Veio da Central de integrações, que só respondia a um receptor de ensaio. Cadastre o endereço real como outro sistema.',dict(auth='Bearer'),ops));done+=1
    n=db.execute(sa.text("SELECT count(DISTINCT (org,registro)) FROM admin_log WHERE area='Sistemas externos' AND tipo='sistema'")).scalar()
    if n<done:raise RuntimeError('Um sistema ficou sem registro novo')
    for t in TOUCHED:op.execute(f'ALTER TABLE {t} FORCE ROW LEVEL SECURITY')


def downgrade():
    raise RuntimeError('Preserve os cadastros. Volte à imagem anterior com a cópia feita antes da migração.')
