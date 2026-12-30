"""Portable configuration only. Never serialize event records or raw service accounts."""
import base64
from collections import Counter
from datetime import datetime, timezone
import hashlib
import io
import json
import os
import re
import secrets
import subprocess
import time
import unicodedata
import zipfile

import access, connections, designer, library, local_ai, model_profiles, roster, routing, skills, units
from catalog import digest, require
import ambiente

AREA='Portabilidade'
TYPES='Escritórios Layouts Estrutura Vínculos Agentes Perfis Skills Ferramentas Regras Fluxos Eventos Filas Documentos DNA Contratos Modelos Memória Templates Aliases Plugins Conexões Políticas'.split()
# A unidade de preço dos modelos é o único uso de “token” que passa.
SUSPECT=re.compile(r'(?i)(?<!\bde)(?<!\bre)(?<!\brede)senha|passw(?:or)?d|segredo|secret|(?!(?<=por milhão de )tokens\b)token|api[ _-]?key|private[ _-]?key|bearer|credential|credencial|authorization|cookie|sessionid|sk-[a-z0-9]|://[^\s/]*@|[\w.+-]+@[\w.-]+\.|(?:\d[ .-]?){11}|[A-Za-z0-9+/=_-]{48}')
pending={}
SCHEMA={'type':'object','required':['id','type','version','label','data','requires','sensitivity'],
        'properties':{'id':{'type':'string','pattern':'^obj-[0-9a-f]{24}$'},'data':{'type':'object'},'version':{'type':'integer'},
                      'type':{'enum':TYPES},'requires':{'type':'array','items':{'type':'string'}}}}


def safe(text):
    normalized=unicodedata.normalize('NFKC',text)
    require(not SUSPECT.search(normalized) and '\x00' not in normalized,422,
            'Conteúdo suspeito. Revisão obrigatória antes de exportar.')


def encode(value):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()


def pick(r,fields):
    return {k:r[k] for k in fields.split() if k in r}


def inventory(c,org,project):
    out={}
    aliases={}
    def put(kind,label,body,deps=(),version=1,source=None):
        name,n=label,1
        # Dois itens com o mesmo nome não podem impedir a exportação de todos os outros: o segundo sai numerado, na ordem de criação.
        while (key:='obj-'+digest([kind,label,version])[:24]) in out:
            n+=1
            label=f'{name} ({n})'
        out[key]=dict(id=key,type=kind,label=label,data=body,requires=sorted(set(filter(None,deps))),
                      version=version,sensitivity='Restrita' if kind in ('Perfis','Conexões','Vínculos') else 'Interna')
        if source:
            aliases[str(source)]=key
        return key
    def records(area):
        return {r['item']['id']:r['item'] for r in c.execute(
            "SELECT info->'item' item FROM admin_log WHERE area=%s AND info ? 'item' ORDER BY seq",(area,))}.values()
    roles=access.jobs(project)
    def role(person):
        return roles.get(person,'Remapear')
    import perfis
    profiles=put('Perfis','Responsabilidades',dict(base={p.id:{k:sorted(v) for k,v in p.grants.items()} for p in perfis.available(c)},
        accounts=[dict(role=role(x['person']),profiles=x['roles'],disabled=True)
        for x in c.execute('SELECT person,roles FROM principals ORDER BY person')],
        rules=[{**x,'subject':roles.get(x['subject'],x['subject'])} for x in c.execute(
            'SELECT subject,action,unit,sector,classification,allowed FROM grants_lab ORDER BY subject,action,unit,sector,classification')]))
    layout=put('Layouts','Salas',dict(columns=2,page=12))
    office=put('Escritórios','Fábrica',dict(project=project),[layout,profiles])
    for x in c.execute('SELECT id,name,parent,kind,owner_name FROM nodes WHERE NOT archived ORDER BY name'):
        put('Estrutura',x['kind']+' · '+x['name'],dict(kind=x['kind'],name=x['name'],role=role(x['owner_name']),
            parent=str(x['parent']) if x['parent'] else ''),[office,str(x['parent']) if x['parent'] else ''],source=x['id'])
    for x in c.execute('SELECT node,target,person,scope,duty,since,until_day FROM affiliations ORDER BY since'):
        # Setor inativo não vai no pacote; o vínculo com ele também não.
        if any(str(n) not in aliases for n in (x['node'],x['target']) if n):continue
        body=dict(node=str(x['node']),target=str(x['target'] or ''),role=role(x['person']),
                  scope=x['scope'],duty=x['duty'],since=str(x['since']),until=str(x['until_day'] or ''))
        body['node']=aliases.get(body['node'],body['node'])
        body['target']=aliases.get(body['target'],body['target'])
        put('Vínculos',x['duty']+' '+digest(body)[:12],body,[body['node'],body['target'],profiles])
    import connectors
    for row in connectors.records(c).values():
        definition=put('Plugins',row['alias'],dict(manifest=row['definition'],enabled=False))
        put('Aliases',row['alias'],dict(name=row['alias'],sector=row['sector'],enabled=False,
            reference='vault/'+row['alias']),[definition])
    memory=put('Memória','Política de leitura',dict(mode='Textual',reindex=True))
    docs=[]
    for r in c.execute("""SELECT DISTINCT ON (d.data->>'key') d.data FROM ledger d
      WHERE d.kind='document' AND EXISTS(SELECT 1 FROM ledger a WHERE a.kind='approval'
      AND (a.data->>'document')::bigint=d.id) ORDER BY d.data->>'key',d.id DESC"""):
        x=r['data']
        body={k:v for k,v in x['body'].items() if k in ('origem','entidades','dominios','funcoes','retornos','consultas','formato','nivel','limite','prioridades','relacoes','regras')}
        docs.append(put('DNA',x['key'],dict(body=body,critical=x['critical']),version=x['version']))
    guide=put('Documentos','Referências aprovadas',dict(text='# DNA\n\nConfiguração aprovada do projeto '+project),docs)
    contract=put('Contratos','Entradas e saídas',dict(schemas={k:list(v[:2]) for k,v in library.SCHEMAS.items()}))
    for r in library.items(c).values():
        kind={'Ferramentas':'Ferramentas','Integrações':'Conexões','Regras':'Regras','Documentos':'Documentos','Capacidades':'Contratos'}[r['tab']]
        data=pick(r,'name tab adapter dependency threshold comparison')
        if kind=='Conexões':
            data.update(reference='vault/'+digest(r['name'])[:12],enabled=False)
        put(kind,r['name'],data,[contract,r.get('dependency')],version=r['version'],source=r['id'])
    # Ferramentas prontas, próprias e de sistemas ligados, que os agentes usam desde o registro único. Vão só como referência.
    books=library.items(c)
    for r in library.tools(c).values():
        if r['id'] not in books:put('Ferramentas',r['name'],pick(r,'name tab adapter'),[contract],source=r['id'])
    for r in records(skills.AREA):
        put('Skills',r['name'],pick(r,'name purpose instructions examples variables sources tools contracts tests scope target dependency'),
            [contract,r.get('dependency'),r.get('tools')],source=r['id'])
    for r in roster.roster(c,org,project).values():
        put('Agentes',r['label'],dict(**pick(r,'name function level superior shift capacity priority skills tool limits documents area profession intro duties instructions autonomy approvals'),
            responsible=role(r['human'])),[office,guide,r['superior'],*(t for t in r['tools'] if t in aliases)],source=r['id'])
    put('Conexões','Simulador',dict(provider='fake',enabled=False),source='fake')
    # Conexão embutida dos modelos de vetores da etapa 81.
    put('Conexões','Vetores locais',dict(provider='local81',enabled=False),source='local81')
    for area in (connections.AREA,local_ai.AREA):
        for r in records(area):
            data=pick(r,'provider model region quota server revision')
            label=str(r.get('provider',area))+' '+digest(data)[:10]
            put('Conexões',label,dict(**data,reference='vault/'+digest(label)[:12],enabled=False),source=r['id'])
    for r in records(model_profiles.AREA):
        put('Modelos',r['name'],pick(r,'profile connection model revision parameters context output tools structured embeddings unit policy variant'),
            [r['connection']],source=r['id'])
    for r in records(routing.AREA):
        put('Políticas',r['name'],pick(r,'name mode budget quota quality cost latency timeout local choices rules'),r['choices'],source=r['id'])
    def flow(name,steps,version=1):
        deps=[guide,profiles,memory,contract]
        nodes=[]
        steps_by_id={n['id']:'step-'+str(i) for i,n in enumerate(steps) if 'id' in n}
        for i,n in enumerate(steps):
            node=pick(n,'kind queue event label release risk quorum deadline calendar priority minimum returns skill tool documents policy memory')
            node.update(id='step-'+str(i),role=n.get('role') or role(n.get('owner')),
                        substitute=role(n['substitute']) if n.get('substitute') else '',
                        after=[steps_by_id[a] for a in n['after']] if 'after' in n else (['step-'+str(i-1)] if i else []))
            for kind,field in [('Filas','queue'),('Eventos','event')]:
                label=n.get(field) or n.get('label')
                ref='obj-'+digest([kind,label,1])[:24]
                if ref not in out:
                    put(kind,label,dict(name=label))
                deps.append(ref)
                node[field]=ref
            deps.extend(n.get(k) for k in ('skill','tool','policy'))
            nodes.append(node)
        return put('Fluxos',name,dict(nodes=nodes),deps,version)
    for name,t in units.packages().items():
        ref=flow('Modelo · '+name,t['steps'])
        put('Templates',name,dict(flow=ref),[ref])
    for r in records(designer.AREA):
        if 'done' not in r and r['status']!='Arquivado':
            flow(r['name'],r['nodes'],r['version'])
    def resolve(value):
        if isinstance(value,list):return [resolve(v) for v in value]
        if isinstance(value,dict):return {k:resolve(v) for k,v in value.items()}
        return aliases.get(value,value) if isinstance(value,str) else value
    for x in out.values():
        x['requires']=resolve(x['requires'])
        x['data']=resolve(x['data'])
    return out


def inspect_data(value,dependencies):
    if isinstance(value,dict):
        for k,v in value.items():
            safe(k)
            inspect_data(v,dependencies)
    elif isinstance(value,list):
        for v in value:
            inspect_data(v,dependencies)
    elif isinstance(value,str) and value not in dependencies:
        safe(value)
    elif isinstance(value,int):
        safe(str(value))


def close(items,roots):
    require(roots and isinstance(roots,list) and all(isinstance(k,str) for k in roots),422,'Selecione uma configuração')
    todo=list(roots)
    included={}
    while todo:
        key=todo.pop()
        if key in included:continue
        require(key in items,409,'Dependência ausente ou fora da organização')
        x=items[key]
        inspect_data(x['data'],x['requires'])
        safe(x['label'])
        included[key]=x
        todo.extend(x['requires'])
    return included


def package(items,project,roots):
    selected=close(items,roots)
    files={}
    for k,x in selected.items():
        files['config/'+k+'.json']=encode(x)
        if x['type'] in ('Documentos','DNA'):
            text=x['data'].get('text') or '# '+x['label']+'\n\n'+encode(x['data']).decode()
            safe(text)
            files['docs/'+k+'.md']=text.encode()
    files['assets/indice.txt']=('\n'.join(x['label'] for x in selected.values())).encode()
    safe(files['assets/indice.txt'].decode())
    files['schemas/object.json']=encode(SCHEMA)
    manifest=dict(format=1,minimum='36',origin=dict(project=project,environment=ambiente.ENV if os.getenv('FORGEIA_ENV') else 'legacy'),
        utc=datetime.now(timezone.utc).isoformat(),roots=roots,files=sorted(files),
        dependencies={k:x['requires'] for k,x in selected.items()},versions={k:x['version'] for k,x in selected.items()})
    files['manifest.json']=encode(manifest)
    checks=''.join(hashlib.sha256(files[k]).hexdigest()+'  '+k+'\n' for k in sorted(files)).encode()
    files['checksums.sha256']=checks
    files['signature.bin']=subprocess.run(['openssl','dgst','-sha256','-sign','/run/secrets/export_key'],
        input=checks,capture_output=True,check=True,timeout=5).stdout
    stream=io.BytesIO()
    with zipfile.ZipFile(stream,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for path,content in files.items():z.writestr(path,content)
    require(stream.tell()<=2_000_000,413)
    return stream.getvalue()


def manage(c,org,project,actor,cmd,version,log,session):
    access.check(c,project,actor,'Exportar')
    access.check(c,project,actor,'Estrutura')
    now=time.monotonic()
    for key in list(pending):
        if pending.get(key,(0,))[0]<=now:pending.pop(key,None)
    if cmd.op=='download':
        key=cmd.args.get('grant','')
        entry=pending.get(key)
        require(entry and entry[1]==(session,project,actor) and entry[0]>now,403,'Download expirado ou indisponível')
        require(pending.pop(key,None),403)
        log(c,org,actor,AREA,'download',dict(hash=hashlib.sha256(entry[2]).hexdigest()))
        return dict(zip=base64.b64encode(entry[2]).decode())
    items=inventory(c,org,project)
    if cmd.op=='list':
        return dict(version=version,project=project,types=TYPES,
          records=[{k:v for k,v in x.items() if k!='data'} for x in items.values()],
          audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30',(AREA,)).fetchall())
    require(cmd.expected==version,409,'Atualize a prévia')
    roots=cmd.args['roots']
    selected=close(items,roots)
    report=dict(counts=dict(Counter(x['type'] for x in selected.values())),included=list(selected),
                omitted=sorted(set(items)-set(selected)),review=digest(selected))
    if cmd.op=='preview':return report
    require(cmd.op=='export' and cmd.args.get('review')==report['review'],409,'Revise a seleção')
    require(len(pending)<16,429)
    require(os.path.exists('/run/secrets/export_key'),403,'Este ambiente não assina pacotes. Exporte pela simulação ou pela homologação')
    blob=package(items,project,roots)
    key=secrets.token_urlsafe(32)
    log(c,org,actor,AREA,'export',dict(count=len(selected),hash=hashlib.sha256(blob).hexdigest()))
    pending[key]=(time.monotonic()+60,(session,project,actor),blob)
    return dict(grant=key)
