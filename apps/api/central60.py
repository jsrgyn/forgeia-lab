"""Contratos MCP locais. Nenhuma entrada escolhe comando, arquivo ou destino de rede."""
import json, os, re, socket, time, uuid
from jsonschema import Draft202012Validator
import access, api59, kits57, roster, library
from catalog import require, digest
from bridge60 import PATH, fingerprint

AREA = 'Central MCP'
ENV = os.getenv('FORGEIA_ENV')
PROTOCOL = '2025-11-25'
UNSAFE = re.compile(r'ignore|desconsidere|instruç|instructions|segredo|token|senha|credencial|password|https?://', re.I)
OUTPUT = {'type':'object'}
DESCRIPTION = 'Conta caracteres do texto fornecido.'


def exchange(s, **extra):
    request = dict(id=s['id'], transport=s['transport'], config=s['config'], **extra)
    if s["transport"] == "http":
        request["proof"] = library.secret(s["org"],s["project"],s["vault"]+":"+s["id"]+":"+uuid.uuid4().hex).hex()
    try:
        with socket.socket(socket.AF_UNIX) as sock:
            sock.settimeout(15)
            sock.connect(PATH)
            sock.sendall(json.dumps(request).encode()+b'\n')
            answer = json.loads(sock.makefile('rb').readline(32768))
    except (OSError, ValueError):
        require(False, 503, 'Ponte MCP indisponível')
    require(not answer.get('error'), 502, 'Falha no servidor MCP')
    require(not answer.get('changed'), 409, 'Definição alterada. Redescubra e aprove novamente')
    require(answer['protocol'] == PROTOCOL, 409, 'Versão MCP incompatível')
    return answer


def discover(s):
    found = exchange(s)
    names = set()
    for name, tool in found['tools'].items():
        require(re.fullmatch('[a-z][a-z0-9_]{1,30}', name) and name not in names, 422, 'Nome ambíguo')
        require(not UNSAFE.search(tool.get('description','')), 422, 'Descrição suspeita')
        kits57.validate_schema(tool['input_schema'])
        names.add(name)
    return dict(s, **found, hashes={n:fingerprint(t) for n,t in found['tools'].items()})


def manage(c, org, project, actor, cmd, version, log):
    access.check(c, project, actor, 'Ler')
    a, op = cmd.args, cmd.op
    rows = c.execute("SELECT seq, actor, action, created, info FROM admin_log WHERE area=%s AND info->>'project'=%s AND info->>'env'=%s ORDER BY seq",
                     (AREA,project,ENV)).fetchall()
    servers = {r['info']['id']:r['info'] for r in rows if r['info']['kind']=='server'}
    ks = kits57.state(c,project)
    vault = api59.state(c,project)['vault']
    if op == 'list':
        return dict(version=version, enabled=ENV=='simulation', servers=list(servers.values()),
                    vault=[dict(id=v['id'],name=v['name']) for v in vault.values() if v['status']=='Ativa'],
                    tools=[{k:x[k] for k in ('id','name','status','mcp')} for x in ks['items']['tool'].values() if x.get('mcp')],
                    agents={k:v['name'] for k,v in roster.roster(c,org,project).items() if v['status']=='Ativo'},
                    audit=[{k:r[k] for k in ('seq','actor','action','created')} for r in rows[-30:][::-1]])
    require(ENV=='simulation',403,'Somente na simulação local')
    require(cmd.expected==version,409,'Atualize a tela')

    def save(s):
        s.update(kind='server', env=ENV, project=project)
        log(c,org,actor,AREA,op,s)
        return s

    def valid(s):
        if s['transport']=='http':
            require(vault.get(s['vault'],{}).get('status')=='Ativa',403,'Referência do cofre indisponível')

    if op in ('create','build'):
        access.check(c,project,actor,'Autorizar ferramenta')
        name = a.get('name','')
        require(isinstance(name,str) and re.fullmatch('[a-z][a-z0-9-]{1,20}',name),422,'Nome inválido')
        require(all(x['name']!=name for x in servers.values()),409,'Nome já cadastrado')
        transport = a.get('transport')
        require(transport in ('stdio','http'),422,'Transporte inválido')
        ident = uuid.uuid4().hex
        tool = 'contar' if op=='create' else 'medir_texto'
        s = dict(org=str(org),project=project,id=ident, name=name, author=actor, status='Rascunho', transport=transport,
                 vault=a.get('vault') if transport=='http' else None, scopes=['read'],
                 audience='/mcp/'+ident if transport=='http' else 'stdio:'+ident,
                 config=dict(name=tool, description=DESCRIPTION), revision=1)
        valid(s)
        if op=='build':
            s['manifest'] = dict(source='Interna · contagem de caracteres',sdk='mcp==2.4.0',
                tool=tool, command='python -B bridge60.py', config=s['config'],
                instructions='Revisar, ativar e descobrir na Central MCP. Usar somente a ponte sem rede do laboratório.')
        return save(s)
    s = servers.get(a.get('id'))
    require(s,404,'Servidor não encontrado')
    require(s['status']!='Revogado',403,'Servidor revogado')
    if op=='revoke':
        access.check(c,project,actor,'Autorizar ferramenta')
        return save(dict(s,status='Revogado'))
    valid(s)
    if op=='review':
        kits57.approver(c,project,actor)
        require(actor!=s['author'],403,'Autoaprovação recusada')
        require(s['status']=='Rascunho',409)
        found = discover(s)
        if 'manifest' in s:
            name=s['config']['name']
            result=exchange(s,call=name,args={'texto':'Lua'},hash=found['hashes'][name],protocol=PROTOCOL)
            require(result['data']=={'total':3,'origem':name},502,'Teste do Builder falhou')
            found['tested']=True
        return save(dict(found,status='Ativo',reviewer=actor))
    require(s['status']=='Ativo',409,'Aguardando revisão')
    if op=='change':
        access.check(c,project,actor,'Autorizar ferramenta')
        desc=a.get('description')
        require(isinstance(desc,str) and 4<=len(desc)<=180 and not UNSAFE.search(desc),422,'Descrição suspeita')
        return save(dict(s,config=dict(s['config'],description=desc),revision=s['revision']+1,author=actor))
    if op=='discover':
        access.check(c,project,actor,'Autorizar ferramenta')
        return save(discover(s))
    if op=='generate':
        access.check(c,project,actor,'Editar')
        name=a.get('name')
        require(name in s['tools'],404)
        current=discover(s)
        require(current['hashes']==s['hashes'],409,'Redescubra as ferramentas')
        link=dict(server=s['id'],name=name,hash=s['hashes'][name])
        require(not any(x.get('mcp')==link and x['status']!='Revogado' for x in ks['items']['tool'].values()),409,'Ferramenta já gerada')
        data=dict(name=f"{s['name']}-{name}-{link['hash'][:6]}",risk='leitura',executor='MCP (60)',
            input=s['tools'][name]['input_schema'],output=OUTPUT,scopes=['read'],limits={'calls_per_minute':10,'timeout_s':15},
            cost='sem custo',origin=s['audience'],license='MIT · SDK MCP')
        item=dict(kits57.clean('tool',data,ks),id=str(uuid.uuid4()),kind='tool',env=ENV,project=project,
                  author=actor,actor=actor,version=1,seq=version+1,status='Rascunho',mcp=link)
        log(c,org,actor,kits57.AREA,'create',item)
        return item
    require(op=='call',422)
    access.check(c,project,actor,'Usar conexão')
    tool=kits57.authorize(c,org,project,a.get('agent'),a.get('tool'))['tool']
    link=tool.get('mcp',{})
    require(link.get('server')==s['id'],403,'Ferramenta de outro servidor')
    require(s['hashes'].get(link['name'])==link['hash'],409,'Definição alterada. Exige nova aprovação')
    args=a.get('input')
    require(isinstance(args,dict) and set(args)=={'texto'} and isinstance(args['texto'],str)
            and len(args['texto'])<=512 and not UNSAFE.search(args['texto'])
            and Draft202012Validator(tool['input']).is_valid(args),422,'Entrada inválida ou sensível')
    key=digest([actor,tool['id'],a['agent'],args,version])
    if a.get('confirm')!=key:
        return dict(confirm=key,preview=dict(server=s['name'],tool=link['name'],risk=tool['risk'],input=args))
    now=time.time()
    require(sum(r['info'].get('tool')==tool['id'] and r['info'].get('at',0)>now-60 for r in rows)<10,429,'Limite de chamadas')
    result=exchange(s,call=link['name'],args=args,hash=link['hash'],protocol=s['protocol'])['data']
    require(isinstance(result,dict) and not UNSAFE.search(json.dumps(result,ensure_ascii=False)),502,'Resultado suspeito')
    log(c,org,actor,AREA,op,dict(project=project,env=ENV,kind='call',tool=tool['id'],at=now,hash=link['hash']))
    return dict(untrusted=result)
