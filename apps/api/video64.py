"""Fila de vídeo. O adaptador de contrato não tem cliente de rede."""
import base64,hashlib,json,socket,time,uuid
import access,backlog,gateway61,image63
from bridge60 import PATH
from catalog import require,connect,dict_row
from movie64 import PROFILES
from psycopg.errors import QueryCanceled

AREA='Vídeo local'
MODEL='gemini-omni-1.2-flash'


def records(c,project,area=AREA):
    # Retry only a timed-out read. The savepoint keeps the outer transaction,
    # its organization context and any preceding writes intact.
    try:
        with c.connection.transaction():
            return _read_records(c,project,area)
    except QueryCanceled as error:
        if 'statement timeout' not in str(error):
            raise
    return _read_records(c,project,area)


def _read_records(c,project,area):
    # Keep first-seen order and the full audit tail, but only transfer the
    # latest payload per id. Historical media may be several MB per revision.
    rows=c.execute("""
        WITH history AS (
            SELECT org, seq, actor, action, created, info->>'id' AS item_id
            FROM admin_log
            WHERE area=%s AND info->>'project'=%s AND info->>'env'=%s
        ), latest AS (
            SELECT org, min(seq) AS first_seq, max(seq) AS seq
            FROM history GROUP BY org, item_id
        ), audit AS (
            SELECT org, seq, actor, action, created FROM history ORDER BY seq DESC LIMIT 30
        )
        SELECT l.first_seq, a.seq, a.actor, a.action, a.created, d.info
        FROM latest l FULL JOIN audit a USING (org, seq)
        LEFT JOIN admin_log d ON d.org=l.org AND d.seq=l.seq
        ORDER BY l.first_seq NULLS LAST
    """,(area,project,gateway61.ENV)).fetchall()
    items={r['info']['id']:r['info'] for r in rows if r['first_seq'] is not None}
    audit=[{k:r[k] for k in ('seq','actor','action','created')} for r in rows if r['seq'] is not None]
    return items,sorted(audit,key=lambda x:x['seq'],reverse=True)


def manage(c,org,project,actor,cmd,version,log):
    a,op=cmd.args,cmd.op
    access.check(c,project,actor,'Ler')
    items,audit=records(c,project)
    if op=='list':
        return dict(version=version,audit=audit,jobs=[x for x in items.values() if x['kind']=='job'][::-1],
            profiles=PROFILES,external={'model':MODEL,'enabled':False,'verified':False},enabled=gateway61.ENV=='simulation')
    require(gateway61.ENV=='simulation',403)
    require(cmd.expected==version,409,'Atualize a tela')
    access.check(c,project,actor,'Executar')
    def save(d):
        log(c,org,actor,AREA,op,d)
        return d
    if op=='submit':
        scenes=a.get('scenes')
        seconds=a.get('seconds')
        require(isinstance(scenes,list) and 1<=len(scenes)<=10 and type(seconds)==int and 1<=seconds<=10 and len(scenes)*seconds<=30,422,'Duração máxima de 30 segundos')
        require(a.get('profile') in PROFILES,422)
        require(all(isinstance(x,str) and len(x)<=65 and not image63.BLOCK.search(x) and '<' not in x and '>' not in x for x in scenes),422,'Cena inválida')
        lines=[gateway61.safe(x) for x in scenes]
        price=len(lines)*seconds
        require(type(a.get('budget'))==int and a['budget']>=price,409,'Orçamento insuficiente')
        require(a.get('adapter') in ('local','contrato'),403,'Fornecedor externo desativado')
        request=dict(method='client.interactions.create',args=dict(model=MODEL,input='\n'.join(lines))) if a['adapter']=='contrato' else None
        return save(dict(id=uuid.uuid4().hex,kind='job',author=actor,project=project,env=gateway61.ENV,scenes=lines,
            storyboard=[dict(start=i*seconds,end=(i+1)*seconds,text=line) for i,line in enumerate(lines)],seconds=seconds,
            duration=price,profile=a['profile'],status='Na fila',published=False,request=request,attempt=1,
            cost=price,unit='créditos fictícios',license='Composição própria',label='Gerado por IA · vídeo simulado',created=time.time()))
    job=items.get(a.get('id'))
    require(job and job['kind']=='job',404)
    if op=='approve':
        access.check(c,project,actor,'Aprovar entrega')
        require(actor!=job['author'] and job['status']=='Concluído',403)
        return save(dict(job,status='Aprovado',reviewer=actor))
    if op in ('preview','download'):
        require(job['status'] in ('Concluído','Aprovado'),409)
        data=items['file-'+job['id']]
        if op=='preview':
            return {'thumbnail':data['thumbnail'],'srt':data['srt'],'vtt':data['vtt']}
        access.check(c,project,actor,'Exportar')
        require(job['status']=='Aprovado',403,'Aprovação pendente')
        require(hashlib.sha256(base64.b64decode(data['content'],validate=True)).hexdigest()==job['hash'],409)
        return dict(data,hash=job['hash'])
    require(actor==job['author'],403)
    if op=='cancel':
        require(job['status']=='Na fila',409)
        return save(dict(job,status='Cancelado'))
    require(op=='resume' and job['status'] in ('Na fila','Cancelado','Falha'),409)
    return save(dict(job,status='Na fila',attempt=job['attempt']+1))


def produce(job):
    with socket.socket(socket.AF_UNIX) as sock:
        sock.settimeout(35)
        sock.connect(PATH)
        sock.sendall(json.dumps(dict(service='video64',job={k:job[k] for k in ('scenes','profile','seconds','audio','audio_hash') if k in job})).encode()+b'\n')
        output=json.loads(sock.makefile('rb').readline(5_000_000))
    if job['request']:
        # Mesmo contrato do campo output_video.data do SDK, alimentado pelo render local.
        fixture={'output_video':{'data':output['content']}}
        output['content']=fixture['output_video']['data']
    raw=base64.b64decode(output['content'],validate=True)
    require(0<len(raw)<=3000000 and raw[4:8]==b'ftyp',422)
    return output,hashlib.sha256(raw).hexdigest()


def complete(job,area=AREA,producer=produce):
    import admin
    time.sleep(1)
    project,actor=job['project'],job['author']
    def current(c):
        backlog.context(c,project,actor)
        org=c.execute('SELECT org_id FROM lab_orgs').fetchone()['org_id']
        c.execute('SELECT pg_advisory_xact_lock(hashtext(%s))',(str(org),))
        access.check(c,project,actor,'Executar')
        item=records(c,project,area)[0][job['id']]
        return org if item['status']=='Na fila' and item['attempt']==job['attempt'] else None
    with connect() as db:
        if not current(db.cursor(row_factory=dict_row)):
            return
    try:
        output,checksum=producer(job)
    except (OSError,ValueError,KeyError):
        output=None
    with connect() as db:
        c=db.cursor(row_factory=dict_row)
        org=current(c)
        if not org:return
        if output:
            admin.log(c,org,actor,area,'asset',dict(id='file-'+job['id'],kind='file',project=project,env=gateway61.ENV,**output))
            job=dict(job,hash=checksum,checks=output['checks'],engine=output['ffmpeg'])
        admin.log(c,org,actor,area,'result',dict(job,status='Concluído' if output else 'Falha',finished=time.time()))


def schedule(job):
    return gateway61.POOL.submit(complete,job)
