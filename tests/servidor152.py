"""Imita Ollama, LM Studio e llama.cpp neste Mac, só no laço local. Formatos escritos conforme a documentação, sem ler as fichas."""
import json,sys,threading,time
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
sys.path[:0]=['apps/api']
import ensaio
GB=10**9
MODELOS={'bom:8b':(5.2*GB,40960,['completion','tools']),'olho:8b':(6.2*GB,65536,['completion','vision']),'vetor:567m':(1.2*GB,8192,['embedding']),'gigante:70b':(43*GB,131072,['completion','tools']),'lento:8b':(5.2*GB,8192,['completion','tools']),'calmo:8b':(5.2*GB,8192,['completion','tools']),'sumiu:8b':(5.2*GB,8192,['completion','tools'])}
PORTA={11434:'ollama',1234:'lmstudio',9931:'llamacpp'}


class Mac:
    def __init__(m,portas=PORTA):m.portas=portas;m.vistos=[];m.dentro=0;m.pico=0;m.trava=threading.Lock();m.srv=[];m.caiu=False
    def liga(m):
        m.caiu=False
        for p,kind in m.portas.items():
            h=ThreadingHTTPServer(('127.0.0.1',p),handler(m,kind));h.daemon_threads=True;m.srv.append(h);threading.Thread(target=h.serve_forever,daemon=True).start()
        return m
    def desliga(m):
        m.caiu=True   # derruba também o que está no meio
        for h in m.srv:h.shutdown();h.server_close()
        m.srv=[]
    __enter__=liga
    def __exit__(m,*a):m.desliga()


def handler(m,kind):
    class H(BaseHTTPRequestHandler):
        protocol_version='HTTP/1.1'
        def log_message(s,*a):pass
        def out(s,code,v):b=json.dumps(v).encode();s.send_response(code);s.send_header('Content-Length',str(len(b)));s.send_header('Content-Type','application/json');s.end_headers();s.wfile.write(b)
        def do_GET(s):
            m.vistos.append((kind,'GET',s.path,'',dict(s.headers)));p=s.path
            if kind=='ollama':
                if p=='/api/version':return s.out(200,dict(version='0.9.9-contrato'))
                if p=='/api/tags':return s.out(200,dict(models=[dict(name=k,model=k,size=int(v[0]),digest='a'*64,modified_at='2026-12-01T00:00:00Z',details=dict(format='gguf',family='contrato',families=['contrato'],parameter_size='8B',quantization_level='Q4_K_M')) for k,v in MODELOS.items()]))
            if kind=='lmstudio' and p=='/api/v1/models':
                return s.out(200,dict(models=[dict(type='embedding' if 'embedding' in v[2] else 'llm',publisher='casa',key=k,display_name=k.title(),quantization=dict(name='Q4',bits_per_weight=4),size_bytes=int(v[0]),params_string='8B',loaded_instances=[],max_context_length=v[1],format='gguf',**({} if 'embedding' in v[2] else dict(capabilities=dict(vision='vision' in v[2],trained_for_tool_use='tools' in v[2])))) for k,v in MODELOS.items()]))
            if kind=='llamacpp':
                if p=='/v1/models':return s.out(200,dict(object='list',data=[dict(id=k,object='model',created=1,owned_by='llamacpp',meta=dict(vocab_type=2,n_ctx_train=v[1],n_embd=8,n_params=1,size=int(v[0]))) for k,v in MODELOS.items()]))
                if p=='/props':return s.out(200,dict(default_generation_settings=dict(n_ctx=8192),total_slots=1,model_path='x.gguf',build_info='b1-contrato',modalities=dict(vision=False)))
            s.out(404,dict(error='not found') if kind=='ollama' else dict(error=dict(code=404,message='x',type='not_found_error')))
        def do_POST(s):
            raw=s.rfile.read(int(s.headers.get('Content-Length') or 0));b=json.loads(raw);m.vistos.append((kind,'POST',s.path,raw.decode(),dict(s.headers)));k=b.get('model')
            if kind=='ollama' and s.path=='/api/show':
                v=MODELOS[k];return s.out(200,dict(license='Apache License 2.0\ntexto longo',capabilities=v[2],details=dict(family='contrato'),model_info={'general.architecture':'contrato','contrato.context_length':v[1]}))
            if k not in MODELOS or k=='sumiu:8b':return s.out(404,dict(error=f"model '{k}' not found") if kind=='ollama' else dict(error=dict(code='model_not_found',message='x')))
            if s.path=='/v1/embeddings':
                L=b['input'] if isinstance(b['input'],list) else [b['input']];return s.out(200,dict(object='list',model=k,data=[dict(object='embedding',index=i,embedding=[len(t)/100,.5,.25,.125]) for i,t in enumerate(L)],usage=dict(prompt_tokens=7*len(L),total_tokens=7*len(L))))
            if s.path!='/v1/chat/completions' or 'tool_choice' in b or b.get('response_format',{}).get('type')==('json_schema' if kind=='ollama' else 'json_object'):return s.out(400,dict(error=dict(message='campo não documentado')))
            with m.trava:m.dentro+=k=='calmo:8b';m.pico=max(m.pico,m.dentro)
            try:
                if k=='lento:8b':time.sleep(9)
                M=[];ids={};sys_=''
                for x in b['messages']:
                    if x['role']=='system':sys_=x['content']
                    elif x['role']=='user':M.append(dict(papel='pessoa',texto=x['content'] if isinstance(x['content'],str) else x['content'][0]['text']))
                    elif x['role']=='assistant':ids.update({t['id']:t['function']['name'] for t in x.get('tool_calls',[])})
                    else:M.append(dict(papel='ferramenta',resultados=[dict(nome=ids[x['tool_call_id']],texto=x['content'])]))
                T=[dict(nome=t['function']['name'],parametros=t['function']['parameters']) for t in b.get('tools',[])];schema=(b.get('response_format') or {}).get('json_schema',{}).get('schema') or (json.loads(sys_.rsplit('\n',1)[1]) if 'Responda somente com um objeto JSON' in sys_ else None)
                if schema and 'pergunta' in schema.get('properties',{}):schema=dict(schema,properties=dict(schema['properties'],pergunta=dict(const='')))
                r=ensaio.responde(M,T,'auto',schema,sys_);calls=[dict(index=i,id=c['id'],type='function',function=dict(name=c['nome'],arguments=json.dumps(c['argumentos']))) for i,c in enumerate(r['pedidos'])];u=dict(prompt_tokens=30,completion_tokens=9,total_tokens=39);fin='tool_calls' if calls else 'stop'
                if not b.get('stream'):
                    if k=='calmo:8b':time.sleep(1.5)
                    return s.out(200,dict(id='l1',object='chat.completion',model=k,choices=[dict(index=0,finish_reason=fin,message=dict(role='assistant',content=r['texto'],**(dict(tool_calls=calls) if calls else {})))],usage=u))
                s.send_response(200);s.send_header('Content-Type','text/event-stream');s.send_header('Transfer-Encoding','chunked');s.end_headers();passo=.3 if k=='calmo:8b' else .002
                def ev(v):
                    if m.caiu:s.connection.close();raise OSError
                    x=('data: '+(v if isinstance(v,str) else json.dumps(v))+'\n\n').encode();s.wfile.write(b'%x\r\n'%len(x)+x+b'\r\n');s.wfile.flush();time.sleep(passo)
                for i in range(0,len(r['texto']),12):ev(dict(id='l1',choices=[dict(index=0,delta=dict(content=r['texto'][i:i+12]),finish_reason=None)]))
                if calls:ev(dict(id='l1',choices=[dict(index=0,delta=dict(tool_calls=calls),finish_reason=None)]))
                ev(dict(id='l1',choices=[dict(index=0,delta={},finish_reason=fin)]));ev(dict(id='l1',choices=[],usage=u));ev('[DONE]');s.wfile.write(b'0\r\n\r\n')
            except OSError:s.close_connection=True
            finally:
                with m.trava:m.dentro-=k=='calmo:8b'
    return H
