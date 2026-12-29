"""Fila multimodal simulada e repositório local de ativos no diário transacional."""
import base64, io, math, os, re, struct, time, uuid, wave
from hashlib import sha256
from concurrent.futures import ThreadPoolExecutor
from fastapi import HTTPException
import access, api59, connections, escolha, library, model_profiles, providers, routing, telemetry, webhooks41
from catalog import connect, dict_row, require, digest
import ambiente

AREA='Gateway de IA'
ENV=os.getenv('FORGEIA_ENV')
POOL=ThreadPoolExecutor(2, thread_name_prefix='simulador')
FORMATS={'texto':'text/plain','imagem':'image/svg+xml','vídeo':'image/svg+xml','áudio':'audio/wav','embeddings':'application/json'}
RATES={'texto':1,'imagem':2,'vídeo':4,'áudio':2,'embeddings':1}
PERSONAL=re.compile(r'@|(?:\d[. ()+/-]*){9}|\b(?:cpf|cnpj|senha|token|rg|chave privada|endereço|telefone|e-mail)\b',re.I)
MODERATION=re.compile(r'\b(?:fraude|ódio|ameaçar|nudez|pornografia|exploração sexual|falsa urgência|deepfake)\b',re.I)


def safe(text):
    require(isinstance(text,str) and 1<=len(text.strip())<=512,422,'Informe até 512 caracteres')
    text=' '.join(text.split())
    require(not PERSONAL.search(text),403,'Política de dados pessoais')
    require(not MODERATION.search(text),403,'Moderação recusou o conteúdo')
    return text


def consulta(text):
    """Pergunta de um trabalho para a busca nas bases: sai o que a política recusa e fica o assunto. Recusar a pergunta inteira pararia a demanda."""
    text=re.sub(r'\S*@\S*',' ',str(text))
    for rx in (PERSONAL,MODERATION):text=rx.sub(' ',text)
    return ' '.join(text.split())[:512].strip() or 'pedido'


def render(job):
    key=digest([job[k] for k in ('prompt','seed','model','version','mode')])
    mode=job['mode']
    if mode=='texto':
        return ('Rascunho de IA · '+job['prompt']+' ['+key[:8]+']').encode()
    if mode=='embeddings':
        return providers.encode([round((n-128)/128,4) for n in bytes.fromhex(key)])
    if mode in ('imagem','vídeo'):
        motion='<animate attributeName="cx" values="60;260;60" dur="3s" repeatCount="1"/>' if mode=='vídeo' else ''
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="320" height="180"><rect width="320" height="180" fill="#{key[:6]}"/>'
                f'<circle cx="60" cy="90" r="38" fill="#{key[6:12]}">{motion}</circle></svg>').encode()
    buf=io.BytesIO()
    with wave.open(buf,'wb') as stream:
        stream.setparams((1,2,8000,0,'NONE','NONE'))
        freq=240+int(key[:2],16)
        stream.writeframes(b''.join(struct.pack('<h',int(3000*math.sin(i*math.pi*freq/4000))) for i in range(2000)))
    return buf.getvalue()


def records(c,project):
    rows=c.execute("SELECT seq,actor,action,created,info FROM admin_log WHERE area=%s AND info->>'project'=%s AND info->>'env'=%s ORDER BY seq",
                   (AREA,project,ENV)).fetchall()
    latest={**suppliers(c,project),**{r['info']['id']:r['info'] for r in rows if r['info'].get('kind')!='provider'}}
    return latest,[{k:r[k] for k in ('seq','actor','action','created')} for r in rows[-30:][::-1]]


def suppliers(c,project):
    """Quem atende a fila: as conexões do tipo Simulador, com créditos e cota próprios. O cadastro é um só, em Conexões."""
    out={}
    for k,r in connections.records(c).items():
        if r['provider']!=connections.SIMULADOR or r['scope']!=project or connections.situation(r) in ('Revogada','Vencida'):continue
        f=r.get('fila') or dict(ref='',budget=1000,quota=1000,enabled=True)
        out[k]=dict(kind='provider',id=k,project=project,env=ENV,name=r['account'],ref=f['ref'],adapter='fake',version='1.0',capabilities=FORMATS,limits={'characters':512},estimated=RATES,latency_ms=1500,license='Uso interno fictício',policy='Dados sintéticos internos',budget=f['budget'],quota=f['quota'],enabled=f['enabled'],author=r['owner'])
    return out


def usage(jobs,key):
    own=[j for j in jobs if j['provider']==key]
    return dict(spent=sum(j['cost'] for j in own if j['status']=='Concluído'),
                reserved=sum(j['cost'] for j in own if j['status']=='Na fila'),
                calls=sum(j['status']!='Cancelado' for j in own))


def choose(c,project,items,choices,mode):
    require(isinstance(choices,list) and 1<=len(choices)<=5 and all(isinstance(k,str) for k in choices),422)
    refs=api59.state(c,project)['vault']
    profiles={}
    reasons={}
    for key in choices:
        p=items.get(key,{})
        if p.get('kind')!='provider' or not p['enabled'] or p['ref'] and refs.get(p['ref'],{}).get('status')!='Ativa':
            reasons[key]='Provedor desativado ou referência revogada'
            continue
        u=usage([j for j in items.values() if j['kind']=='job'],key)
        if u['spent']+u['reserved']+RATES[mode]>p['budget'] or u['calls']>=p['quota']:
            reasons[key]='Orçamento ou cota insuficiente'
            continue
        profiles[key]=dict(profile=model_profiles.PROFILES[-1],connection='fake',embeddings=False)
    policy=dict(choices=choices,mode=routing.MODES[1],rules={},revoked=[],until={},spent=0,holds={},budget=1,calls=0,quota=1)
    outcome=escolha.pela_politica(policy,profiles,{},dict(task='Simulação',data='Interna'),True,time.time())
    require(outcome['selected'],409,' · '.join(sorted(set(reasons.values()))) or 'Sem alternativa autorizada')
    return items[outcome['selected']],reasons


def manage(c,org,project,actor,cmd,version,log):
    access.check(c,project,actor,'Ler')
    items,audit=records(c,project)
    ps=[x for x in items.values() if x['kind']=='provider']
    jobs=[x for x in items.values() if x['kind']=='job']
    a,op=cmd.args,cmd.op
    if op=='list':
        refs=api59.state(c,project)['vault']
        return dict(version=version,audit=audit,enabled=ambiente.describe(AREA)['open'],formats=FORMATS,rates=RATES,
                    refs={k:v['name'] for k,v in refs.items() if v['status']=='Ativa'},
                    providers=[dict(p,**usage(jobs,p['id'])) for p in ps],jobs=jobs[::-1])
    ambiente.gate(AREA)
    require(cmd.expected==version,409,'Atualize a tela')
    obj=items.get(a.get('id'))
    def save(d):
        d.update(project=project,env=ENV,updated=time.time())
        log(c,org,actor,AREA,op,d)
        return d
    if op in ('register','toggle'):
        access.check(c,project,actor,'Gerenciar modelo')
        if op=='toggle':
            require(obj and obj['kind']=='provider',404)
            r=connections.get(c,obj['id']);r['fila']=dict(r.get('fila') or {k:obj[k] for k in ('ref','budget','quota')},enabled=not obj['enabled'])
            log(c,org,actor,connections.AREA,'fila',dict(item=r))
            return suppliers(c,project)[obj['id']]
        name=a.get('name','')
        require(isinstance(name,str) and re.fullmatch('[a-z][a-z0-9-]{1,30}',name) and all(p['name']!=name for p in ps),422,'Nome inválido ou repetido')
        require(api59.state(c,project)['vault'].get(a.get('ref'),{}).get('status')=='Ativa',403,'Referência inválida')
        require(all(type(a.get(k))==int and 1<=a[k]<=10000 for k in ('budget','quota')),422,'Orçamento e cota de 1 a 10000')
        import evo
        r=connections.now(dict(id=uuid.uuid4().hex,provider=connections.SIMULADOR,account=name,expires='2099-01-01',scope=project,owner=actor,teto=float(a['budget']),status='Configurado',criada=evo.now(),
            fila=dict(ref=a['ref'],budget=a['budget'],quota=a['quota'],enabled=True)))
        log(c,org,actor,connections.AREA,'fila',dict(item=r))
        return suppliers(c,project)[r['id']]
    if op=='submit':
        access.check(c,project,actor,'Usar conexão')
        require(a.get('policy')=='Interna',403,'Política de dados exige material fictício interno')
        prompt=safe(a.get('prompt'))
        mode=a.get('mode')
        require(mode in FORMATS and type(a.get('seed'))==int and 0<=a['seed']<2**32,422,'Modalidade ou semente inválida')
        p,reasons=choose(c,project,items,a.get('choices'),mode)
        return save(dict(kind='job',id=uuid.uuid4().hex,mode=mode,prompt=prompt,seed=a['seed'],choices=a['choices'],
            provider=p['id'],model=p['name'],version=p['version'],adapter=p['adapter'],rejected=reasons,
            format=FORMATS[mode],policy=p['policy'],license=p['license'],cost=RATES[mode],unit='crédito simulado',
            status='Na fila',trace=telemetry.current(),author=actor,label='Gerado por IA · simulação',created=time.time(),attempt=1,approved=False))
    require(obj and obj['kind']=='job',404,'Job inexistente')
    if op=='approve':
        access.check(c,project,actor,'Aprovar entrega')
        require(actor!=obj['author'] and obj['status']=='Concluído' and not obj['approved'],403,'Revisão independente obrigatória')
        return save(dict(obj,approved=True,reviewer=actor,reviewed=time.time()))
    if op=='export':
        access.check(c,project,actor,'Exportar')
        require(obj['approved'],403,'Revisão humana pendente')
        asset=items['asset-'+obj['id']]
        require(sha256(base64.b64decode(asset['bytes'])).hexdigest()==obj['hash'],409,'Hash divergente')
        return dict(metadata=obj,content=asset['bytes'])
    access.check(c,project,actor,'Usar conexão')
    require(actor==obj['author'],403)
    if op=='cancel':
        require(obj['status']=='Na fila',409)
        return save(dict(obj,status='Cancelado'))
    if op=='resume':
        require(obj['status'] in ('Cancelado','Na fila'),409)
        other={k:v for k,v in items.items() if k!=obj['id']}
        p,reasons=choose(c,project,other,obj['choices'],obj['mode'])
        return save(dict(obj,status='Na fila',attempt=obj['attempt']+1,provider=p['id'],model=p['name'],rejected=reasons))
    require(False,422,'Operação inválida')


def complete(project,actor,ident,attempt,trace=''):
    with telemetry.resume(trace,'gateway61.worker'):_complete(project,actor,ident,attempt)


def _complete(project,actor,ident,attempt):
    import admin, backlog
    time.sleep(1.5)
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        backlog.context(c,project,actor)
        org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id']
        c.execute('SELECT pg_advisory_xact_lock(hashtext(%s))',(str(org),))
        items,_=records(c,project)
        job=items[ident]
        if job['status']!='Na fila' or job['attempt']!=attempt:
            return
        try:
            access.check(c,project,actor,'Usar conexão')
            p,reasons=choose(c,project,{k:v for k,v in items.items() if k!=ident},job['choices'],job['mode'])
        except HTTPException:
            admin.log(c,org,actor,AREA,'blocked',dict(job,status='Cancelado',updated=time.time()))
            return
        job.update(provider=p['id'],model=p['name'],rejected=reasons)
        raw=render(job)
        h=sha256(raw).hexdigest()
        event=dict(id=ident,type='forgeia.ativo',source='gateway61',specversion='1.0',data={'hash':h})
        status,_=webhooks41.deliver(library.secret(org,project,p['ref'] or p['id']),dict(event=event,id=ident,sub=p['id']))
        require(status in (200,202),502)
        admin.log(c,org,actor,AREA,'asset',dict(id='asset-'+ident,kind='asset',project=project,env=ENV,bytes=base64.b64encode(raw).decode()))
        admin.log(c,org,actor,AREA,'settle',dict(job,status='Concluído',hash=h,updated=time.time(),callback=status,
            latency_ms=round((time.time()-job['updated'])*1000),organization=str(org)))


def schedule(project,result):
    return POOL.submit(complete,project,result['author'],result['id'],result['attempt'],result.get('trace',''))
