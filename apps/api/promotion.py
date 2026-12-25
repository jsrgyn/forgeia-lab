"""Versioned configuration bundles. No imported object is executed or granted authority."""
from base64 import b64decode
from binascii import Error as Base64Error
from hashlib import sha256
from pathlib import Path
import json, re, stat, subprocess, tempfile, zipfile, io
from fastapi import Request, HTTPException
import access, catalog, portable
from db import target
from catalog import router, require, digest, connect, dict_row

AREA='Promoções'
MODES=('criar','ignorar','atualizar','duplicar','remapear')
SENSITIVE={'Conexões','Perfis','Políticas','Vínculos','Plugins','Aliases','Agentes','Eventos','Fluxos','Templates','Filas'}
PATTERN=r'(manifest\.json|checksums\.sha256|signature\.bin|config/obj-[0-9a-f]{24}\.json|docs/obj-[0-9a-f]{24}\.md|assets/indice\.txt|schemas/object\.json)'


def check(test):
    require(test,422,'Pacote incompatível ou sem integridade')


def unique(pairs):
    check(len(pairs)==len(dict(pairs)))
    return dict(pairs)


def parse(raw):
    return json.loads(raw.decode('utf-8'),object_pairs_hook=unique,parse_constant=lambda x:check(False))


def schema(value,rule):
    # Closed JSON Schema subset used by the v1 object contract.
    types={'array':list,'integer':int,'string':str,'object':dict}
    if 'type' in rule:check(type(value) is types[rule['type']])
    if 'pattern' in rule:check(re.fullmatch(rule['pattern'],value))
    if 'enum' in rule:check(value in rule['enum'])
    if 'required' in rule:check(set(rule['required'])==set(value))
    for field,sub in rule.get('properties',{}).items():schema(value[field],sub)
    if 'items' in rule:
        for entry in value:schema(entry,rule['items'])


def archive(raw):
    check(len(raw)<=2_000_000)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        info=z.infolist()
        check(0<len(info)<=512 and len(info)==len(set(z.namelist())))
        check(sum(f.file_size for f in info)<=6_000_000)
        for f in info:
            check(re.fullmatch(PATTERN,f.orig_filename) and f.file_size<=512_000 and
                  f.file_size<=100*max(1,f.compress_size) and not (f.flag_bits&1) and
                  f.compress_type in (0,8) and stat.S_IFMT(f.external_attr>>16) in (0,stat.S_IFREG)
                  and not (f.external_attr>>16)&0o111)
        files={f.filename:z.read(f) for f in info}
    sig=files.pop('signature.bin')
    checks=files.pop('checksums.sha256')
    check(checks==''.join(sha256(files[k]).hexdigest()+'  '+k+'\n' for k in sorted(files)).encode())
    m=parse(files.pop('manifest.json'))
    env=m['origin']['environment']
    check(env in ('simulation','staging','production') and re.fullmatch('[A-Za-z]{2,40}',m['origin']['project']))
    check(m['format']==1 and m['minimum']=='36' and m['files']==sorted(files))
    key=Path('/run/secrets/trust_'+env)
    check(key.is_file())
    with tempfile.NamedTemporaryFile() as fp:
        fp.write(sig)
        fp.flush()
        check(subprocess.run(['openssl','dgst','-sha256','-verify',str(key),'-signature',fp.name],
            input=checks,capture_output=True,timeout=5).returncode==0)
    contract=parse(files['schemas/object.json'])
    check(contract==portable.SCHEMA)
    items={}
    for path,body in files.items():
        if path.startswith('config/'):
            x=parse(body)
            schema(x,portable.SCHEMA)
            check(path=='config/'+x['id']+'.json' and x['version']>=1 and
                  isinstance(x['label'],str) and x['sensitivity'] in ('Interna','Restrita'))
            items[x['id']]=x
        elif path.startswith(('assets/','docs/')):
            portable.safe(body.decode())
    check(set(items)==set(m['dependencies'])==set(m['versions']))
    check(all(v['version']==m['versions'][k] and v['requires']==m['dependencies'][k] for k,v in items.items()))
    check(set(portable.close(items,m['roots']))==set(items))
    return items,m


def state(c):
    rows=c.execute("SELECT seq,info,actor,action,created FROM admin_log WHERE area=%s ORDER BY seq",(AREA,)).fetchall()
    return rows,rows[-1]['info']['objects'] if rows else {}


def plan(items,current,choices,bindings):
    check(set(choices)<=set(items) and set(bindings)<=set(items))
    ids={}
    actions={}
    missing=[]
    for k,x in items.items():
        choice=choices.get(k,{})
        action=choice.get('action','ignorar' if k in current else 'criar')
        check(action in MODES)
        if action=='criar':require(k not in current,409,'Já existe no destino')
        if action=='atualizar':require(k in current,409,'Destino ausente')
        if action=='duplicar':
            ids[k]='obj-'+digest([k,choice['name']])[:24]
            check(choice['name'].strip() and ids[k] not in current)
            portable.safe(choice['name'])
        elif action=='remapear':
            dest=choice['to']
            check(dest in current and current[dest]['type']==x['type'])
            ids[k]=dest
        else:ids[k]=k
        actions[k]=action
    def rewrite(obj):
        if isinstance(obj,dict):return {k:rewrite(v) for k,v in obj.items()}
        if isinstance(obj,list):return [rewrite(v) for v in obj]
        return ids.get(obj,obj) if isinstance(obj,str) else obj
    result=dict(current)
    for k,x in items.items():
        if actions[k] in ('ignorar','remapear'):continue
        row=rewrite(x)
        if actions[k]=='duplicar':row['label']=choices[k]['name']
        if x['type'] in SENSITIVE:
            value=bindings.get(k)
            if not value:missing.append(k)
            else:
                check(re.fullmatch(r'[A-Za-z][A-Za-z0-9_.-]{1,48}',value))
                portable.safe(value)
                row['data']['localBinding']=value
            row['data']['enabled']=False
        result[ids[k]]=row
    require(all(set(x['requires'])<=result.keys() for x in result.values()),409,'Dependência ausente')
    return result,actions,missing


def apply(c,org,actor,kind,objects,meta,log):
    log(c,org,actor,AREA,kind,dict(objects=objects,**meta))
    return dict(count=len(objects),revision=digest(objects))


@router.post('/promotion/{project}')
def promote(project:str,body:dict,request:Request):
    from admin import log
    person=catalog.identity(request,project)
    try:
        with connect() as db:
            c=db.cursor(row_factory=dict_row)
            catalog.authorize(c,request,project,person,'Estrutura')
            access.check(c,project,person,'Exportar')
            org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id']
            c.execute('SELECT pg_advisory_xact_lock(hashtext(%s))',(str(org),))
            rows,current=state(c)
            revision=c.execute('SELECT coalesce(max(seq),0) n FROM admin_log').fetchone()['n']
            scope=[target,str(org),project,revision]
            action=body['op']
            if action=='export':
                require(current,409,'Nenhuma configuração importada')
                clean={k:{**v,'data':{a:b for a,b in v['data'].items() if a!='localBinding'}} for k,v in current.items()}
                blob=portable.package(clean,project,list(clean))
                log(c,org,person,portable.AREA,'reexport',dict(hash=sha256(blob).hexdigest()))
                from base64 import b64encode
                return dict(zip=b64encode(blob).decode())
            if action=='history':
                return dict(history=[dict(seq=r['seq'],date=r['created'],action=r['action'],
                     count=len(r['info']['objects']),approval=digest([scope,r['seq']])) for r in rows])
            if action=='restore':
                old=next((r for r in rows if r['seq']==body['seq']),None)
                require(old and body['approval']==digest([scope,old['seq']]),409,'Histórico mudou')
                return apply(c,org,person,'restore',old['info']['objects'],dict(source=old['seq']),log)
            check(action in ('preview','apply'))
            blob=b64decode(body['zip'],validate=True)
            objects,manifest=archive(blob)
            choices=body.get('choices',{})
            bindings=body.get('bindings',{})
            identity=digest([sha256(blob).hexdigest(),choices,bindings,scope[:3]])
            if action=='apply' and rows and rows[-1]['info'].get('identity')==identity:
                return dict(count=len(current),revision=digest(current),repeated=True)
            result,actions,missing=plan(objects,current,choices,bindings)
            approval=digest([identity,scope,result,actions])
            if action=='preview':
                return dict(approval=approval,missing=missing,revision=revision,destination=project,
                    origin=manifest['origin'],hash=sha256(blob).hexdigest(),records=[
                    dict(id=k,label=x['label'],type=x['type'],action=actions[k],exists=k in current,
                         changed=current.get(k)!=x,sensitive=x['type'] in SENSITIVE) for k,x in objects.items()],
                    targets=[pick_target(x) for x in current.values()])
            require(not missing and body['approval']==approval and body.get('confirm') is True,409,
                    'Mapeie os recursos e aprove a prévia vigente')
            if result==current:return dict(count=len(current),revision=digest(current),repeated=True)
            if not rows:apply(c,org,person,'base',{},dict(source=0),log)
            return apply(c,org,person,'apply',result,dict(identity=identity,approval=approval,
                source=sha256(blob).hexdigest(),revision=revision),log)
    except (ValueError,KeyError,TypeError,Base64Error,zipfile.BadZipFile,RecursionError,RuntimeError):
        raise HTTPException(422,'Formato recusado')


def pick_target(x):
    return {k:x[k] for k in ('id','label','type')}
