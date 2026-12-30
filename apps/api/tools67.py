"""Serviço sem rede da etapa 67. Linters e execução isolada recebem o texto como arquivo, nunca como comando do serviço.

Protocolo: uma linha JSON {"tool": ..., "source": ...} por conexão no socket /tools/service.sock; resposta em uma linha JSON.
Cada pedido usa diretório temporário próprio, ambiente limpo, limites por processo e grupo encerrado no fim.
"""
import ctypes,json,os,re,resource,shlex,signal,socketserver,struct,subprocess,tempfile,time
from pathlib import Path

PATH='/tools/service.sock'
OUT=8000
PWSH='/opt/pwsh/pwsh'
BASE_ENV={'PATH':'/usr/local/bin:/usr/bin:/bin','LANG':'C.UTF-8','LC_ALL':'C.UTF-8',
          'DOTNET_SYSTEM_GLOBALIZATION_INVARIANT':'1','POWERSHELL_TELEMETRY_OPTOUT':'1',
          'DOTNET_CLI_TELEMETRY_OPTOUT':'1','PSModulePath':'/opt/psmodules'}
GIT_ALLOWED={'status','log','diff','add','commit','branch','switch','checkout','show','rev-parse','push','tag','mv','restore'}
SSH_HOST='laboratorio-efemero'


def limits(cpu,memory,fsize=1<<20):
    # RLIMIT_NPROC conta processos do UID em todo o kernel da VM; a contenção de processos é o pids_limit do contêiner.
    def apply():
        resource.setrlimit(resource.RLIMIT_CPU,(cpu,cpu))
        # CoreCLR (PowerShell) cria mapeamento duplo maior que 1 MiB; o tmpfs de /tmp limita a escrita.
        if fsize:resource.setrlimit(resource.RLIMIT_FSIZE,(fsize,fsize))
        resource.setrlimit(resource.RLIMIT_NOFILE,(256,256))
        resource.setrlimit(resource.RLIMIT_CORE,(0,0))
        if memory:resource.setrlimit(resource.RLIMIT_AS,(memory,memory))
    return apply


def run(cmd,cwd,seconds=5,data=None,env=None,memory=512<<20,fsize=1<<20,limit=OUT):
    """Executa com sessão própria; no tempo esgotado mata o grupo inteiro."""
    start=time.monotonic()
    p=subprocess.Popen(cmd,cwd=cwd,env=dict(BASE_ENV,HOME=str(cwd),TMPDIR=str(cwd),**(env or {})),
        stdin=subprocess.PIPE if data is not None else subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
        start_new_session=True,preexec_fn=limits(seconds+1,memory,fsize),close_fds=True)
    try:
        out,err=p.communicate(data.encode() if data is not None else None,timeout=seconds)
        code=p.returncode
    except subprocess.TimeoutExpired:
        os.killpg(p.pid,signal.SIGKILL)
        out,err=p.communicate()
        code=124
    try:os.killpg(p.pid,signal.SIGKILL)
    except ProcessLookupError:pass
    return dict(exit=code,stdout=out.decode(errors='replace')[:limit],stderr=err.decode(errors='replace')[:OUT],
                seconds=round(time.monotonic()-start,3))


def finding(rule,level,line,message):
    return dict(rule=str(rule),level=str(level).lower(),line=int(line or 0),message=str(message)[:300])


def html(src,d):
    (d/'page.html').write_text(src)
    r=run(['tidy','-q','-e','--show-warnings','yes','--gnu-emacs','yes','page.html'],d)
    found=[]
    for x in r['stderr'].splitlines():
        m=re.match(r'page\.html:(\d+):\d+: (Error|Warning|Info): (.*)',x)
        if m:found.append(finding('tidy',m[2],m[1],m[3]))
    fmt=run(['tidy','-q','-i','--tidy-mark','no','--show-warnings','no','--wrap','100','page.html'],d)
    return dict(linter='HTML Tidy',findings=found,ok=r['exit']<2,formatted=fmt['stdout'] or src)


def css(src,d):
    import tinycss2
    rules=tinycss2.parse_stylesheet(src,skip_comments=True,skip_whitespace=True)
    found,out=[],[]
    for r in rules:
        if r.type=='error':
            found.append(finding('css-parse','error',r.source_line,r.message));continue
        if r.type=='at-rule':
            out.append('@'+r.at_keyword+tinycss2.serialize(r.prelude).rstrip()+';');continue
        decls=tinycss2.parse_declaration_list(r.content or [],skip_comments=True,skip_whitespace=True)
        body=[]
        for x in decls:
            if x.type=='error':found.append(finding('css-declaration','error',x.source_line,x.message))
            elif x.type=='declaration':body.append(f'  {x.lower_name}: {tinycss2.serialize(x.value).strip()}'+(' !important' if x.important else '')+';')
        if not body:found.append(finding('css-empty','warning',r.source_line,'Bloco sem declarações'))
        out.append(tinycss2.serialize(r.prelude).strip()+' {\n'+'\n'.join(body)+'\n}')
    if not rules:found.append(finding('css-empty','error',1,'Folha vazia'))
    return dict(linter='tinycss2 '+tinycss2.VERSION,findings=found,ok=not any(f['level']=='error' for f in found),formatted='\n\n'.join(out))


def markdown(src,d):
    (d/'doc.md').write_text(src if src.endswith('\n') else src+'\n')
    r=run(['mdl','-j','-r','~MD013','doc.md'],d,seconds=10)
    found=[]
    try:
        for x in json.loads(r['stdout'] or '[]'):found.append(finding(x.get('rule'),'warning',x.get('line'),x.get('description')))
    except ValueError:found.append(finding('mdl','error',0,r['stderr'] or 'saída inesperada'))
    return dict(linter='markdownlint (mdl)',findings=found,ok=r['exit']==0 and not found,
                formatted='\n'.join(x.rstrip() for x in src.splitlines())+'\n')


def yaml(src,d):
    (d/'doc.yaml').write_text(src if src.endswith('\n') else src+'\n')
    conf='{extends: default, rules: {document-start: disable, line-length: {max: 160}}}'
    r=run(['yamllint','-f','parsable','-d',conf,'doc.yaml'],d,seconds=10)
    found=[]
    for x in r['stdout'].splitlines():
        m=re.match(r'doc\.yaml:(\d+):\d+: \[(error|warning)\] (.*)',x)
        if m:found.append(finding('yamllint',m[2],m[1],m[3]))
    import yaml as Y
    try:data=json.loads(json.dumps(Y.safe_load(src),default=str))
    except Y.YAMLError:data=None
    return dict(linter='yamllint',findings=found,ok=not any(f['level']=='error' for f in found),formatted=src,data=data)


def equipe(src,d):
    """Arquivo de equipe: só dado simples. Devolve o conteúdo e a linha de cada campo. Âncora, apelido, etiqueta e chave repetida param antes de montar qualquer coisa."""
    import yaml as Y
    stop=lambda mark,text:dict(data=None,linhas={},comentarios=0,erro=dict(linha=(mark.line+1) if mark else 1,texto=text))
    try:
        spans=[]
        for t in Y.scan(src,Loader=Y.SafeLoader):
            if isinstance(t,(Y.AnchorToken,Y.AliasToken)):return stop(t.start_mark,'âncora e apelido não são aceitos')
            if isinstance(t,(Y.TagToken,Y.DirectiveToken)):return stop(t.start_mark,'etiqueta e diretiva não são aceitas')
            if isinstance(t,Y.ScalarToken):spans.append((t.start_mark.index,t.end_mark.index))
        node=Y.compose(src,Loader=Y.SafeLoader)
    except Y.YAMLError as e:return stop(getattr(e,'problem_mark',None) or getattr(e,'context_mark',None),'o texto não é um YAML válido')
    except RecursionError:return stop(None,'há níveis demais')
    lines={};count=0;bad=[]
    def walk(n,path,line):
        nonlocal count
        count+=1;lines['/'.join(path)]=line
        if len(path)>12 or count>5000:bad.append((n.start_mark,'há níveis ou campos demais'));return None
        if isinstance(n,Y.MappingNode):
            out={}
            for k,v in n.value:
                if not isinstance(k,Y.ScalarNode) or k.value=='<<':bad.append((k.start_mark,'o nome do campo precisa ser um texto simples'));continue
                if k.value in out:bad.append((k.start_mark,f'o campo {k.value} está repetido'));continue
                out[k.value]=walk(v,[*path,k.value],k.start_mark.line+1)
            return out
        if isinstance(n,Y.SequenceNode):return [walk(v,[*path,str(i)],v.start_mark.line+1) for i,v in enumerate(n.value)]
        kind=n.tag.rsplit(':',1)[1]
        # Texto que só parece outra coisa, como uma data, continua texto.
        try:return {'null':lambda:None,'bool':lambda:n.value.lower() in ('true','yes','on'),'int':lambda:int(n.value),'float':lambda:float(n.value)}.get(kind,lambda:n.value)()
        except ValueError:return n.value
    data=walk(node,[],1) if node else None
    if bad:return stop(*bad[0])
    bare=list(src)
    for a,b in spans:bare[a:b]=['x' if c not in '\n' else c for c in bare[a:b]]
    return dict(data=data,linhas=lines,comentarios=len(re.findall(r'(?m)(?:^|\s)#.*$',''.join(bare))),erro=None)


def sql(src,d):
    (d/'query.sql').write_text(src.strip()+'\n')
    r=run(['sqlfluff','lint','--dialect','sqlite','--format','json','--disable-progress-bar','--nocolor','query.sql'],d,seconds=30,memory=0)
    found=[]
    try:
        for f in json.loads(r['stdout'] or '[]'):
            for v in f.get('violations',[]):
                code=v.get('code','')
                found.append(finding(code,'error' if code.startswith(('PRS','TMP')) else 'warning',v.get('start_line_no') or v.get('line_no'),v.get('description')))
    except ValueError:found.append(finding('sqlfluff','error',0,r['stderr'][-300:] or 'saída inesperada'))
    fmt=run(['sqlfluff','format','--dialect','sqlite','--disable-progress-bar','--nocolor','-'],d,data=src.strip()+'\n',seconds=30,memory=0)
    return dict(linter='SQLFluff (sqlite)',findings=found,ok=not any(f['level']=='error' for f in found),
                formatted=fmt['stdout'].strip() or src.strip())


def dockerfile(src,d):
    r=run(['hadolint','--no-color','-f','json','-'],d,data=src,seconds=15,memory=0)
    found=[]
    try:
        for x in json.loads(r['stdout'] or '[]'):found.append(finding(x.get('code'),x.get('level'),x.get('line'),x.get('message')))
    except ValueError:found.append(finding('hadolint','error',0,r['stderr'][-300:] or 'saída inesperada'))
    return dict(linter='hadolint',findings=found,ok=r['exit'] in (0,1) and not any(f['level']=='error' for f in found),formatted=src)


def shell(src,d,dialect):
    r=run(['shellcheck','-f','json1','-s',dialect,'-'],d,data=src,seconds=10)
    found=[]
    try:
        for x in json.loads(r['stdout'] or '{}').get('comments',[]):found.append(finding('SC%d'%x['code'],x['level'],x['line'],x['message']))
    except ValueError:found.append(finding('shellcheck','error',0,r['stderr'][-300:]))
    ok=not any(f['level']=='error' for f in found)
    result=dict(linter='ShellCheck',findings=found,ok=ok,formatted=src)
    if ok:
        (d/'script').write_text(src)
        result['run']=run(['bash','--noprofile','--norc','script'] if dialect=='bash' else ['sh','script'],d)
    return result


def powershell(src,d):
    (d/'script.ps1').write_text(src)
    cmd=('$r=Invoke-ScriptAnalyzer -Path ./script.ps1 -Severity Error,Warning,ParseError;'
         '@($r|ForEach-Object{[pscustomobject]@{RuleName=$_.RuleName;Severity=[string]$_.Severity;Line=$_.Line;Message=$_.Message}})|ConvertTo-Json -Compress -AsArray')
    r=run([PWSH,'-NoLogo','-NoProfile','-NonInteractive','-Command',cmd],d,seconds=60,memory=0,fsize=0)
    found=[]
    try:
        for x in json.loads(r['stdout'] or '[]'):found.append(finding(x['RuleName'],x['Severity'],x['Line'],x['Message']))
    except ValueError:found.append(finding('PSScriptAnalyzer','error',0,(r['stderr'] or r['stdout'])[-300:] or 'sem saída'))
    ok=r['exit']==0 and not any(f['level'] in ('error','parseerror') for f in found)
    result=dict(linter='PSScriptAnalyzer 1.25.0',findings=found,ok=ok,formatted=src)
    if ok:result['run']=run([PWSH,'-NoLogo','-NoProfile','-NonInteractive','-File','./script.ps1'],d,seconds=20,memory=0,fsize=0)
    return result


def git(src,d):
    """Somente repositório descartável em /tmp e remoto bare local 'lab'."""
    env={'GIT_CONFIG_NOSYSTEM':'1','GIT_CONFIG_GLOBAL':'/dev/null','GIT_TERMINAL_PROMPT':'0','GIT_ALLOW_PROTOCOL':'file',
         'GIT_AUTHOR_NAME':'Lab','GIT_AUTHOR_EMAIL':'lab@forgeia.invalid','GIT_COMMITTER_NAME':'Lab','GIT_COMMITTER_EMAIL':'lab@forgeia.invalid'}
    repo,bare=d/'repo',d/'bare.git'
    for c in (['git','init','-q','-b','main','repo'],['git','init','-q','--bare','bare.git']):run(c,d,env=env)
    (repo/'LEIA-ME.md').write_text('# Repositório descartável\n')
    for c in (['git','add','LEIA-ME.md'],['git','commit','-qm','inicial'],['git','remote','add','lab',str(bare)]):run(c,repo,env=env)
    steps,found=[],[]
    for n,line in enumerate([x for x in src.splitlines() if x.strip()][:12],1):
        try:args=shlex.split(line)
        except ValueError:found.append(finding('git-parse','error',n,'Aspas desbalanceadas'));break
        if args[:1]==['write']:
            # write ARQUIVO TEXTO: cria arquivo dentro do repositório descartável.
            name=args[1] if len(args)>2 else ''
            if not re.fullmatch(r'[\w.-]{1,40}',name):found.append(finding('git-path','error',n,'Nome de arquivo inválido'));break
            (repo/name).write_text(' '.join(args[2:])+'\n');steps.append(dict(line=line,exit=0,stdout=''));continue
        if len(args)<2 or args[0]!='git' or args[1] not in GIT_ALLOWED:
            found.append(finding('git-command','error',n,'Subcomando fora da lista: '+' '.join(args[:2])));break
        if any(a.startswith(('-c','--exec-path','--git-dir','--work-tree','-C','--upload-pack','--receive-pack','--config','--namespace'))
               or '://' in a or a.startswith(('/','~','..')) or '..' in a.split('/') or a.startswith('ext::') for a in args[2:]):
            found.append(finding('git-option','error',n,'Opção, caminho ou destino não autorizado'));break
        if args[1]=='push' and (len(args)<3 or args[2]!='lab'):
            found.append(finding('git-remote','error',n,'Push somente para o bare descartável lab'));break
        r=run(args,repo,env=env,seconds=8)
        steps.append(dict(line=line,exit=r['exit'],stdout=(r['stdout']+r['stderr'])[:1500]))
        if r['exit']:found.append(finding('git-exit','error',n,'Comando terminou com código %d'%r['exit']));break
    heads=run(['git','for-each-ref','--format=%(refname:short) %(objectname:short)'],bare,env=env)['stdout'].split('\n')
    return dict(linter='git '+run(['git','--version'],d)['stdout'].split()[-1],findings=found,ok=not found,
                formatted=src,steps=steps,bare=[x for x in heads if x])


def ssh(src,d):
    """Host efêmero no próprio contêiner sem rede: chaves novas por pedido, host conhecido fixado, tudo apagado no fim."""
    try:args=shlex.split(src.strip())
    except ValueError:args=[]
    if len(args)<3 or args[0]!='ssh' or args[1]!=SSH_HOST or args[2].startswith('-'):
        return dict(linter='OpenSSH',ok=False,formatted=src,findings=[finding('ssh-form','error',1,'Use: ssh '+SSH_HOST+' COMANDO, sem opções')])
    remote=' '.join(shlex.quote(a) for a in args[2:])
    check=shell(remote,d,'sh')
    if not check['ok']:return dict(check,linter='OpenSSH + ShellCheck',run=None)
    keys=d/'k';keys.mkdir(mode=0o700)
    for name in ('host','client'):run(['ssh-keygen','-q','-t','ed25519','-N','','-C','efemera','-f',str(keys/name)],d)
    (keys/'authorized_keys').write_text((keys/'client.pub').read_text())
    port=20000+int.from_bytes(os.urandom(2),'big')%20000
    (keys/'known_hosts').write_text(f'[127.0.0.1]:{port} '+' '.join((keys/'host.pub').read_text().split()[:2])+'\n')
    (keys/'sshd_config').write_text(f'''ListenAddress 127.0.0.1:{port}
HostKey {keys}/host
AuthorizedKeysFile {keys}/authorized_keys
PidFile {keys}/sshd.pid
PasswordAuthentication no
KbdInteractiveAuthentication no
UsePAM no
StrictModes no
PermitTTY no
AllowTcpForwarding no
AllowStreamLocalForwarding no
AllowAgentForwarding no
X11Forwarding no
PermitTunnel no
PermitUserEnvironment no
MaxSessions 1
LogLevel ERROR
''')
    sshd=subprocess.Popen(['/usr/sbin/sshd','-D','-e','-f',str(keys/'sshd_config')],cwd=d,env=dict(BASE_ENV,HOME=str(d)),
        stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,start_new_session=True)
    try:
        import socket
        for _ in range(50):
            with socket.socket() as s:
                if s.connect_ex(('127.0.0.1',port))==0:break
            time.sleep(.1)
        fp=run(['ssh-keygen','-l','-f',str(keys/'host.pub')],d)['stdout'].split()[1]
        r=run(['ssh','-F','none','-i',str(keys/'client'),'-o','IdentitiesOnly=yes','-o','IdentityAgent=none','-o','BatchMode=yes',
               '-o','StrictHostKeyChecking=yes','-o','UserKnownHostsFile='+str(keys/'known_hosts'),'-o','ConnectTimeout=3',
               '-o','LogLevel=ERROR','-p',str(port),'lab@127.0.0.1',remote],d,seconds=10)
    finally:
        os.killpg(sshd.pid,signal.SIGKILL);sshd.wait()
        for f in keys.iterdir():f.unlink()
        keys.rmdir()
    return dict(linter='OpenSSH + ShellCheck',findings=check['findings'],ok=r['exit']==0,formatted=src,run=r,
                host_key=fp,ephemeral_removed=not keys.exists())


def versions(d):
    v=lambda c:(run(c,d,seconds=30,memory=0)['stdout'] or '').strip().splitlines()[:1]
    return dict(ok=True,versions={'tidy':v(['tidy','-v']),'shellcheck':v(['sh','-c','shellcheck --version | sed -n 2p']),
        'yamllint':v(['yamllint','--version']),'sqlfluff':v(['sqlfluff','--version']),'mdl':v(['mdl','--version']),
        'hadolint':v(['hadolint','--version']),'git':v(['git','--version']),'openssh':v(['sh','-c','ssh -V 2>&1']),
        'pwsh':(run([PWSH,'-NoProfile','-Version'],d,seconds=30,memory=0,fsize=0)['stdout'] or '').strip().splitlines()[:1]})


# Etapa 68 · kit de Programação: TDD em repositório descartável e testes de navegador sem rede.
def tdd(src,d):
    """source: JSON {files:{nome.py: texto}, test: modulo_de_teste, message}. Commit real e unittest isolado."""
    import xml.etree.ElementTree as ET
    spec=json.loads(src)
    files=spec.get('files') or {}
    if not files or len(files)>8 or not all(re.fullmatch(r'[a-z_][a-z0-9_]{0,30}\.py',n) and isinstance(t,str) and len(t)<20000 for n,t in files.items()):
        return dict(ok=False,findings=[finding('tdd-files','error',0,'Arquivos inválidos')],formatted='')
    test=spec.get('test','')
    if test+'.py' not in files:return dict(ok=False,findings=[finding('tdd-test','error',0,'Módulo de teste ausente')],formatted='')
    env={'GIT_CONFIG_NOSYSTEM':'1','GIT_CONFIG_GLOBAL':'/dev/null','GIT_AUTHOR_NAME':'Téo (persona)','GIT_AUTHOR_EMAIL':'teo@forgeia.invalid',
         'GIT_COMMITTER_NAME':'Téo (persona)','GIT_COMMITTER_EMAIL':'teo@forgeia.invalid','GIT_AUTHOR_DATE':'2026-12-23T00:00:00-03:00',
         'GIT_COMMITTER_DATE':'2026-12-23T00:00:00-03:00'}
    repo=d/'repo';repo.mkdir()
    run(['git','init','-q','-b','main'],repo,env=env)
    for n,t in files.items():(repo/n).write_text(t)
    run(['git','add','.'],repo,env=env)
    run(['git','commit','-qm',str(spec.get('message','tdd'))[:72]],repo,env=env)
    sha=run(['git','rev-parse','HEAD'],repo,env=env)['stdout'].strip()
    # -E e -s ignoram ambiente e site do usuário; -m mantém o diretório do repositório no sys.path (-I o removeria).
    r=run(['/usr/bin/python3','-E','-s','-B','-m','unittest','-v',test],repo,seconds=20)
    cases=[]
    for line in r['stderr'].splitlines():
        m=re.match(r'(test\w+) \(([\w.]+)\)(?:\n.*)? \.\.\. (ok|FAIL|ERROR|skipped.*)$',line)
        if m:cases.append(dict(name=m[1],status={'ok':'passou','FAIL':'falhou','ERROR':'falhou'}.get(m[3],'pulado')))
    suite=ET.Element('testsuite',name=test,tests=str(len(cases)),failures=str(sum(x['status']=='falhou' for x in cases)))
    for x in cases:
        tc=ET.SubElement(suite,'testcase',name=x['name'],classname=test)
        if x['status']=='falhou':ET.SubElement(tc,'failure',message='falhou no runner isolado')
    junit=ET.tostring(suite,encoding='unicode')
    return dict(linter='unittest (Python '+run(['/usr/bin/python3','-V'],d)['stdout'].split()[-1]+')',ok=r['exit']==0 and bool(cases),
                findings=[finding(x['name'],'error',0,'falhou') for x in cases if x['status']=='falhou'],formatted='',sha=sha,
                cases=cases,junit=junit,run=dict(r,stderr=r['stderr'][-3000:]))


def webtest(src,d):
    """source: JSON {html, steps}. Chromium do Debian com Playwright, rede bloqueada pelo contêiner e por rota."""
    spec=json.loads(src)
    if not isinstance(spec.get('html'),str) or not isinstance(spec.get('steps'),list) or len(spec['steps'])>20:
        return dict(ok=False,findings=[finding('webtest','error',0,'Página ou passos inválidos')],formatted='')
    r=run(['node','/srv/webtest68.mjs'],d,data=json.dumps(spec),seconds=45,memory=0,fsize=0,
          env={'NODE_PATH':'/opt/webtest/node_modules'},limit=3_000_000)  # captura PNG em base64
    try:out=json.loads(r['stdout'].strip().splitlines()[-1])
    except (ValueError,IndexError):out=dict(passed=False,steps=[],error=r['stderr'][-400:])
    return dict(linter='Playwright 1.56.1 + Chromium (Debian)',ok=bool(out.get('passed')),formatted='',
                findings=[finding('webtest','error',0,out.get('error',''))] if out.get('error') else [],
                steps=out.get('steps',[]),screenshot=out.get('screenshot'),browser=out.get('browser'),blocked=out.get('blocked',0))


def react(src,d):
    """source: JSON {op, tipo, arquivos}. Projeto React ou React Native verificado sem rede; os pacotes são os travados na imagem."""
    spec=json.loads(src);files=spec.get('arquivos') or {}
    if spec.get('op')!='versoes' and not (spec.get('tipo') in ('React','React Native') and files and all(re.fullmatch(r'(?:[\w-][\w.-]*/){0,6}[\w-][\w.-]*',k) and isinstance(v,str) for k,v in files.items())):raise ValueError('projeto inválido')
    r=run(['node','/srv/react136.mjs'],d,data=json.dumps(spec),seconds=250,memory=0,fsize=0,limit=6_000_000)
    return dict(json.loads(r['stdout'].strip().splitlines()[-1]),ok=True,findings=[],formatted='')


# Código escrito por um agente ou por uma ferramenta da casa. O kernel nega o que ele não pode, sem depender de filtro de texto.
LIBC=ctypes.CDLL(None,use_errno=True)
def cerca(folder,seconds,memory=0):
    """Depois do fork e antes do programa: só lê o sistema, só escreve na pasta dele, sem rede, sem outro processo e sem sinal para os vizinhos."""
    libc=LIBC;arm=os.uname().machine=='aarch64';pid=os.getpid()
    limits(seconds+1,0,1<<20)();resource.setrlimit(resource.RLIMIT_NOFILE,(64,64))
    def must(r):
        if r<0:raise OSError(ctypes.get_errno(),'isolamento indisponível')
        return r
    call=lambda *a:must(libc.syscall(*[ctypes.c_long(i) if isinstance(i,int) else i for i in a]));must(libc.prctl(38,1,0,0,0))   # sem ganhar privilégio
    # Landlock: tudo o que mexe em arquivo é negado, menos o que está liberado aqui.
    TUDO,LE=(1<<15)-1,(1<<0)|(1<<2)|(1<<3);attr=ctypes.create_string_buffer(struct.pack('<Q',TUDO));rules=call(444,attr,8,0)
    for path,may in ((p,LE) for p in ('/usr','/lib','/lib64','/bin','/etc/ld.so.cache','/etc/ssl','/proc/self','/dev/null','/dev/urandom')):
        if os.path.exists(path):
            fd=os.open(path,os.O_PATH);file=not os.path.isdir(path);call(445,rules,1,ctypes.create_string_buffer(struct.pack('<Qi',may&~(1<<3) if file else may,fd)),0);os.close(fd)
    fd=os.open(folder,os.O_PATH);call(445,rules,1,ctypes.create_string_buffer(struct.pack('<Qi',TUDO&~(1<<0)&~(1<<6)&~(1<<9)&~(1<<10)&~(1<<11),fd)),0);os.close(fd);call(446,rules,0);os.close(rules)
    # Seccomp: sem soquete, sem processo novo, sem ler outro processo; sinal só para si mesmo.
    nr=dict(socket=198,socketpair=199,kill=129,tkill=130,tgkill=131,clone=220,clone3=435,ptrace=117,pidfd=434,pvm=270,pvmw=271,uring=425) if arm else dict(socket=41,socketpair=53,kill=62,tkill=200,tgkill=234,clone=56,clone3=435,ptrace=101,pidfd=434,pvm=310,pvmw=311,uring=425,fork=57,vfork=58)
    LD,JEQ,JSET,RET=0x20,0x15,0x45,0x06;NO,NOSYS,OK,MATA=0x50000|1,0x50000|38,0x7fff0000,0x80000000;prog=[(LD,0,0,4),(JEQ,1,0,0xC00000B7 if arm else 0xC000003E),(RET,0,0,MATA),(LD,0,0,0)]
    for k,n in nr.items():
        if k in ('kill','tgkill'):prog+=[(JEQ,0,5,n),(LD,0,0,16),(JEQ,0,1,pid),(RET,0,0,OK),(RET,0,0,NO),(LD,0,0,0)]
        elif k=='clone':prog+=[(JEQ,0,5,n),(LD,0,0,16),(JSET,0,1,0x10000),(RET,0,0,OK),(RET,0,0,NO),(LD,0,0,0)]   # linha de execução sim, processo não
        else:prog+=[(JEQ,0,1,n),(RET,0,0,NOSYS if k=='clone3' else NO)]
    if not arm:prog.insert(4,(0x35,0,1,0x40000000));prog.insert(5,(RET,0,0,NO))
    prog.append((RET,0,0,OK));raw=ctypes.create_string_buffer(b''.join(struct.pack('<HBBI',*i) for i in prog));fprog=ctypes.create_string_buffer(struct.pack('<HxxxxxxQ',len(prog),ctypes.addressof(raw)));must(libc.prctl(22,2,ctypes.cast(fprog,ctypes.c_void_p),0,0))
    if memory:resource.setrlimit(resource.RLIMIT_AS,(memory,memory))   # por último: o que veio antes ainda usa a memória do serviço
def codigo(src,d):
    """source: JSON {linguagem, codigo, entrada, segundos}. A entrada chega pelo arquivo padrão de entrada. Saída grande é cortada pelo sistema, não pela memória."""
    spec=json.loads(src);lang=spec.get('linguagem');text=spec.get('codigo');seconds=spec.get('segundos',5)
    if lang not in ('python','javascript') or not isinstance(text,str) or not text.strip() or type(seconds) is not int or not 1<=seconds<=20:raise ValueError('pedido inválido')
    work=d/'area';work.mkdir();name='codigo.py' if lang=='python' else 'codigo.js';(work/name).write_text(text)
    cmd=['/usr/bin/python3','-I','-B',name] if lang=='python' else ['node','--max-old-space-size=128','--v8-pool-size=1',name];start=time.monotonic()
    with open(d/'entrada','w+') as i,open(d/'saida','wb') as o,open(d/'erro','wb') as e:
        i.write(json.dumps(spec.get('entrada'),ensure_ascii=False));i.flush();i.seek(0)
        p=subprocess.Popen(cmd,cwd=work,env=dict(BASE_ENV,HOME=str(work),TMPDIR=str(work),UV_THREADPOOL_SIZE='1'),stdin=i,stdout=o,stderr=e,start_new_session=True,preexec_fn=lambda:cerca(str(work),seconds,256<<20 if lang=='python' else 0),close_fds=True)
        try:code=p.wait(seconds)
        except subprocess.TimeoutExpired:code=124
        finally:
            try:os.killpg(p.pid,signal.SIGKILL)
            except ProcessLookupError:pass
            p.wait()
    out,err=(d/'saida').read_bytes(),(d/'erro').read_bytes();big=max(len(out),len(err))>=1<<20
    why='tempo' if code in (124,-signal.SIGXCPU) else 'saida' if big or code==-signal.SIGXFSZ else 'erro' if code else ''
    return dict(ok=not why,motivo=why,exit=code,stdout=out[:60000].decode(errors='replace'),cortado=len(out)>60000,stderr=err[-3000:].decode(errors='replace'),seconds=round(time.monotonic()-start,3),findings=[],formatted='')


TOOLS={'react':react,'codigo':codigo,'HTML5':html,'CSS':css,'Markdown':markdown,'YAML':yaml,'Equipe':equipe,'Compose':yaml,'SQL':sql,'Dockerfile':dockerfile,
       'tdd':tdd,'webtest':webtest,'shell':lambda s,d:shell(s,d,'sh'),'bash':lambda s,d:shell(s,d,'bash'),'PowerShell':powershell,'Git':git,'SSH':ssh}


class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        try:
            req=json.loads(self.rfile.readline(260000))
            tool,src=req.get('tool'),req.get('source','')
            with tempfile.TemporaryDirectory(dir='/tmp') as folder:
                d=Path(folder)
                if tool=='versions':out=versions(d)
                else:
                    if tool not in TOOLS or not isinstance(src,str) or len(src)>(120000 if tool=='react' else 60000 if tool in ('tdd','webtest','Equipe','codigo') else 16000):raise ValueError('pedido inválido')
                    out=TOOLS[tool](src,d)
            out['cleaned']=not Path(folder).exists()
        except Exception as e:  # o chamador recebe apenas a classe do erro
            out=dict(ok=False,error=type(e).__name__,findings=[finding('serviço','error',0,type(e).__name__)])
        self.wfile.write(json.dumps(out,ensure_ascii=False).encode()+b'\n')


class Server(socketserver.ThreadingUnixStreamServer):
    daemon_threads=True


if __name__=='__main__':
    Path(PATH).unlink(missing_ok=True)
    os.umask(0o077)  # API e serviço usam o mesmo UID 10001
    with Server(PATH,Handler) as server:
        server.serve_forever()
