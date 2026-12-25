"""Pacote assinado, sem histórico ou credenciais. Contrato local de interoperabilidade v1."""
import base64,json,uuid
from hashlib import sha256
from fastapi import HTTPException
from catalog import digest,require
import access,devkit68,kits57,library,marketing70,portable,promotion,skills68,video64,webhooks41
import ambiente

AREA='Interoperabilidade'
VERSION='1.0.0'
TYPES={'persona':'Perfis','skill':'Skills','tool':'Ferramentas','kit':'Plugins'}
ENV=kits57.ENV


def catalog(s):
    result=[]
    for k in s['items']['kit'].values():
        if k['status']!='Ativo':continue
        people=[s['items']['persona'][b['persona']] for b in s['bindings'].values() if b['type']=='kit' and b['active']
                and b['kit']==k['id'] and b['mode']=='conceder' and b['scope']=='organização' and s['items']['persona'][b['persona']]['status']=='Ativo']
        result.append(dict(id=k['id'],name=k['name'],area=k['area'],version=str(k['version'])+'.0.0',compatible=VERSION,
            license='ForgeIA · uso interno',personas=[dict(id=p['id'],name=p['name']) for p in people],
            dependencies=[s['items'][kind][key]['name'] for kind in ('skill','tool') for key in k[kind+'s']]))
    return result


def bundle(s,project,a):
    entry=next((k for k in catalog(s) if k['id']==a.get('kit')),None)
    require(entry and any(x['id']==a.get('persona') for x in entry['personas']),409,'Kit ou persona sem vínculo ativo')
    k=s['items']['kit'][entry['id']]
    objects={}
    def add(kind,key,deps):
        r=s['items'][kind][key]
        require(r['status']=='Ativo' and not r.get('link'),409,'Dependência suspensa ou ligada a conector não portátil')
        fields={f:r[f] for f in kits57.FIELDS[kind] if f in r and f not in ('tools','skills')}
        ident='obj-'+digest([kind,key])[:24]
        data=dict(kind=kind,fields=fields,compatibility=VERSION,license=entry['license'])
        if kind=='kit':data.update(webhook='destination-local',area=k['area'])
        objects[ident]=dict(id=ident,type=TYPES[kind],label=r['name'],version=r['version'],data=data,requires=deps,sensitivity='Interna')
        return ident
    deps=[add('persona',a['persona'],[])]+[add(t,key,[]) for t in ('skill','tool') for key in k[t+'s']]
    root=add('kit',k['id'],deps)
    return portable.package(objects,project,[root])


def validate_objects(items,root):
    deps=items[root]['requires']
    require(len(deps)==len(set(deps)) and set(deps)==set(items)-{root},422)
    personas=0
    for key,item in items.items():
        data=item['data']
        require(isinstance(data,dict),422)
        kind=data.get('kind')
        require(isinstance(kind,str) and kind in TYPES and TYPES[kind]==item['type'],422)
        require((kind=='kit')==(key==root) and (key==root or not item['requires']),422)
        require(data.get('compatibility')==VERSION,422)
        fields=data.get('fields')
        require(isinstance(fields,dict) and set(fields)<=kits57.FIELDS[kind]-{'skills','tools'},422)
        require(isinstance(fields.get('name'),str) and fields['name']==item['label'],422)
        personas+=kind=='persona'
    require(personas==1,422)


def unpack(c,org,project,actor,a,log):
    require(ambiente.receiving() and a.get('binding')=='staging-local',403,'Destino de homologação obrigatório')
    access.check(c,project,actor,'Editar')
    require(isinstance(a.get('archive'),str) and len(a['archive'])<=2700000,413)
    try:
        raw=base64.b64decode(a['archive'],validate=True)
        items,m=promotion.archive(raw)
        root,=m['roots']
        k=items[root]
        require(k['type']=='Plugins' and k['data']['webhook']=='destination-local',422)
        validate_objects(items,root)
        require(m['origin']==dict(project=project,environment='simulation'),403,'Origem incompatível')
    except HTTPException:raise
    except Exception:require(False,422,'Pacote incompatível ou assinatura inválida')
    refs={'skills':[],'tools':[]}
    state=skills68.kit_state(c,project)
    require(state['enabled'],409,'Ative Personas e kits no destino')
    for key in k['requires']+[root]:
        item=items[key]
        data=item['data']
        kind=data['kind']
        fields=dict(data['fields'])
        if kind=='kit':fields.update(skills=sorted(refs['skills']),tools=sorted(refs['tools']))
        existing=skills68.by_name(state,kind,fields['name'],fields.get('area'))
        if existing:
            require(all(existing.get(f)==v for f,v in fields.items()) and existing['status'] in ('Rascunho','Em revisão','Aprovado','Ativo'),409,'Conflito no destino')
        obj=skills68.upsert(c,org,project,actor,kind,fields,log)
        if kind=='skill':
            require(skills68.record(c,org,project,actor,obj,log)['passed'],422,'Habilidade reprovada')
        if kind in ('tool','skill'):refs[kind+'s'].append(obj['id'])
        else:refs[kind]=obj['id']
    return dict(refs=refs,binding='staging-local',fingerprint=sha256(raw).hexdigest())


def manage(c,org,project,actor,cmd,version,log):
    access.check(c,project,actor,'Ler')
    ambiente.gate(AREA)
    state=skills68.kit_state(c,project)
    if cmd.op=='list':
        _,audit=video64.records(c,project,AREA)
        return dict(version=version,audit=audit,env=ENV,packages=catalog(state),contract=VERSION)
    require(cmd.expected==version,409,'Atualize')
    if cmd.op=='export':
        access.check(c,project,actor,'Exportar')
        ambiente.only_trial('A exportação de ensaio sai só da simulação')
        require(state['enabled'],403)
        raw=bundle(state,project,cmd.args)
        result=dict(fingerprint=sha256(raw).hexdigest(),archive=base64.b64encode(raw).decode())
    elif cmd.op=='import':result=unpack(c,org,project,actor,cmd.args,log)
    else:require(False,422)
    log(c,org,actor,AREA,cmd.op,dict(id=result['fingerprint'],env=ENV,project=project,binding=result.get('binding')))
    return result


def execute(c,org,project,g,key,text,trace):
    from admin import log
    ambiente.gate(AREA)
    import re
    require(isinstance(key,str) and re.fullmatch('[a-zA-Z0-9_-]{8,64}',key) and isinstance(text,str) and 0<len(text.strip())<=400,422)
    devkit68.authorize(c,org,project,marketing70.AGENT,'mkt-etica')
    state=skills68.kit_state(c,project)
    status=skills68.status(c,org,project,'Marketing',marketing70.KIT,marketing70.AGENT)
    sk=next((x for x in status['skills'] if x.get('handler')=='psicologia_etica' and x['status']=='Ativo'),None)
    require(sk and sk['id'] in status['agent']['effective']['skills'] and status['kit']['id'] in status['agent']['effective']['kits'],403)
    import gov116
    gov116.stop(c,project,g['actor'],vendor=gov116.HOOK,tool=AREA)
    ident=digest([str(org),project,ENV,g['client'],key])
    c.execute('SELECT pg_advisory_xact_lock(hashtext(%s))',(ident,))
    prev=c.execute("SELECT info FROM admin_log WHERE area=%s AND action='run' AND info->>'id'=%s",(AREA,ident)).fetchone()
    if prev:
        require(prev['info']['input']==digest(text),409,'Chave reutilizada com outro conteúdo')
        return prev['info']['result']
    out=skills68.run(sk['handler'],dict(texto=text),sk['params'])
    event=dict(specversion='1.0',id=uuid.uuid4().hex,type='lab.forgeia.kit.v1',source='/'+ENV+'/'+project,correlation=trace,data=dict(accepted=out['aceito']))
    ref=ENV+'-local'
    if g.get('callback'):
        from http.client import HTTPConnection,HTTPException as TransportError
        raw=portable.encode(event)
        headers=webhooks41.headers(bytes.fromhex(g['callback']),event['id'],raw)
        conn=HTTPConnection('127.0.0.1',18778,timeout=2)
        try:
            conn.request('POST','/kit',raw,headers)
            status=conn.getresponse().status
        except (TransportError,OSError):require(False,502,'Receptor da demonstração indisponível')
        finally:conn.close()
    else:
        status,_=webhooks41.deliver(library.secret(org,project,ref),dict(id=event['id'],event=event,sub=ref))
    require(status==202,502,'Receptor local indisponível')
    result=dict(trace=trace,accepted=out['aceito'],event=event['id'],receipt=status,version=VERSION)
    log(c,org,g['actor'],AREA,'run',dict(id=ident,input=digest(text),project=project,env=ENV,result=result))
    return result
