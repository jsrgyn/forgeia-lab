"""Peças de marca fictícia com aprovação vinculada ao conteúdo."""
import base64, hashlib, json, re, socket, uuid
from html import escape
from types import SimpleNamespace
from catalog import require,digest
from bridge60 import PATH
from art63 import SIZES, FORMATS, PALETTES
import access,design49,gateway61
import ambiente

AREA='Estúdio de imagem'
EDITS=('variar','remover fundo','aplicar marca','usar oceano','usar solar','usar floresta','redimensionar')
BLOCK=re.compile('pessoa|retrato|celebridade|fotografia|rosto|logotipo|terceiros|marca registrada|violência|explícito|sexual|criança',re.I)


def contracts(prompt,fmt='png',png='',design='D-lab',template='B-lab'):
    return dict(enabled=False,verification='Não verificado com serviço real',
        google={'sdk':'google.genai','method':'client.interactions.create',
                'args':{'model':'gemini-nano-banana-3','input':prompt}},
        canva=[dict(method='POST',path='/rest/v1/'+path,body=payload) for path,payload in (
            ('designs',{'design_type':{'type':'custom','width':1080,'height':1080},'title':'Arte de exemplo'}),
            ('asset-uploads',{'content_type':'application/octet-stream','headers':{'Asset-Upload-Metadata':json.dumps({'name_base64':'YXJ0ZS5wbmc='})},'binary_base64':png}),
            ('exports',{'design_id':design,'format':{'type':fmt}}),
            ('autofills',{'brand_template_id':template,'data':{'Titulo':{'type':'text','text':prompt}}}))],
        requires_plan=['autofills'],apps={'import':'@canva/asset','method':'upload',
            'args':{'type':'image','mimeType':'image/png','url':'data:image/png;base64,'+(png or '<PNG local>'),'aiDisclosure':'app_generated'}})


def export(spec,fmt):
    require(fmt in FORMATS,422)
    with socket.socket(socket.AF_UNIX) as sock:
        sock.settimeout(12)
        sock.connect(PATH)
        sock.sendall(json.dumps(dict(service='art63',spec=spec,format=fmt)).encode()+b'\n')
        output=json.loads(sock.makefile('rb').readline(3000000))
    require('content' in output,502,'Composição indisponível')
    raw=base64.b64decode(output['content'],validate=True)
    if fmt=='SVG':
        raw=design49.svg(raw)[0].encode()
        output['content']=base64.b64encode(raw).decode()
    return dict(output,format=fmt,hash=hashlib.sha256(raw).hexdigest())


def manage(c,org,project,actor,cmd,version,log):
    access.check(c,project,actor,'Ler')
    a,op=cmd.args,cmd.op
    env=gateway61.ENV
    rows=c.execute("SELECT seq,actor,action,created,info FROM admin_log WHERE area=%s AND info->>'env'=%s AND info->>'project'=%s ORDER BY seq",
                   (AREA,env,project)).fetchall()
    pieces={x['info']['id']:x['info'] for x in rows}
    if op=='list':
        return dict(version=version,enabled=ambiente.describe(AREA)['open'],formats=FORMATS,sizes=list(SIZES),edits=EDITS,
            pieces=list(pieces.values()),vendors=contracts('Peça fictícia'),
            designs={k:v['briefing']['title'] for k,v in design49.designs(c,project).items() if v['author']==actor and design49.at(v,'Wireframe')},
            audit=[{k:r[k] for k in ('seq','actor','action','created')} for r in rows[-30:][::-1]])
    ambiente.gate(AREA)
    require(cmd.expected==version,409,'Atualize a tela')
    access.check(c,project,actor,'Editar')
    def save(p):
        log(c,org,actor,AREA,op,p)
        return p
    if op=='create':
        brief=gateway61.safe(a.get('brief'))
        require(not BLOCK.search(brief) and a.get('person') is False and a.get('rights')=='Própria',403,'Direitos ou conteúdo recusados')
        spec=dict(brief=brief,size='Feed quadrado',palette='oceano',clear=False,variation=0,brand='')
        p=dict(project=project,env=env,id=uuid.uuid4().hex,author=actor,spec=spec,license='Própria',rights='Sem pessoas ou marcas externas',
            label='Gerado por IA · simulação local',model='composição geométrica',revision='1',history=[],uses=[],approved=False)
        action='gerar'
    else:
        p=pieces.get(a.get('id'))
        require(p,404,'Peça inexistente')
        spec=p['spec']
        if op=='contracts':
            require(p['approved'],403,'Aprovação pendente')
            return contracts(spec['brief'],png=export(spec,'PNG')['content'])
        if op=='preview':
            return export(spec,'PNG')
        if op=='approve':
            access.check(c,project,actor,'Aprovar entrega')
            require(actor!=p['author'] and not p['approved'],403,'Revisão independente obrigatória')
            require(export(spec,'PNG')['hash']==p['hash'],409,'Conteúdo divergente')
            return save(dict(p,approved=True,reviewer=actor,approved_hash=p['hash']))
        if op in ('export','apply'):
            require(p['approved'] and p['approved_hash']==p['hash'],403,'Aprovação pendente')
            access.check(c,project,actor,'Exportar')
            output=export(spec,a.get('format') if op=='export' else 'PNG')
            if op=='export':
                p['uses'].append(dict(target=output['format'],hash=output['hash'],source=p['hash'],actor=actor))
                save(p)
                return dict(output,label=p['label'],license=p['license'])
            require(output['hash']==p['hash'],409)
            target=a.get('target')
            require(target in ('post','documento','protótipo'),422)
            if target=='protótipo':
                args=dict(id=a.get('design'),name='arte-'+p['id'][:12]+'.png',license='Própria',adapter='Mockups',
                          origin='Estúdio '+p['hash'],alt=spec['brief'][:150],data=output['content'])
                result=design49.manage(c,org,project,actor,SimpleNamespace(op='asset',args=args,expected=version),version,log)
            else:
                tag='article' if target=='post' else 'main'
                title=escape(spec['brief'])
                result={'html':f'<{tag}><h1>{title}</h1><img width="320" src="data:image/png;base64,{output["content"]}" alt="{title}"><p>{p["label"]}</p></{tag}>'}
            p['uses'].append(dict(target=target,source=p['hash'],actor=actor,hash=digest(result)))
            save(p)
            return result
        require(actor==p['author'] and op=='edit',403)
        action=a.get('instruction')
        require(action in EDITS,422,'Escolha uma instrução permitida')
        if action=='variar':spec['variation']+=1
        elif action=='remover fundo':spec['clear']=True
        elif action=='aplicar marca':spec['brand']=project
        elif action=='redimensionar':
            require(a.get('size') in SIZES,422)
            spec['size']=a['size']
        else:spec['palette']=action.split()[1]
        p.update(approved=False,reviewer=None,approved_hash=None)
    p['hash']=export(spec,'PNG')['hash']
    p['history'].append(dict(action=action,spec=spec.copy(),hash=p['hash'],actor=actor))
    return save(p)
