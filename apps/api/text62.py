"""Revisão humana com histórico por trecho e transformações restritas."""
import base64, json, re, socket, uuid
import access, gateway61
from catalog import require, digest
from bridge60 import PATH
from check62 import RULES

AREA='Revisão de texto'
TONES={'cordial':'Olá! Compartilho a atualização a seguir.',
       'formal':'Encaminho a seguinte informação para sua apreciação.',
       'institucional':'Comunicamos a seguinte atualização.',
       'técnico':'Registro técnico da atualização.',
       'simples':'Veja a novidade.',
       'persuasivo ético':'Confira os detalhes e avalie se atendem às suas necessidades.',
       'jurídico':'Para fins de registro, segue a informação.'}
CHANNELS={'e-mail':'Mensagem','relatório':'Resumo','rede social':'Atualização'}
GUIDE=dict(version=1,language='pt-BR',glossary={'ticket':'chamado'},forbidden=['imperdível'])
MANIPULATION=re.compile('última chance|agora ou nunca|só hoje|garantid[oa]|urgência falsa|sem risco|estoque acabando',re.I)


def rewrite(text,tone,channel,candidate=None):
    require(tone in TONES and channel in CHANNELS,422)
    require(not MANIPULATION.search(text),403,'Revise a alegação de urgência ou garantia')
    expected=CHANNELS[channel]+'\n'+TONES[tone]+'\n'+text
    require(candidate is None or candidate==expected,409,'Nome, data, número ou conteúdo alterado')
    return expected


def review(text,guide):
    with socket.socket(socket.AF_UNIX) as sock:
        sock.settimeout(10)
        sock.connect(PATH)
        sock.sendall(json.dumps(dict(service='check62',text=text,guide=guide)).encode()+b'\n')
        result=json.loads(sock.makefile('rb').readline(131072))
        require('suggestions' in result,503,'Corretor indisponível')
        return result['suggestions']


def manage(c,org,project,actor,cmd,version,log):
    access.check(c,project,actor,'Ler')
    a,op=cmd.args,cmd.op
    rows=c.execute("SELECT seq,actor,action,created,info FROM admin_log WHERE area=%s AND info->>'project'=%s AND info->>'env'=%s ORDER BY seq",
                  (AREA,project,gateway61.ENV)).fetchall()
    latest={x['info']['id']:x['info'] for x in rows}
    guide=latest.get('guide',GUIDE)
    assets,_=gateway61.records(c,project)
    sources={k:j['prompt'] for k,j in assets.items() if j['kind']=='job' and j['mode']=='texto' and j['status']=='Concluído'}
    if op=='list':
        return dict(version=version,guide=guide,tones=list(TONES),channels=list(CHANNELS),languages=list(RULES),sources=sources,
            documents=[v for k,v in latest.items() if k!='guide'],enabled=gateway61.ENV=='simulation',
            audit=[{k:x[k] for k in ('seq','actor','action','created')} for x in rows[-30:][::-1]])
    require(cmd.expected==version,409,'Atualize a tela')
    require(gateway61.ENV=='simulation',403)
    access.check(c,project,actor,'Editar')
    def save(data):
        data.update(env=gateway61.ENV,project=project,actor=actor)
        log(c,org,actor,AREA,op,data)
        return data
    if op=='guide':
        access.check(c,project,actor,'Editar skill')
        glossary,blocked=a.get('glossary'),a.get('forbidden')
        require(isinstance(glossary,dict) and isinstance(blocked,list) and len(glossary)+len(blocked)<=20,422)
        require(all(isinstance(x,str) and re.fullmatch(r'[A-Za-zÀ-ÿ -]{2,40}',x) and x.strip() for x in [*glossary,*glossary.values(),*blocked]),422)
        require(a.get('language') in RULES,422)
        return save(dict(id='guide',version=guide['version']+1,language=a['language'],glossary=glossary,forbidden=blocked))
    if op=='review':
        source=a.get('source')
        if source:
            require(source in sources,404)
            text=base64.b64decode(assets['asset-'+source]['bytes']).decode()
        else:
            text=gateway61.safe(a.get('text'))
        return save(dict(id=uuid.uuid4().hex,source=source,original=text,current=text,guide=guide['version'],author=actor,
                         label='Sugestão de IA · revisão humana pendente',suggestions=review(text,guide),history=[],variants=[]))
    doc=latest.get(a.get('id'))
    require(doc and doc.get('author')==actor,403,'Documento de outro autor')
    if op=='decide':
        idx=a.get('index')
        require(type(idx)==int and 0<=idx<len(doc['suggestions']),422)
        item=doc['suggestions'][idx]
        require('decision' not in item,409,'Decisão já registrada')
        require(a.get('decision') in ('aceitar','rejeitar'),422)
        reason=gateway61.safe(a.get('reason'))
        item.update(decision=a['decision'],reason=reason)
        text=doc['original']
        for x in reversed(doc['suggestions']):
            if x.get('decision')=='aceitar':
                text=text[:x['start']]+x['after']+text[x['end']:]
        doc['current']=text
        doc['history'].append(dict(index=idx,actor=actor,decision=a['decision'],reason=reason,hash=digest(text)))
    elif op=='rewrite':
        variant=rewrite(doc['current'],a.get('tone'),a.get('channel'),a.get('candidate'))
        doc['variants'].append(dict(text=variant,tone=a['tone'],channel=a['channel'],basis=digest(doc['current'])))
    else:
        require(False,422)
    return save(doc)
