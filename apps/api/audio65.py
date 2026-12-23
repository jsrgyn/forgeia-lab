import base64,hashlib,json,socket,time,uuid,math
from catalog import require
from bridge60 import PATH
import gateway61,video64,access

AREA='Áudio local'


def contracts(text,content,lang):
    return dict(enabled=False,verified=False,tts=dict(url='https://texttospeech.googleapis.com/v1/text:synthesize',
        body=dict(input=dict(text=text),voice=dict(languageCode=lang),audioConfig=dict(audioEncoding='LINEAR16'))),
        stt=dict(url='https://speech.googleapis.com/v1/speech:recognize',
        body=dict(config=dict(languageCode=lang,encoding='LINEAR16',sampleRateHertz=8000),audio=dict(content=content))))


def produce(job):
    with socket.socket(socket.AF_UNIX) as sock:
        sock.settimeout(25)
        sock.connect(PATH)
        sock.sendall(json.dumps(dict(service='audio65',job=job['audio'])).encode()+b'\n')
        result=json.loads(sock.makefile('rb').readline(1000000))
    raw=base64.b64decode(result['content'],validate=True)
    if not raw.startswith(b'RIFF') or raw[8:12]!=b'WAVE':
        raise ValueError('Áudio inválido')
    return result,hashlib.sha256(raw).hexdigest()


def manage(c,org,project,actor,cmd,version,log):
    a,op=cmd.args,cmd.op
    access.check(c,project,actor,'Ler')
    items,audit=video64.records(c,project,AREA)
    if op=='list':
        return dict(version=version,audit=audit,jobs=[x for x in items.values() if x['kind']=='job'][::-1],
            enabled=gateway61.ENV=='simulation',adapters=contracts('Amostra','','pt-BR'))
    require(gateway61.ENV=='simulation',403)
    require(cmd.expected==version,409,'Atualize a tela')
    access.check(c,project,actor,'Executar')
    def save(d):
        log(c,org,actor,AREA,op,d)
        return d
    if op=='submit':
        require(a.get('voice')=='tonal' and not a.get('clone'),403,'Clonagem bloqueada. Somente voz tonal sintética')
        text=gateway61.safe(a.get('text'))
        start,end=a.get('start',0),a.get('end') or len(text)
        require(type(start)==type(end)==int and 0<=start<end<=len(text) and text[start:end].strip() and len(text.encode())<=150,422,'Corte inválido ou texto acima de 150 bytes')
        require(a.get('language') in ('pt-BR','en','es'),422)
        return save(dict(id=uuid.uuid4().hex,author=actor,kind='job',project=project,env=gateway61.ENV,
            audio=dict(text=text,start=len(text[:start].encode()),end=len(text[:end].encode())),excerpt=text[start:end],
            language=a['language'],voice='Tonal v1',consent='Não aplicável, sem voz humana',
            license='Composição própria · PCM',label='Gerado por IA · simulação tonal',attempt=1,status='Na fila',created=time.time()))
    j=items.get(a.get('id'))
    require(j and j['kind']=='job',404)
    if op=='cancel':
        require(j['author']==actor and j['status']=='Na fila',403)
        return save(dict(j,status='Cancelado'))
    if op=='resume':
        require(j['author']==actor and j['status'] in ('Na fila','Cancelado','Falha'),403)
        return save(dict(j,status='Na fila',attempt=j['attempt']+1))
    if op=='approve':
        access.check(c,project,actor,'Aprovar entrega')
        require(actor!=j['author'] and j['status']=='Concluído',403)
        return save(dict(j,status='Aprovado',reviewer=actor))
    require(j['status']=='Aprovado',403,'Aprovação pendente')
    access.check(c,project,actor,'Exportar')
    data=items['file-'+j['id']]['content']
    require(hashlib.sha256(base64.b64decode(data)).hexdigest()==j['hash'],409)
    if op=='contracts':return contracts(j['excerpt'],data,j['language'])
    if op=='download':return dict(content=data,hash=j['hash'])
    require(op=='video' and len(j['excerpt'])<=65 and a.get('profile') in video64.PROFILES,422,'Para vídeo use até 65 caracteres e formato válido')
    require(not video64.image63.BLOCK.search(j['excerpt']) and not any(x in j['excerpt'] for x in '<>'),403)
    duration=max(1,math.ceil(j['checks']['seconds']))
    result=dict(id=uuid.uuid4().hex,author=actor,kind='job',project=project,env=gateway61.ENV,scenes=[j['excerpt']],
        storyboard=[dict(start=0,end=duration,text=j['excerpt'])],seconds=duration,duration=duration,profile=a['profile'],
        status='Na fila',published=False,request=None,attempt=1,cost=duration,unit='créditos fictícios',license=j['license'],
        label=j['label'],audio=j['audio'],audio_hash=j['hash'],created=time.time())
    log(c,org,actor,video64.AREA,'narration',result)
    return result


def schedule(job):
    return gateway61.POOL.submit(video64.complete,job,AREA,produce)
