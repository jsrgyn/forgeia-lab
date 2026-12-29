"""Etapa 145 · cofre de credenciais e saída controlada. Em instância descartável de homologação, sem provedor real e sem gasto.
1) rede de cada contêiner; 2) servidor de contrato com certificado de teste; 3) recusas de destino e de recibo; 4) chave cadastrada, usada, trocada e revogada;
5) emergência; 6) banco sozinho não decifra; 7) serviço parado; 8) busca pela chave de teste em banco, registros, cópia, respostas e arquivos.
Uso: . ./engine.sh; python3 -B tests/cofre145.py <instância> [--externo]   (--externo confere também um site público, sem dado nenhum)"""
import hashlib,json,os,secrets,shutil,subprocess,sys,threading,time
from pathlib import Path
sys.path[:0]=['tests','.']
from apoio123 import Instance,ROOT
t=Instance(sys.argv[1]);assert t.env=='staging';PUB='--externo' in sys.argv;ok=lambda x:print('·',x,flush=True)
box=lambda s:f'{t.project}-{s}-1';TEST=t.project+'-saida-teste';DESK=t.project+'-contrato-1';NET=t.project+'_contrato';MARK=['--label','forgeia.instancia='+t.name]
KEYS=['chave-DE-TESTE-145/'+secrets.token_hex(12) for _ in range(3)];IMG=json.loads(t.docker('inspect',box('saida')))[0]
folder=ROOT/'.local/share/33/instancias'/t.name/'contrato'   # só esta pasta é vista pela máquina virtual

# 1 · Rede. Só o serviço de saída está fora da rede interna, sem porta publicada e sem privilégio.
S=IMG;N=S['NetworkSettings'];H=S['HostConfig'];assert list(N['Networks'])==[t.project+'_saida'] and not any(N['Ports'].values()) and not H['PortBindings']
assert H['ReadonlyRootfs'] and H['CapDrop']==['ALL'] and 'no-new-privileges:true' in H['SecurityOpt'] and S['Config']['User']=='10001:10001' and H['Memory']==160*2**20
mounted=lambda s:{m['Destination'] for m in json.loads(t.docker('inspect',box(s)))[0]['Mounts']}
for s in ('api','worker','web','db'):
    assert '/run/secrets/saida_master' not in mounted(s) and list(json.loads(t.docker('inspect',box(s)))[0]['NetworkSettings']['Networks'])==[t.project+'_default'],s
assert '/run/secrets/saida_master' in mounted('saida') and '/run/secrets/app' not in mounted('saida')
PY="import socket\nfor h,p in (('1.1.1.1',443),('8.8.8.8',53),('example.com',443),('192.168.5.2',11434),('192.168.5.2',22),('%s',5432)):\n    try:socket.create_connection((h,p),3).close();print('ABERTO',h,p)\n    except OSError:pass\nprint('fim')"
JS="const n=require('net');(async()=>{for(const [h,p] of [['1.1.1.1',443],['8.8.8.8',53],['example.com',443],['192.168.5.2',22]])await new Promise(r=>{const s=n.connect({host:h,port:p,timeout:3000});s.on('connect',()=>{console.log('ABERTO',h,p);s.destroy();r()});s.on('error',()=>r());s.on('timeout',()=>{s.destroy();r()})});console.log('fim')})()"
SH="for a in '1.1.1.1 443' '8.8.8.8 53' 'example.com 443' '192.168.5.2 22'; do nc -w 3 $a </dev/null >/dev/null 2>&1 && echo ABERTO $a; done; echo fim"
db_ip=json.loads(t.docker('inspect',box('db')))[0]['NetworkSettings']['Networks'][t.project+'_default']['IPAddress']
for s,a in (('api',('python','-c',PY%'192.168.5.2')),('worker',('python','-c',PY%'192.168.5.2')),('web',('node','-e',JS)),('db',('sh','-c',SH))):r=t.docker('exec',box(s),*a);assert r=='fim',(s,r)
r=t.docker('exec',box('saida'),'python','-c',f"import socket\ntry:socket.create_connection(('{db_ip}',5432),3);print('ABERTO')\nexcept OSError:print('fechado')");assert r=='fechado',r
ok('api, worker, web e db não alcançam nenhum endereço externo; o serviço de saída não alcança o banco')

# O validador recusa qualquer composição em que outro serviço alcance a rede externa, e a simulação com o serviço.
import copy
from apps.api.environment32 import networks,outbound
good=dict(networks=dict(default=dict(internal=True),saida={}),services=dict(api=dict(networks={'default':None},secrets=['app']),worker={},office66=dict(network_mode='none'),saida=dict(networks=['saida'],secrets=['saida_master','saida_recibo'])));networks(good,'staging')
def denied(fn):
    try:fn()
    except ValueError:return
    raise AssertionError('o validador aceitou')
def broken(change):
    c=copy.deepcopy(good);change(c);denied(lambda:networks(c,'staging'))
for change in (lambda c:c['services']['api'].update(networks=['default','saida']),lambda c:c['services']['worker'].update(network_mode='host'),lambda c:c['services']['api']['secrets'].append('saida_master'),lambda c:c['services']['saida'].update(ports=['1:1']),lambda c:c['services']['saida'].update(networks=['saida','default']),
    lambda c:c['services']['saida']['secrets'].append('app'),lambda c:c['networks']['default'].update(internal=False),lambda c:c['networks'].update(outra={}),lambda c:c['services'].pop('saida')):broken(change)
denied(lambda:networks(good,'simulation'));denied(lambda:outbound(dict(FORGEIA_ENV='simulation',FORGEIA_NETWORK='saida')));denied(lambda:outbound(dict(FORGEIA_ENV='staging',FORGEIA_NETWORK='internal')));ok('Validador: só o serviço de saída entra na rede externa, e a simulação não o aceita')

# 2 · Autoridade de teste, servidor de contrato e uma cópia do serviço de saída que confia nela.
folder.mkdir(parents=True,exist_ok=True);folder.chmod(0o755)
def ssl(*a):subprocess.run(['openssl',*a],check=True,capture_output=True,cwd=folder)
ssl('req','-x509','-newkey','ec','-pkeyopt','ec_paramgen_curve:P-256','-noenc','-days','2','-subj','/CN=autoridade de teste','-keyout','ca.key','-out','ca.pem')
def cert(name,alt):
    ssl('req','-newkey','ec','-pkeyopt','ec_paramgen_curve:P-256','-noenc','-subj','/CN='+name,'-keyout',name+'.key','-out',name+'.csr');(folder/'ext').write_text('subjectAltName='+alt)
    ssl('x509','-req','-in',name+'.csr','-CA','ca.pem','-CAkey','ca.key','-days','2','-extfile','ext','-out',name+'.pem')
cert('bom','DNS:bom.contrato.test,DNS:dentro.contrato.test');ssl('req','-x509','-newkey','ec','-pkeyopt','ec_paramgen_curve:P-256','-noenc','-days','2','-subj','/CN=bom.contrato.test','-addext','subjectAltName=DNS:bom.contrato.test','-keyout','ruim.key','-out','ruim.pem')
shutil.copy('tests/contrato145.py',folder/'servidor.py')
for f in folder.iterdir():f.chmod(0o444)
image=S['Image'];vol=lambda d:next(m['Name'] for m in S['Mounts'] if m['Destination']==d);sec=lambda k:next(m['Source'] for m in S['Mounts'] if m['Destination']=='/run/secrets/'+k)
def cleanup():
    for c in (TEST,DESK):t.docker('rm','-f',c,check=False)
    t.docker('network','rm',NET,check=False);t.docker('start',box('saida'),check=False)
    for f in folder.glob('*'):f.unlink()
    folder.rmdir()
hosts=[('bom','44.190.200.10'),('outro','44.190.200.10'),('dentro','10.0.0.5'),('laco','127.0.0.1'),('elo','169.254.169.254')]
def up(master):
    t.docker('run','-d','--pull','never','--name',TEST,*MARK,'--network',NET,'--read-only','--tmpfs','/tmp:rw,noexec,nosuid,size=16m','--cap-drop','ALL','--security-opt','no-new-privileges:true','--pids-limit','64','--memory','160m','--cpus','0.75','--user','10001:10001',
        *[x for n,ip in hosts for x in ('--add-host',f'{n}.contrato.test:{ip}')],'-e','FORGEIA_ENV=staging','-e','FORGEIA_NETWORK=saida','-e','SSL_CERT_FILE=/contrato/ca.pem','-v',f'{folder}:/contrato:ro','-v',vol('/saida')+':/saida',
        '-v',master+':/run/secrets/saida_master:ro','-v',sec('saida_recibo')+':/run/secrets/saida_recibo:ro',image,'python','-B','saida.py')
def flat(n):return [json.loads(l) for l in t.docker('logs',n).splitlines() if l.startswith('{')]
try:
    # A faixa parece pública para a regra de destino e existe só dentro desta rede da VM.
    t.docker('network','create',*MARK,'--subnet','44.190.200.0/28',NET)
    t.docker('run','-d','--pull','never','--name',DESK,*MARK,'--network',NET,'--ip','44.190.200.10','--read-only','--cap-drop','ALL','--user','10001:10001','--memory','160m','-v',f'{folder}:/contrato:ro','-e','CHAVES='+','.join(hashlib.sha256(k.encode()).hexdigest() for k in KEYS[:2]),image,'python','-B','/contrato/servidor.py')
    t.docker('stop','-t','3',box('saida'))
    up(sec('saida_master'))
    time.sleep(2);both={c:(lambda r:r.stdout+r.stderr)(subprocess.run(['docker','logs',c],capture_output=True,text=True)) for c in (DESK,TEST)};assert all('no ar' in v for v in both.values()),both

    # 3 a 5 · Dentro da API: cadastro, recusas, uso, troca, revogação e emergência.
    if t.sql('select count(*) from people where owner')=='0':t.sql("insert into people(person,name,login,owner) values('Pdonoinstancia','Marta Reis','marta',true)")
    INSIDE=(ROOT/'tests/cofre145_api.py').read_text()
    prep=r=t.python(INSIDE,O=t.sql('select person from people where owner'),K=json.dumps(KEYS));print('\n'.join(l for l in r.splitlines() if not l.startswith('DADOS')));assert 'api OK' in r
    D=json.loads(next(l for l in r.splitlines() if l.startswith('DADOS'))[6:])

    # A mesma operação pela API, com cookie: a resposta nunca traz a chave.
    answers=[]
    def api(op,F=None,**a):
        sid,csrf=D['J'];now=t.post('admin/'+(F or D['A']),dict(area='IA · Conexões',op='list',args={},expected=0),'forgeia_staging_'+t.name+'='+sid,csrf)[1];answers.append(json.dumps(now))
        s,x,_=t.post('admin/'+(F or D['A']),dict(area='IA · Conexões',op=op,args=a,expected=now['version']),'forgeia_staging_'+t.name+'='+sid,csrf);answers.append(json.dumps(x));return s,x
    s,x=api('chave',id=D['con'],valor=KEYS[0],onde='internet',nome='bom.contrato.test',porta='8443',base='/v1');assert s==200,(s,x)
    s,x=api('conferir',id=D['con']);assert s==200 and x['ok'] and 'aceitou a chave' in x['texto'],(s,x)
    s,x=api('chave',id=D['con'],valor=KEYS[1]+' com espaço',onde='internet',nome='bom.contrato.test',porta='8443');assert s==422 and KEYS[1] not in json.dumps(x),(s,x)
    s,x=api('chave',id=D['con'],valor=[KEYS[1]],nome='x');assert s in (409,422) and KEYS[1] not in json.dumps(x),(s,x)
    # Pedido fora do formato: a recusa diz o campo e não repete o valor, nem na resposta nem no registro.
    sid,csrf=D['J']
    for wrong in (dict(area='IA · Conexões',op='chave',args={},expected=0,valor=KEYS[1]),dict(area='IA · Conexões',op='chave',args=KEYS[1],expected=0),dict(area='IA · Conexões',op='chave',args=[KEYS[1]],expected=0)):
        s,x,_=t.post('admin/'+D['A'],wrong,'forgeia_staging_'+t.name+'='+sid,csrf);answers.append(json.dumps(x));assert s==422 and KEYS[1] not in json.dumps(x),(s,x)
    s,x=api('create',provider='Compatível',account='x',teto=[KEYS[1]],expires='2030-01-01',valor=KEYS[1]);assert s==422 and KEYS[1] not in json.dumps(x),(s,x)
    s,x=api('revogar_chave',id=D['con']);assert s==200;s,x=api('conferir',id=D['con']);assert s==409 and 'revogada' in json.dumps(x),(s,x)
    ok('Pela API, com cookie: guardar, conferir, recusar e revogar sem a chave na resposta')

    # 6 · Quem só tem o banco: o valor cifrado não abre com as chaves que a API tem.
    s,x=api('chave',id=D['con'],valor=KEYS[1],onde='internet',nome='bom.contrato.test',porta='8443');assert s==200,(s,x)
    # O mesmo programa, com o dado autenticado correto, roda na API e no serviço de saída: só o segundo abre.
    PROVE="""
import base64,hashlib,hmac,json,os,sys
from pathlib import Path
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
canon=lambda v:json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
got=[p.read_bytes() for p in Path('/run/secrets').iterdir()];cand=[]
for k in got:cand+=[k[:32],hashlib.sha256(k).digest(),hmac.digest(k,b'identidade','sha256')]
W=json.load(sys.stdin);opened=[]
def tries(raw,aad,keys):
    d=base64.b64decode(raw)
    for key in keys:
        if len(key)!=32:continue
        try:return AESGCM(key).decrypt(d[:12],d[12:],aad)
        except InvalidTag:pass
for k in W['keys']:
    if key:=tries(k['wrapped'],canon(['fabrica',k['org'],k['id']]),cand):opened.append(key)
values=sum(tries(s['cipher'],canon(dict(v=1,org=s['org'],escopo=s['scope'],item=s['item'],versao=s['version'],destino=s['destination'])),cand+opened) is not None for s in W['secrets'])
print('abertas',len(opened),values)"""
    W=t.sql("select json_build_object('keys',(select json_agg(k) from vault_keys k where exists(select 1 from vault_secrets s where s.org=k.org and s.key=k.id and s.cipher is not null)),'secrets',(select json_agg(s) from vault_secrets s where cipher is not null))");total=(len(json.loads(W)['keys']),len(json.loads(W)['secrets']))
    shot=lambda c:subprocess.run(['docker','exec','-i',c,'python','-c',PROVE],input=W,text=True,capture_output=True,check=True).stdout.strip();assert shot(box('api'))=='abertas 0 0' and shot(TEST)=='abertas %d %d'%total and total[1]>5,(shot(box('api')),shot(TEST),total)
    ok('Com o banco e todas as chaves da API, nada do cofre abre; com a chave da saída, o mesmo programa abre tudo')

    # 7 · Pico de memória do serviço, já com os conteúdos de 8 MB. Nenhuma morte por falta de memória.
    peak=int(t.docker('exec',TEST,'cat','/sys/fs/cgroup/memory.peak'));dead=json.loads(t.docker('inspect',TEST))[0];assert peak<150*2**20 and not dead['State']['OOMKilled'] and not dead['RestartCount'],peak;ok(f'Pico de memória do serviço: {peak/2**20:.0f} de 160 MB')
    log=t.docker('logs',TEST);rows=flat(TEST);assert any(x.get('status')==200 for x in rows) and all(set(x)<={'situacao','mestra','recibo','destino','status','motivo','enviados','recebidos','ms','pedido','resposta','falha'} for x in rows) and not any('falha' in x for x in rows),[x for x in rows if 'falha' in x]
    seen=t.docker('logs',DESK)
    # Outra instância: o mesmo banco, com outra chave mestra. A conexão pede novo cadastro e volta a funcionar depois dele.
    t.docker('rm','-f',TEST);(folder/'outra_mestra').write_bytes(secrets.token_bytes(32));(folder/'outra_mestra').chmod(0o444);up(str(folder/'outra_mestra'));time.sleep(12)
    s,x=api('conferir',id=D['con']);assert s==409 and 'cadastrada de novo' in json.dumps(x),(s,x);assert next(r for r in json.loads(answers[-2])['records'] if r['id']==D['con'])['credencial']['situacao']=='Credencial precisa ser cadastrada de novo'
    s,x=api('chave',id=D['con'],valor=KEYS[1],onde='internet',nome='bom.contrato.test',porta='8443');assert s==200,(s,x);s,x=api('conferir',id=D['con']);assert s==200 and x['ok'],(s,x);log+=t.docker('logs',TEST);t.docker('rm','-f',TEST);up(sec('saida_master'));time.sleep(12)
    s,x=api('conferir',id=D['con']);assert s==409 and 'cadastrada de novo' in json.dumps(x),(s,x);ok('Cópia aberta com outra chave mestra: a conexão pede novo cadastro e volta a funcionar depois dele')
    # 8 · Serviço parado: a plataforma segue e diz o motivo.
    t.docker('stop','-t','3',TEST);time.sleep(11)
    s,x=api('conferir',id=D['con']);assert s==409 and 'saída' in json.dumps(x,ensure_ascii=False),(s,x)
    sid,csrf=D['J'];s,x,_=t.post('admin/'+D['A'],dict(area='IA · Conexões',op='list',args={},expected=0),'forgeia_staging_'+t.name+'='+sid,csrf);assert s==200 and 'não está no ar' in x['saida'] and 'parado' in json.dumps(x['records'],ensure_ascii=False)
    s,x,_=t.post('status/ver',{},'forgeia_staging_'+t.name+'='+sid,csrf);k=next(i for i in x['servicos'] if i['chave']=='saida');assert k['situacao']=='Indisponível' and x['situacao']=='operacional' and 'sh lab32 up' in k['fazer'],x
    t.docker('start',box('saida'));time.sleep(12);s,x,_=t.post('status/ver',{},'forgeia_staging_'+t.name+'='+sid,csrf);assert next(i for i in x['servicos'] if i['chave']=='saida')['situacao']=='Operacional';ok('Com a saída parada, a plataforma funciona, explica e volta ao normal quando o serviço sobe')
    # O servidor de modelos do Mac, em porta da lista, só pelo laço local dele.
    import socket,http.server
    class Mac(http.server.BaseHTTPRequestHandler):
        def log_message(s,*a):pass
        def do_GET(s):heard.append((s.path,s.headers.get('Authorization'),s.headers.get('Host')));b=b'{"data":[{"id":"modelo-contrato"}]}';s.send_response(200);s.send_header('Content-Length',str(len(b)));s.end_headers();s.wfile.write(b)
    heard=[];port=None
    for p in (8080,8000,11434):
        try:mac=http.server.ThreadingHTTPServer(('127.0.0.1',p),Mac);port=p;break
        except OSError:continue
    assert port,'as três portas do Mac estão em uso';threading.Thread(target=mac.serve_forever,daemon=True).start()
    try:
        s,x=api('chave',id=D['con'],onde='mac',servidor=str(port));assert s==200,(s,x);s,x=api('conferir',id=D['con']);assert s==200 and x['ok'] and heard==[('/v1/models',None,f'localhost:{port}')],(s,x,heard)
    finally:mac.shutdown();mac.server_close()
    s,x=api('conferir',id=D['con']);assert s==200 and not x['ok'] and 'recusou a conexão' in x['texto'],(s,x);ok(f'Servidor de modelos do Mac alcançado em http na porta {port}, sem chave; com ele fechado, a recusa diz o motivo')
    if PUB:
        r=t.python("""
import cofre,destinos,json
D=lambda **k:dict(dict(esquema='https',nome='example.com',porta=443,caminhos=['/'],cabecalho=''),**k)
def go(d,path='/'):
    try:a=cofre.send((dict(op='enviar',chave=None,cifra=None,**cofre.signed('enviar',org='x',destino=d,caminho=path,metodo='GET',cabecalhos={},credencial=None,hash=cofre.hashlib.sha256(b'').hexdigest(),tamanho=0,segundos=20,etiquetas={})),b''));return a.status,len(a.read())
    except cofre.Refused as e:return str(e)
print(json.dumps([go(D()),go(D(),'/outro'),go(D(nome='localtest.me'))]))""");r=json.loads(r);assert r[0][0]==200 and 'fora da lista' in r[1] and ('interna' in r[2] or 'encontrado' in r[2]),r;ok('Rede externa real, sem dado nenhum: '+json.dumps(r,ensure_ascii=False))

    # 9 · Busca pela chave de teste.
    env={**os.environ,'FORGEIA_ENV':'staging','FORGEIA_INSTANCIA':t.name}
    dump=subprocess.run(['docker','exec',box('db'),'pg_dump','-U','postgres','-a','lab'],capture_output=True,check=True).stdout
    places=dict(banco=dump,saida=(log+t.docker('logs',box('saida'))).encode(),respostas='\n'.join(answers).encode(),contrato=seen.encode(),preparo=prep.encode())
    for s in ('api','worker','web','db','migrate'):d=subprocess.run(['docker','logs',box(s)],capture_output=True);places['registro '+s]=d.stdout+d.stderr
    p=subprocess.run(['python3','-B','recovery38.py','backup'],env=env,capture_output=True,cwd=ROOT);assert p.returncode==0,p.stdout+p.stderr;ref=json.loads(p.stdout.splitlines()[-1])['ref']
    code=f"import recovery38 as r;m,d=r.verified('{ref}');import sys;sys.stdout.buffer.write(d+repr(m).encode())"
    copy=subprocess.run(['python3','-B','-c',code],env=env,capture_output=True,cwd=ROOT);assert copy.returncode==0,copy.stderr;places['cópia']=copy.stdout
    # O arquivo da cópia é comprimido por tabela: restaura o texto para procurar.
    text=subprocess.run(['docker','exec','-i',box('db'),'pg_restore','-f','-'],input=copy.stdout[:copy.stdout.rfind(b"{'env'")],capture_output=True);assert text.returncode==0,text.stderr;places['cópia em texto']=text.stdout
    places['arquivos da api']=subprocess.run(['docker','exec',box('api'),'sh','-c','cat /tmp/* 2>/dev/null; true'],capture_output=True).stdout
    import base64
    for name,data in places.items():
        for k in KEYS:
            for form in (k.encode(),k.split('/')[1].encode(),base64.b64encode(k.encode())[:24],k.encode().hex().encode()):assert form not in data,(name,'traz a chave de teste')
    assert b'vault_secrets' in places['cópia em texto'];master=Path(sec('saida_master')).read_bytes()
    for form in (master,master.hex().encode(),base64.b64encode(master)):assert form not in places['banco'] and form not in places['cópia em texto']
    ok('Chave de teste não encontrada em: '+', '.join(places));ok('A cópia '+ref+' leva o valor cifrado e não leva a chave mestra')
    print('cofre145 OK')
finally:cleanup()
