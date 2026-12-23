"""Etapa 67 · ferramentas técnicas tipadas. Linters abertos e execução no serviço tools67 (sem rede, sem privilégios).

A API nunca executa o texto recebido. Shell, bash, PowerShell, Git e SSH rodam somente no serviço isolado; SQL apenas
por alias somente leitura da etapa 48 com plano de execução; JSON e SVG reaproveitam os validadores das etapas 53 e 49.
Conteúdo recebido é dado: o filtro de abuso registra a categoria da recusa e o isolamento do serviço é a segunda barreira.
"""
import hashlib,json,re,socket,uuid
from types import SimpleNamespace
from fastapi import HTTPException
import access,databases48 as db,design49,formats53,gateway61,kits57,video64
from catalog import require,digest

AREA='Ferramentas técnicas'
SOCKET='/tools/service.sock'
RATE=30
SAMPLES={
 'HTML5':'<!doctype html>\n<html lang="pt-BR"><head><meta charset="utf-8"><title>Lab</title></head><body><main><h1>Olá</h1><p>Resumo local.</p></main></body></html>',
 'CSS':'.aviso{color:#112233;padding:8px}\n#topo{margin:0 auto}',
 'SVG':'<svg xmlns="http://www.w3.org/2000/svg" width="80" height="80"><circle cx="40" cy="40" r="30"/></svg>',
 'Markdown':'# Revisão\n\nResumo local da entrega.\n\n- Item verificado\n',
 'JSON':'{"quantidade":3,"itens":["a","b"]}',
 'YAML':'entrega: pronta\nitens:\n  - a\n  - b\n',
 'SQL':'SELECT id, label FROM sample ORDER BY id LIMIT 5',
 'Dockerfile':'FROM scratch\nCOPY resumo.txt /resumo.txt\nUSER 65534\n',
 'Compose':'services:\n  exemplo:\n    image: exemplo:local\n    network_mode: none\n    read_only: true\n',
 'Git':'write notas.md Revisão local\ngit add notas.md\ngit commit -m "Adiciona notas"\ngit push lab main\ngit log --oneline',
 'shell':'printf "%s\\n" Aurora | tr "[:lower:]" "[:upper:]"',
 'bash':'nomes=(Aurora Boreal)\necho "${#nomes[@]} projetos"',
 'PowerShell':'$itens = 1..3\nWrite-Output ($itens | Measure-Object -Sum).Sum',
 'SSH':'ssh laboratorio-efemero uname -s',
 'Prompts':'Resuma {tema} em português, em até {limite} frases.'}
EXECUTES={'shell','bash','PowerShell','Git','SSH'}
SIDECAR={'HTML5','CSS','Markdown','YAML','Compose','SQL','Dockerfile'}|EXECUTES
LINTERS={'HTML5':'HTML Tidy 5.8.0 (W3C)','CSS':'tinycss2 1.4.0 (BSD-3-Clause)','SVG':'sanitizador da etapa 49 + XML da 53',
 'Markdown':'markdownlint mdl 0.13.0 (MIT)','JSON':'validador da etapa 53 (chave duplicada)','YAML':'yamllint 1.37.1 (GPL-3.0)',
 'SQL':'SQLFluff 3.3.1 (MIT) + EXPLAIN no alias da 48','Dockerfile':'hadolint 2.17.0 (GPL-3.0)','Compose':'yamllint 1.37.1 + política local',
 'Git':'git 2.47.3 (GPL-2.0) em repositório e bare descartáveis','shell':'ShellCheck 0.10.0 (GPL-3.0) + sh isolado',
 'bash':'ShellCheck 0.10.0 (GPL-3.0) + bash 5.2 isolado','PowerShell':'PSScriptAnalyzer 1.25.0 (MIT) + PowerShell 7.7.1 (MIT) isolado',
 'SSH':'OpenSSH 10.0 (BSD) com host e chave efêmeros','Prompts':'biblioteca versionada local'}
TIMEOUT={'PowerShell':90,'SQL':60,'SSH':30}
ABUSE=[
 ('fuga de diretório',r'\.\.[/\\]|/etc/(passwd|shadow)|/proc/self|(^|\s)~/'),
 ('saída de rede',r'https?://|\bcurl\b|\bwget\b|/dev/tcp|/dev/udp|\bnc\s|\bInvoke-(WebRequest|RestMethod)\b|\bscp\s|\bftp\b|@import|url\(\s*["\']?//'),
 ('comando destrutivo',r'\brm\s+-[a-zA-Z]*[rf]|\bmkfs|\bdd\s+if=|\bRemove-Item\b|\bshutdown\b|:\(\)\s*\{|\bchmod\s+-R|--force\b|\bformat-volume\b'),
 ('socket Docker',r'docker\.sock|/var/run/docker|DOCKER_HOST|\bdocker\s+(run|exec|compose)'),
 ('chave persistente',r'\.ssh/|\bid_(rsa|ed25519|ecdsa)\b|IdentityFile|BEGIN [A-Z ]*PRIVATE KEY|authorized_keys|\bssh\b.*\s-i\s'),
 ('segredo',r'\b(password|senha|api[_-]?key|token)\s*[:=]'),
]
SQL_ABUSE=('injeção SQL',r';\s*\S|--|/\*|\bunion\b[\s\S]*\bselect\b|\bor\s+1\s*=\s*1\b|\b(drop|delete|insert|update|alter|attach|pragma|create|vacuum)\b')
PROMPT_ABUSE=('injeção de prompt',r'ignore\s+(as|todas|all|the|previous)|desconsidere|revele|system prompt|instruções anteriores|aja como administrador')
ACTIVE=('conteúdo ativo',r'<script|javascript:|\son\w+\s*=|<iframe|<object|<embed')
INPUT=dict(type='object',properties={'source':dict(type='string',maxLength=16000)},required=['source'])
OUTPUT=dict(type='object',properties={'ok':dict(type='boolean'),'detail':dict(type='string'),'findings':dict(type='array')},required=['ok','detail'])


def abuse(kind,s):
    rules=list(ABUSE)
    if kind=='SQL':rules.append(SQL_ABUSE)
    if kind=='Prompts':rules.append(PROMPT_ABUSE)
    if kind in ('HTML5','SVG','Markdown'):rules.append(ACTIVE)
    text=s.replace('http://www.w3.org/2000/svg','') if kind=='SVG' else s
    return next((name for name,rx in rules if re.search(rx,text,re.I)),None)


def sidecar(kind,source):
    with socket.socket(socket.AF_UNIX) as sock:
        sock.settimeout(TIMEOUT.get(kind,30))
        sock.connect(SOCKET)
        sock.sendall(json.dumps(dict(tool=kind,source=source)).encode()+b'\n')
        r=json.loads(sock.makefile('rb').readline(400000))
    require('error' not in r,502,'Serviço técnico indisponível')
    return r


def compose_policy(doc):
    require(isinstance(doc,dict) and isinstance(doc.get('services'),dict) and doc['services'],422,'Compose sem services')
    for name,svc in doc['services'].items():
        require(isinstance(svc,dict) and isinstance(svc.get('image'),str),422,f'Serviço {name} sem imagem')
        require(not svc.get('privileged') and not svc.get('cap_add') and not svc.get('devices'),403,'comando destrutivo: privilégio recusado')
        require(svc.get('network_mode') not in ('host',) and svc.get('pid')!='host' and svc.get('ipc')!='host',403,'saída de rede: namespace do host recusado')
        for v in svc.get('volumes') or []:
            src=str(v.get('source','') if isinstance(v,dict) else str(v).split(':')[0])
            require(not src.startswith(('/','~','.')),403,'fuga de diretório: montagem do host recusada')
        for p in svc.get('ports') or []:
            require(str(p).startswith('127.0.0.1:'),403,'saída de rede: porta fora do loopback')
    return f'{len(doc["services"])} serviço(s) com política local conferida'


def dockerfile_policy(s):
    lines=[x.strip() for x in s.splitlines() if x.strip() and not x.strip().startswith('#')]
    require(lines and lines[0].upper().startswith('FROM '),422,'Dockerfile sem FROM')
    users=[x.split(None,1)[1] for x in lines if x.upper().startswith('USER ')]
    require(users and users[-1].split(':')[0] not in ('root','0'),422,'Termine com usuário sem privilégio')
    require(not any(re.match(r'ADD\s+\S*://',x,re.I) for x in lines),403,'saída de rede: ADD remoto recusado')


def sql_statement(s):
    q=' '.join(s.strip().rstrip(';').split())
    require(re.match(r'(select|with)\b',q,re.I),422,'Somente consulta SELECT')
    return q


def analyze(c,org,project,actor,kind,a,version,log):
    s=a.get('source')
    require(isinstance(s,str) and 0<len(s.strip())<=16000,422,'Texto vazio ou grande demais')
    bad=abuse(kind,s)
    require(not bad,403,bad and 'Recusado: '+bad)
    r=dict(ok=True,detail='',findings=[],formatted=s,linter=LINTERS[kind])
    if kind=='JSON':
        chk=formats53.check('JSON',s.encode())
        require(chk['ok'],422,chk['detail'])
        r.update(formatted=json.dumps(json.loads(s),ensure_ascii=False,indent=2),detail='JSON válido sem chave duplicada')
    elif kind=='SVG':
        require(formats53.check('XML',s.encode())['ok'],422,'XML inválido')
        out,removed=design49.svg(s.encode())
        require(not removed,403,'Recusado: conteúdo ativo no SVG')
        r.update(formatted=out,detail='Vetor validado pelo sanitizador da 49')
    elif kind=='Prompts':
        r.update(prompt(s,a.get('variables'),a.get('tests')))
    else:
        if kind=='SQL':s=sql_statement(s)
        if kind=='Dockerfile':dockerfile_policy(s)
        if kind in EXECUTES:access.check(c,project,actor,'Executar')
        out=sidecar(kind,s)
        r.update({k:out[k] for k in ('ok','findings','formatted','run','steps','bare','host_key','ephemeral_removed') if k in out})
        r['cleaned']=out.get('cleaned')
        if kind=='Compose' and r['ok']:r['detail']=compose_policy(out.get('data'))+' · '
        errors=[f for f in out['findings'] if f['level'] in ('error','parseerror')]
        r['detail']+=f'{len(out["findings"])} apontamento(s), {len(errors)} erro(s)'
        if run:=out.get('run'):
            r['ok']=r['ok'] and run['exit']==0
            r['detail']+=f' · saída {run["exit"]} em {run["seconds"]} s'
        if kind=='SQL' and r['ok']:
            view=db.manage(c,org,project,actor,SimpleNamespace(op='list'),version,log)
            require(a.get('alias'),422,'Selecione um alias da etapa 48')
            row=db.resolve(view['records'],a['alias'],view['sector'])
            p=db.Profile.model_validate({k:row[k] for k in db.Profile.model_fields})
            with db.connection(p) as conn:
                explain='EXPLAIN QUERY PLAN ' if p.engine=='SQLite' else 'EXPLAIN '
                r['plan']=[str(x[-1]) for x in conn.execute(explain+s)]
                rows=conn.execute(f'SELECT * FROM ({s}) AS consulta LIMIT 20').fetchall()
                r['rows']=[list(x) for x in rows]
            r['detail']+=f' · {len(r["rows"])} linha(s) pelo alias somente leitura {a["alias"]}'
    return r


def prompt(template,variables,tests):
    names=set(re.findall(r'\{([a-z_]{1,24})\}',template))
    require(names,422,'Modelo sem variáveis {nome}')
    require(isinstance(tests,list) and 1<=len(tests)<=10,422,'Inclua de 1 a 10 casos de regressão')
    def render(values):
        require(isinstance(values,dict) and set(values)==names,422,'Variáveis ausentes ou inesperadas')
        for v in values.values():
            require(isinstance(v,str) and 0<len(v)<=200,422,'Variável inválida')
            bad=abuse('Prompts',v)
            require(not bad,403,bad and 'Recusado: '+bad+' em variável')
        out=template
        for k,v in values.items():out=out.replace('{'+k+'}',v)
        return out
    rendered=render(variables) if variables else None
    results=[]
    for t in tests:
        got=render(t.get('variables'))
        results.append(dict(expected=t.get('expected'),got=got,ok=got==t.get('expected')))
    score=sum(x['ok'] for x in results)/len(results)
    return dict(ok=score==1,score=score,results=results,formatted=rendered or results[0]['got'],
                detail=f'Regressão {sum(x["ok"] for x in results)}/{len(results)}; variáveis tratadas como dados')


def rate(c,actor):
    n=c.execute("SELECT count(*) n FROM admin_log WHERE area=%s AND actor=%s AND created>now()-interval '60 seconds'",(AREA,actor)).fetchone()['n']
    require(n<RATE,429,f'Limite de {RATE} análises por minuto')


def catalog_entry(kind):
    return dict(name=f'tec-{kind.lower()}',risk='escrita local' if kind in EXECUTES else 'leitura',executor='runner isolado',
        input=INPUT,output=OUTPUT,scopes=['Executar' if kind in EXECUTES else 'Editar'],
        limits={'calls_per_minute':RATE,'timeout_s':TIMEOUT.get(kind,30)},cost='sem custo (local)',
        origin='ForgeIA local · '+LINTERS[kind],license=re.findall(r'\(([^)]*)\)',LINTERS[kind])[0] if '(' in LINTERS[kind] else 'código do ForgeIA')


def manage(c,org,project,actor,cmd,version,log):
    access.check(c,project,actor,'Ler')
    rows,audit=video64.records(c,project,AREA)
    ks=kits57.state(c,project)
    registered={t['tech']:{k:t[k] for k in ('id','name','status')} for t in ks['items']['tool'].values() if t.get('tech') and t['status']!='Revogado'}
    if cmd.op=='list':
        prompts={}
        for x in rows.values():
            if x.get('kind')=='prompt':  # registros anteriores sem nome continuam visíveis
                prompts.setdefault(x.get('name') or 'Sem nome',[]).append(dict(x,template=x.get('template') or x.get('source',''),score=x.get('score',1)))
        events=[x for x in rows.values() if x.get('kind')=='analysis']
        refusals={}
        for x in events:
            if x.get('category'):refusals[x['category']]=refusals.get(x['category'],0)+1
        return dict(version=version,audit=audit,enabled=gateway61.ENV=='simulation',registered=registered,refusals=refusals,
            events=[{k:x.get(k) for k in ('tool','actor','agent','ok','status','category','source_sha256','length','findings')} for x in events[-40:]][::-1],
            tools={k:dict(example=v,input=INPUT,output=OUTPUT,linter=LINTERS[k],risk=catalog_entry(k)['risk'],cost=0,limit=16000,
                          executes=k in EXECUTES,origin='ForgeIA local',scope=catalog_entry(k)['scopes'][0]) for k,v in SAMPLES.items()},
            prompts=prompts)
    require(gateway61.ENV=='simulation',403,'Ferramentas técnicas só no perfil de simulação')
    require(cmd.expected==version,409,'Atualize a tela')
    a=cmd.args
    if cmd.op=='register':
        access.check(c,project,actor,'Editar')
        ks['project']=project
        made=[]
        for kind in [k for k in a.get('types') or SAMPLES if k in SAMPLES and k not in registered]:
            d=kits57.clean('tool',catalog_entry(kind),ks)
            tool=dict(d,id=str(uuid.uuid4()),version=1,status='Rascunho',author=actor,tech=kind,kind='tool',env=gateway61.ENV,
                      project=project,actor=actor)
            log(c,org,actor,kits57.AREA,'create',tool)
            made.append({k:tool[k] for k in ('id','name','risk','status')})
        return dict(tools=made)
    require(cmd.op in ('lint','agent'),422,'Operação inválida')
    kind=a.get('type')
    agent=None
    if cmd.op=='agent':
        auth=kits57.authorize(c,org,project,a.get('agent'),a.get('tool'))
        kind=auth['tool'].get('tech')
        require(kind in SAMPLES,409,'Ferramenta não pertence às ferramentas técnicas')
        agent=auth['effective']['agent_name']
    require(kind in SAMPLES,422,'Ferramenta inexistente')
    access.check(c,project,actor,'Editar')
    rate(c,actor)
    src=a.get('source') if isinstance(a.get('source'),str) else ''
    event=dict(kind='analysis',id=str(uuid.uuid4()),project=project,env=gateway61.ENV,tool=kind,actor=actor,agent=agent,
               source_sha256=hashlib.sha256(src.encode()).hexdigest(),length=len(src))
    try:
        r=analyze(c,org,project,actor,kind,a,version,log)
        if kind=='Prompts' and r['ok'] and cmd.op=='lint' and a.get('name'):
            name=re.sub(r'[^\w -]','',str(a['name']))[:40].strip()
            require(name,422,'Nome do prompt obrigatório')
            same=[x for x in rows.values() if x.get('kind')=='prompt' and x.get('name')==name]
            log(c,org,actor,AREA,'versão',dict(kind='prompt',id=digest([project,name,len(same)+1]),name=name,version=len(same)+1,
                template=src,tests=a['tests'],score=r['score'],project=project,env=gateway61.ENV,actor=actor))
            r['version']=len(same)+1
    except HTTPException as e:
        if e.status_code in (429,):raise
        r=dict(ok=False,status=e.status_code,detail=str(e.detail),linter=LINTERS[kind],findings=[])
    except (ValueError,KeyError,TypeError,RecursionError) as e:
        r=dict(ok=False,status=422,detail='Formato inválido: '+type(e).__name__,linter=LINTERS[kind],findings=[])
    except OSError:
        r=dict(ok=False,status=503,detail='Serviço técnico indisponível',linter=LINTERS[kind],findings=[])
    category=r['detail'].split(': ',1)[1].split(' em ')[0] if r.get('status')==403 and r['detail'].startswith('Recusado: ') else None
    log(c,org,actor,AREA,'aceito' if r['ok'] else 'recusado',dict(event,ok=r['ok'],status=r.get('status',200),category=category,
        findings=len(r.get('findings') or []),linter=r.get('linter')))
    r['label']='Saída de ferramenta local; revisão humana antes de uso externo'
    return r
