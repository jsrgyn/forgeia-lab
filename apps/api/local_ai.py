"""No arbitrary URLs, redirects, downloads or fallback transports."""
import os,resource,shutil,time,json,re
from pathlib import Path
from uuid import uuid4
from http.client import HTTPConnection
from pydantic import BaseModel,Field
from catalog import require
import access

AREA='IA · Local'
SERVERS={'Ollama':('ollama',11434),'llama.cpp':('llamacpp',8080),'vLLM':('vllm',8000)}
MIB=1024**2


def diagnostics():
    mem={k:int(v.split()[0])//1024 for k,v in (line.split(':',1) for line in Path('/proc/meminfo').read_text().splitlines())}
    def limit(name):
        p=Path('/sys/fs/cgroup')/name
        return p.read_text().strip() if p.exists() else 'max'
    quota=limit('cpu.max').split()
    cpu=len(os.sched_getaffinity(0))
    if quota[0]!='max':
        cpu=min(cpu,int(quota[0])/int(quota[1]))
    ram=mem['MemTotal']
    free=mem['MemAvailable']
    if limit('memory.max')!='max':
        ram=min(ram,int(limit('memory.max'))//MIB)
        free=min(free,ram-int(limit('memory.current'))//MIB)
    return dict(cpu=cpu,ram=ram,free=free,disk=shutil.disk_usage('/srv').free//MIB,
                gpu='Dispositivo visível, aceleração não verificada' if any(Path(p).exists() for p in ('/dev/nvidia0','/dev/dri')) else 'Indisponível, sem dispositivo no contêiner',
                runtime='Contêiner' if Path('/.dockerenv').exists() else 'Host',pids=limit('pids.max'))


class Entry(BaseModel,extra='forbid'):
    server:str
    model:str=Field(pattern=r'^[A-Za-z0-9_.:-]{1,80}$')
    source:str=Field(min_length=2,max_length=120)
    license:str=Field(min_length=2,max_length=80)
    revision:str=Field(pattern=r'^[0-9a-f]{40,64}$')
    quantization:str=Field(min_length=2,max_length=24)
    context:int=Field(ge=128,le=131072)
    memory:int=Field(ge=1,le=1048576)
    concurrency:int=Field(ge=1,le=8)
    timeout:int=Field(ge=1,le=4)
    size:int=Field(ge=1,le=1048576)


def local_request(r,path,body=None):
    host,port=SERVERS[r['server']]
    conn=HTTPConnection(host,port,timeout=r['timeout'])
    try:
        conn.request('GET' if body is None else 'POST',path,json.dumps(body) if body else None,{'Content-Type':'application/json'})
        response=conn.getresponse()
        require(response.status==200,503,'Servidor recusou o contrato local')
        return json.loads(response.read(131072))
    finally:
        conn.close()


def probe(r,hardware,run=False,transport=local_request):
    start=time.monotonic()
    status='Servidor desligado ou indisponível'
    names=[]
    tokens=None
    ollama=r['server']=='Ollama'
    try:
        if run and r['memory']*r['concurrency']>min(2048,hardware['free']):
            status='Memória insuficiente'
        else:
            result=transport(r,'/api/tags' if ollama else '/v1/models')
            names=[x['name' if ollama else 'id'] for x in result['models' if ollama else 'data']]
            status='Modelo ausente' if r['model'] not in names else 'Disponível'
            if status=='Disponível' and run:
                if ollama:
                    answer=transport(r,'/api/generate',dict(model=r['model'],prompt='Diga OK',stream=False,
                                     options=dict(num_predict=8,num_ctx=r['context'])))
                    require(answer.get('done') and answer.get('response'),502)
                    tokens=answer.get('eval_count')
                else:
                    answer=transport(r,'/v1/chat/completions',dict(model=r['model'],messages=[dict(role='user',content='Diga OK')],max_tokens=8))
                    require(answer['choices'][0]['message']['content'],502)
                    tokens=answer.get('usage',{}).get('completion_tokens')
                status='Teste local concluído'
    except (OSError,ValueError,KeyError,TypeError,IndexError):
        status='Servidor desligado ou indisponível'
    return dict(status=status,installed=names[:50],latency_ms=round((time.monotonic()-start)*1000,3),
                tokens=tokens,api_peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


def manage(c,org,project,actor,cmd,version,log):
    rows={x['info']['item']['id']:x['info']['item'] for x in c.execute(
        'SELECT info FROM admin_log WHERE area=%s ORDER BY seq',(AREA,))}
    hardware=diagnostics()
    if cmd.op=='list':
        return dict(version=version,hardware=hardware,servers=list(SERVERS),records=list(rows.values()),
                    audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30',(AREA,)).fetchall())
    access.check(c,project,actor,'Gerenciar modelo')
    require(cmd.expected==version,409,'Atualize o painel')
    d=cmd.args
    if cmd.op=='create':
        entry=Entry.model_validate(d)
        require(entry.server in SERVERS and 'cloud' not in entry.model.lower())
        r=dict(**entry.model_dump(),id=str(uuid4()),status='Não verificado',reviewed=False,location='Contêiner interno')
    else:
        r=rows.get(d['id'])
        require(r,404)
        if cmd.op=='download':
            require(d.get('confirm')==str(r['size']),409,'Confira o tamanho')
            require(False,403,'Downloads desativados no laboratório')
        elif cmd.op=='review':
            r.update(reviewed=True,reviewer=actor)
        else:
            require(cmd.op in ('discover','test') and set(d)=={'id'},422)
            require(cmd.op!='test' or r['reviewed'],409,'Confira origem e licença')
            r.update(probe(r,hardware,cmd.op=='test'))
    log(c,org,actor,AREA,cmd.op,dict(item=r))
    return r
