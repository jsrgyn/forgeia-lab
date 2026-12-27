"""Local design workflow. Vendor adapters are request contracts or file exchange. Nothing is published."""
import base64,hashlib,os,re,struct
import xml.etree.ElementTree as ET
from datetime import datetime,timezone
from uuid import uuid4
from catalog import require,digest
import access,backlog,roster
import ambiente

AREA='Design e UX'
ENV=os.getenv('FORGEIA_ENV')
STAGES=['Briefing','Jornada','Wireframe','Mockup','Protótipo','Revisão de usabilidade','Aprovação','Entrega para desenvolvimento']
PROFILES={
    'Designer':dict(stages=['Wireframe','Mockup','Protótipo'],limits='Sem publicação externa'),
    'Pesquisa UX':dict(stages=['Briefing','Jornada','Revisão de usabilidade'],limits='Participantes fictícios ou consentidos'),
    'UI':dict(stages=['Mockup','Protótipo'],limits='Somente tokens e ativos importados'),
    'Acessibilidade':dict(stages=['Revisão de usabilidade'],limits='Revisão automática não substitui pessoas')}
# Levels: contrato local, intercâmbio por arquivo, link ou plugin oficial. None was verified against a real account.
ADAPTERS={
    'Figma':dict(level='Contrato local',source='https://developers.figma.com/docs/rest-api/',
        requests=['GET /v1/files/{file_key}','GET /v1/images/{file_key}?ids={ids}&format=svg'],
        auth='OAuth 2 ou token pessoal com escopo de leitura de arquivos',
        limit='Variáveis locais (GET /v1/files/{file_key}/variables/local) dependem do plano Enterprise. Sem escrita.'),
    'Canva':dict(level='Contrato local',source='https://www.canva.dev/docs/connect/',
        requests=['GET /rest/v1/designs','POST /rest/v1/exports'],
        auth='OAuth 2 com PKCE em integração registrada na Canva',
        limit='Integrações públicas exigem revisão da Canva. Exportação assíncrona. Sem escrita.'),
    'Sketch':dict(level='Intercâmbio por arquivo',source='https://www.sketch.com/docs/',requests=[],
        auth='Nenhuma',limit='Importar somente SVG ou PNG exportados e tokens JSON. Arquivo .sketch não processado.'),
    'Framer':dict(level='Link ou plugin oficial',source='https://www.framer.com/developers/',requests=[],
        auth='Nenhuma',limit='API de servidor não verificada nesta etapa. Registrar link e importar exportações.'),
    'Lunacy':dict(level='Intercâmbio por arquivo',source='https://icons8.com/lunacy',requests=[],
        auth='Nenhuma',limit='Sem API pública identificada. Importar SVG ou PNG exportados.'),
    'Mockups':dict(level='Intercâmbio por arquivo',source='https://www.w3.org/TR/SVG2/',requests=[],
        auth='Nenhuma',limit='Imagens autorizadas de geradores de mockup, com licença declarada.')}
LICENSES=('Própria','Licenciada','Domínio público')
SVG='{http://www.w3.org/2000/svg}'
ELEMENTS={'svg','g','path','rect','circle','ellipse','line','polyline','polygon','title','desc','defs','linearGradient','stop','text','tspan'}
ATTRS={'viewBox','width','height','d','x','y','x1','x2','y1','y2','cx','cy','r','rx','ry','points','fill','stroke',
       'stroke-width','opacity','transform','offset','stop-color','font-size','text-anchor','id','role','aria-label'}
BREAKPOINTS=(320,390,768,1024,1280)
CRITERIA={'1.1.1':'Conteúdo não textual','1.4.3':'Contraste mínimo','1.4.10':'Refluxo','2.4.7':'Foco visível',
          '2.5.8':'Tamanho mínimo do alvo','3.3.1':'Identificação de erro'}


def now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def text(d,key,limit=300,optional=False):
    value=d.get(key,'')
    require(type(value) is str and len(value)<=limit and (optional or value.strip()),422,'Campo inválido: '+key)
    return value.strip()


def tokens(data):
    """W3C Design Tokens Community Group format: leaves carry $value and $type."""
    found={}
    def walk(node,path):
        require(type(node) is dict and len(found)<=200 and len(path)<=4,422,'Tokens inválidos')
        if '$value' in node:
            kind=node.get('$type')
            value=node['$value']
            if kind=='color':
                require(type(value) is str and re.fullmatch('#[0-9a-fA-F]{6}',value),422,'Cor inválida')
            elif kind=='dimension':
                if type(value) is dict:value=f"{value.get('value')}{value.get('unit')}"
                require(type(value) is str and re.fullmatch(r'\d{1,3}(\.\d{1,2})?(px|rem)',value),422,'Dimensão inválida')
            elif kind in ('fontFamily','fontWeight','number'):
                require(type(value) in (str,int,float) and len(str(value))<=60,422)
            else:
                require(False,422,'Tipo de token não suportado')
            found['.'.join(path)]=dict(type=kind,value=value)
            return
        for k,v in node.items():
            if k.startswith('$'):continue
            require(re.fullmatch('[A-Za-z0-9_-]{1,32}',k),422,'Nome de token inválido')
            walk(v,path+[k])
    walk(data,[])
    require(found,422,'Nenhum token')
    return found


def svg(raw,limite=32768):
    require(len(raw)<=limite,413)
    source=raw.decode('utf-8')
    require(not re.search('<!(DOCTYPE|ENTITY)',source,re.I),422,'DTD ou entidade recusada')
    root=ET.fromstring(source)
    require(root.tag==SVG+'svg',422,'Raiz SVG ausente')
    removed=0
    def clean(node):
        nonlocal removed
        for child in list(node):
            if child.tag[len(SVG):] not in ELEMENTS or not child.tag.startswith(SVG):
                node.remove(child);removed+=1
            else:clean(child)
        for k in list(node.attrib):
            v=node.attrib[k]
            if k not in ATTRS or re.search(r'url\s*\((?!#)|javascript:|data:',v,re.I):
                del node.attrib[k];removed+=1
    clean(root)
    ET.register_namespace('','http://www.w3.org/2000/svg')
    return ET.tostring(root,encoding='unicode'),removed


def png(raw):
    require(len(raw)<=65536,413)
    require(raw[:8]==b'\x89PNG\r\n\x1a\n' and raw[12:16]==b'IHDR',422,'PNG inválido')
    width,height=struct.unpack('>II',raw[16:24])
    require(0<width<=4096 and 0<height<=4096,422)
    return width,height


def luminance(color):
    def channel(v):
        v=int(v,16)/255
        return v/12.92 if v<=0.04045 else ((v+0.055)/1.055)**2.4
    r,g,b=(channel(color[i:i+2]) for i in (1,3,5))
    return 0.2126*r+0.7152*g+0.0722*b


def contrast(a,b):
    x,y=sorted((luminance(a),luminance(b)),reverse=True)
    return round((x+0.05)/(y+0.05),2)


def px(value):
    number=float(re.match(r'[\d.]+',str(value)).group())
    return number*16 if str(value).endswith('rem') else number


def automatic(d):
    """Heuristic checks over the declared prototype. It is not a usability test with people."""
    t=d['tokens']
    def get(name):return t.get(name,{}).get('value')
    fg,bg=get('color.text'),get('color.background')
    ratio=contrast(fg,bg) if fg and bg else 0
    images=[a for a in d['assets'].values() if a[-1]['kind'] in ('svg','png')]
    states={s['state']:s for s in d['screens']}
    checks={
        '1.1.1':bool(images) and all(a[-1]['alt'] for a in images),
        '1.4.3':ratio>=4.5,
        '1.4.10':320 in d['responsive'].get('breakpoints',[]),
        '2.4.7':bool(get('color.focus')) and contrast(get('color.focus'),bg or '#ffffff')>=3,
        '2.5.8':bool(get('size.target')) and px(get('size.target'))>=24,
        '3.3.1':bool(states.get('erro',{}).get('message')) and bool(states.get('vazio',{}).get('message'))}
    return dict(kind='Revisão automática',ratio=ratio,checks={k:dict(name=CRITERIA[k],ok=v) for k,v in checks.items()},
                passed=all(checks.values()),at=now())


def figma(body):
    """Projection of a GET /v1/files/{file_key} response into frame names and sizes."""
    frames=[]
    for page in body['document']['children']:
        for node in page.get('children',[]):
            if node['type']=='FRAME':
                box=node['absoluteBoundingBox']
                frames.append(dict(name=node['name'],width=box['width'],height=box['height']))
    return dict(name=body['name'],version=body['version'],modified=body['lastModified'],frames=frames)


def canva(body):
    """Projection of GET /rest/v1/designs items. Export is only described, never sent."""
    return [dict(id=x['id'],title=x.get('title',''),view=x['urls']['view_url'],
                 export=dict(method='POST',path='/rest/v1/exports',body=dict(design_id=x['id'],format=dict(type='png'))))
            for x in body['items']]


def fixture(name):
    if name=='Figma':
        return dict(name='Cadastro fictício',version='2',lastModified='2026-12-01T10:00:00Z',document=dict(children=[
            dict(type='CANVAS',name='Página',children=[dict(type='FRAME',name=n,absoluteBoundingBox=dict(x=0,y=0,width=w,height=800))
                for n,w in (('principal',390),('vazio',390),('erro',390))])]))
    if name=='Canva':
        return dict(items=[dict(id='DAF000lab',title='Peça fictícia',urls=dict(edit_url='https://example.invalid/e',view_url='https://example.invalid/v'))])
    return None


def designs(c,project):
    rows={}
    for x in c.execute('SELECT info FROM admin_log WHERE area=%s ORDER BY seq',(AREA,)):
        d=x['info']
        if d.get('env')==ENV and d.get('project')==project:rows[d['id']]=d
    return rows


def at(d,stage):
    return STAGES.index(d['stage'])>=STAGES.index(stage)


def change(d,actor,event):
    d['version']+=1
    d['history'].append(dict(version=d['version'],actor=actor,event=event,at=now()))
    if d.get('approval') or at(d,'Revisão de usabilidade'):
        d.update(approval=None,review=None,usability=None,handoff=None,stage='Protótipo' if d['prototype'] else d['stage'])


def manage(c,org,project,actor,cmd,version,log):
    ambiente.gate(AREA)
    access.check(c,project,actor,'Ler')
    role=access.jobs(project)[actor]
    rows=designs(c,project)
    if cmd.op=='list':
        team=[dict(id=r['id'],name=r['label'],function=r['function'],status=r['status'])
              for r in roster.roster(c,org,project).values() if r['function'] in PROFILES]
        return dict(version=version,role=role,self=actor,stages=STAGES,profiles=PROFILES,adapters=ADAPTERS,criteria=CRITERIA,
            licenses=LICENSES,breakpoints=BREAKPOINTS,team=team,records=list(rows.values()),
            audit=c.execute('SELECT seq,actor,action,created FROM admin_log WHERE area=%s ORDER BY seq DESC LIMIT 30',(AREA,)).fetchall())
    require(cmd.expected==version,409,'Atualize o módulo')
    access.check(c,project,actor,'Editar')
    op,a=cmd.op,cmd.args
    if op=='contract':
        name=a.get('adapter')
        require(name in ADAPTERS,422)
        body=fixture(name)
        info=dict(adapter=name,**ADAPTERS[name],status='Integração externa não verificada')
        if name=='Figma':info['projection']=figma(body)
        elif name=='Canva':info['projection']=canva(body)
        return info
    if op=='create':
        require(role=='Autoria',403,'Briefing pela autoria')
        demand=text(a,'demand',12,True)
        require(not demand or demand in backlog.history(c),422,'Demanda inexistente')
        d=dict(id=str(uuid4()),env=ENV,project=project,author=actor,stage='Briefing',version=1,demand=demand,
            briefing={k:text(a,k) for k in ('title','goal','audience','constraints')},journey=[],screens=[],tokens={},
            assets={},responsive={},prototype=False,review=None,usability=None,approval=None,handoff=None,
            history=[dict(version=1,actor=actor,event='Briefing',at=now())])
        log(c,org,actor,AREA,op,d)
        return dict(id=d['id'])
    d=rows.get(a.get('id'))
    require(d,404)
    authoring=op in ('journey','wireframe','tokens','asset','responsive','prototype','review')
    if authoring:
        require(actor==d['author'],403,'Somente a autoria altera o design')
    if op=='journey':
        steps=a.get('steps')
        require(type(steps) is list and 3<=len(steps)<=12 and all(type(s) is str and 0<len(s)<=120 for s in steps),422,'Informe de 3 a 12 passos')
        d['journey']=steps
        d['stage']=max(d['stage'],'Jornada',key=STAGES.index)
    elif op=='wireframe':
        require(d['journey'],409,'Jornada pendente')
        screens=a.get('screens')
        require(type(screens) is list and 1<=len(screens)<=8,422)
        clean=[dict(state=text(s,'state',20),title=text(s,'title',80),message=text(s,'message',200,True)) for s in screens]
        require({'principal','vazio','erro'}<={s['state'] for s in clean},422,'Inclua estados principal, vazio e erro')
        d['screens']=clean
        d['stage']=max(d['stage'],'Wireframe',key=STAGES.index)
    elif op=='tokens':
        require(at(d,'Wireframe'),409,'Wireframe pendente')
        d['tokens']=tokens(a.get('tokens'))
        d['stage']=max(d['stage'],'Mockup',key=STAGES.index)
    elif op=='asset':
        require(at(d,'Wireframe'),409,'Wireframe pendente')
        name=text(a,'name',40)
        require(re.fullmatch(r'[a-z0-9-]{1,32}\.(svg|png)',name),422,'Nome de ativo inválido')
        require(a.get('license') in LICENSES and a.get('adapter') in ADAPTERS,422,'Origem ou licença não autorizada')
        raw=base64.b64decode(a.get('data',''),validate=True)
        kind=name.rsplit('.',1)[1]
        extra={}
        if kind=='svg':
            clean,removed=svg(raw)
            raw=clean.encode()
            extra=dict(removed=removed,content=clean)
        else:
            extra=dict(zip(('width','height'),png(raw)))
        versions=d['assets'].setdefault(name,[])
        sha=hashlib.sha256(raw).hexdigest()
        require(not versions or versions[-1]['hash']!=sha,409,'Conteúdo idêntico à versão vigente')
        versions.append(dict(version=len(versions)+1,kind=kind,hash=sha,size=len(raw),adapter=a['adapter'],
            origin=text(a,'origin',200),license=a['license'],author=actor,alt=text(a,'alt',150,True),at=now(),**extra))
    elif op=='responsive':
        points=a.get('breakpoints')
        require(type(points) is list and points and set(points)<=set(BREAKPOINTS),422,'Pontos de quebra fora do catálogo')
        d['responsive']=dict(breakpoints=sorted(set(points)),layout=text(a,'layout',300),reflow=True)
    elif op=='prototype':
        require(d['tokens'] and d['screens'] and d['responsive'] and d['assets'],409,'Mockup incompleto')
        d['prototype']=True
        d['stage']=max(d['stage'],'Protótipo',key=STAGES.index)
    elif op=='review':
        require(d['prototype'],409,'Protótipo pendente')
        d['review']=automatic(d)
        if d['review']['passed']:d['stage']=max(d['stage'],'Revisão de usabilidade',key=STAGES.index)
        log(c,org,actor,AREA,op,d)
        return d['review']
    elif op=='usability':
        require(role=='QA' and actor!=d['author'],403,'Teste com pessoas registrado pela Qualidade')
        require(d['review'] and d['review']['passed'],409,'Revisão automática pendente')
        people=a.get('participants')
        require(type(people) is int and 1<=people<=20,422)
        d['usability']=dict(kind='Teste com pessoas',participants=people,tasks=text(a,'tasks',300),findings=text(a,'findings',500),
            consent=a.get('consent') is True,actor=actor,at=now(),version=d['version'])
        require(d['usability']['consent'],422,'Consentimento obrigatório')
        d['stage']=max(d['stage'],'Aprovação',key=STAGES.index)
    elif op=='approve':
        require(role=='Produto' and actor!=d['author'],403,'Aprovação por Produto, diferente da autoria')
        require(d['usability'] and d['usability']['version']==d['version'],409,'Teste com pessoas pendente para esta versão')
        d['approval']=dict(actor=actor,version=d['version'],at=now(),reason=text(a,'reason',200))
        d['history'].append(dict(version=d['version'],actor=actor,event='Aprovação',at=now()))
    elif op=='deliver':
        require(role=='Engenharia',403,'Entrega recebida pela Engenharia')
        require(d['approval'] and d['approval']['version']==d['version'],409,'Aprovação vigente ausente')
        package=dict(design=d['id'],version=d['version'],tokens=d['tokens'],screens=d['screens'],responsive=d['responsive'],
            assets={k:v[-1]['hash'] for k,v in d['assets'].items()},criteria=d['review']['checks'],usability=d['usability'],
            approval=d['approval'],publication='Nenhuma publicação externa')
        d['handoff']=dict(receiver=actor,at=now(),hash=digest(package),package=package)
        d['stage']='Entrega para desenvolvimento'
    else:
        require(False,404,'Operação inexistente')
    if op in ('journey','wireframe','tokens','asset','responsive','prototype'):
        change(d,actor,op)
    log(c,org,actor,AREA,op,d)
    return dict(id=d['id'],stage=d['stage'],version=d['version'])
