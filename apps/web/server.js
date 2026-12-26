import http from 'node:http'
import {readFile} from 'node:fs/promises'

const profile=process.env.FORGEIA_ENV
// A porta fixa é do perfil. A instância descartável de homologação ou produção usa a faixa própria.
const instance=process.env.FORGEIA_INSTANCIA
const own=Number(process.env.FORGEIA_PORT)
const port=!instance?new Map([['simulation',4232],['staging',4233],['production',4234]]).get(profile):
  ['staging','production'].includes(profile)&&/^[a-z][a-z0-9]{3,15}$/.test(instance)&&own>=4300&&own<4400?own:undefined
if ((profile!==undefined || process.env.FORGEIA_PORT!==undefined) &&
    (!port || String(port)!==process.env.FORGEIA_PORT)) throw Error('Ambiente inválido')
const tls=profile==='production'||profile==='staging'
const protocol=tls?'https':'http'
const handler=async (req,res)=>{
  res.setHeader('X-Content-Type-Options','nosniff')
  res.setHeader('Referrer-Policy','no-referrer')
  res.setHeader('X-Frame-Options','DENY')
  res.setHeader('Cache-Control','no-store')
  if(req.url==='/mcp/'){
    const host='127.0.0.1:'+port
    if(!port||req.headers.host!==host||(req.headers.origin&&req.headers.origin!==protocol+'://'+host))return res.writeHead(403).end()
    if(req.method!=='POST')return res.writeHead(405,{Allow:'POST'}).end()
    const headers={}
    for(const [k,v] of Object.entries(req.headers)){
      if(['authorization','accept','content-type','origin'].includes(k)||k.startsWith('mcp-'))headers[k]=v
    }
    headers['x-forgeia-host']=host
    try{
      const chunks=[]
      let size=0
      for await(const chunk of req){size+=chunk.length;if(size>8192)return res.writeHead(413).end();chunks.push(chunk)}
      const r=await fetch('http://api:8000/mcp/',{method:'POST',headers,body:Buffer.concat(chunks),redirect:'error',signal:AbortSignal.timeout(10000)})
      for(const [k,v] of r.headers)if(['content-type','www-authenticate','x-request-id'].includes(k)||k.startsWith('mcp-'))res.setHeader(k,v)
      return res.writeHead(r.status).end(await r.text())
    }catch{return res.writeHead(502).end()}
  }
  // Etapa 111: cartão público e JSON-RPC do A2A. A identidade é conferida na API pela credencial do agente.
  const a2a=req.url==='/.well-known/agent-card.json'?'GET':/^\/a2a\/[A-Za-z]+$/.test(req.url)?'POST':''
  if(a2a){
    const host='127.0.0.1:'+port
    if(!port||req.headers.host!==host||(req.headers.origin&&req.headers.origin!==protocol+'://'+host))return res.writeHead(403).end()
    if(req.method!==a2a)return res.writeHead(405,{Allow:a2a}).end()
    try{
      const chunks=[]
      let size=0
      for await(const chunk of req){size+=chunk.length;if(size>65536)return res.writeHead(413).end();chunks.push(chunk)}
      const r=await fetch('http://api:8000'+req.url,{method:a2a,headers:{'content-type':'application/json',authorization:req.headers.authorization||'','a2a-version':req.headers['a2a-version']||'','x-forgeia-host':host},body:a2a==='POST'?Buffer.concat(chunks):undefined,redirect:'error',signal:AbortSignal.timeout(15000)})
      if(r.headers.has('www-authenticate'))res.setHeader('WWW-Authenticate',r.headers.get('www-authenticate'))
      return res.writeHead(r.status,{'Content-Type':'application/json'}).end(await r.text())
    }catch{return res.writeHead(502).end('{}')}
  }
  const inbox=/^\/api\/inbox\/v1\/([ab]|[A-Za-z]{2,40}-)[0-9a-f]{32}\/(events|status)$/.test(req.url)
  if(inbox||req.url.startsWith('/api/v1/')){
    if((inbox&&req.method!=='POST')||!port||req.headers.host!=='127.0.0.1:'+port||!['POST','GET'].includes(req.method)||
      (req.headers.origin&&req.headers.origin!==protocol+'://'+req.headers.host))return res.writeHead(403).end()
    const path=req.url.split('?')[0]
    if(!inbox&&!/^\/api\/v1\/(openapi\.json|asyncapi\.json|[A-Za-z]+\/(capabilities|graphql|kit-run|changes|resources\/[a-z]+))$/.test(path))return res.writeHead(404).end()
    if(req.url.length>2048)return res.writeHead(414).end()
    try{
      const headers={'content-type':'application/json',authorization:req.headers.authorization||''}
      if(inbox){
        for(const k of ['webhook-id','webhook-timestamp','webhook-signature'])headers[k]=req.headers[k]||''
        const chunks=[]
        let size=0
        for await(const chunk of req){size+=chunk.length;if(size>4096)return res.writeHead(413).end();chunks.push(chunk)}
        const r=await fetch('http://api:8000'+path,{method:'POST',headers,body:Buffer.concat(chunks),redirect:'error',signal:AbortSignal.timeout(8000)})
        return res.writeHead(r.status,{'Content-Type':'application/json'}).end(await r.text())
      }
      let body=''
      req.setEncoding('utf8')
      for await(const chunk of req){body+=chunk;if(Buffer.byteLength(body)>8192)return res.writeHead(413).end()}
      const r=await fetch('http://api:8000'+req.url,{method:req.method,headers,body:req.method==='POST'?body:undefined,redirect:'error',signal:AbortSignal.timeout(8000)})
      res.setHeader('Content-Type','application/json')
      if(r.headers.has('x-request-id'))res.setHeader('X-Request-ID',r.headers.get('x-request-id'))
      return res.writeHead(r.status).end(await r.text())
    }catch(e){console.error('proxy 502',req.url.split('/').slice(0,3).join('/'),e?.name,e?.cause?.code||'');return res.writeHead(502).end('{}')}
  }
  if(req.method==='POST' && /^\/api\/(evo|rag|documents|editor|runtimes|promotion|display|session|account|profiles|users|catalog|backlog|jobs|defects|admin|live)\/[A-Za-z]+$/.test(req.url)){
    if(req.headers.host!==(port?'127.0.0.1:'+port:process.env.FORGEIA_ENSAIO==='ciclo'?'127.0.0.1:4175':process.env.FORGEIA_ENSAIO==='12'?'127.0.0.1:4174':'127.0.0.1:4173')) return res.writeHead(403).end()
    const headers={'content-type':'application/json'}
    for(const k of ['cookie','origin','x-csrf','x-lab','x-idle']) if(req.headers[k]) headers[k]=req.headers[k]
    headers['x-agent']=String(req.headers['user-agent']||'').slice(0,300)
    try {
      let body=''
      req.setEncoding('utf8')
      for await(const chunk of req){body+=chunk;if(body.length>(req.url.startsWith('/api/evo/')?1500000:req.url.startsWith('/api/rag/')?420000:req.url.startsWith('/api/documents/')?420000:req.url.startsWith('/api/promotion/')?3000000:req.url.startsWith('/api/editor/')?260000:req.url.startsWith('/api/runtimes/')?65536:8192))return res.writeHead(413).end()}
      const r=await fetch('http://api:8000'+req.url,{method:'POST',headers,body,signal:AbortSignal.timeout(/^\/api\/(documents|evo)\//.test(req.url)?30000:8000)})
      for(const h of ['content-type','set-cookie','content-disposition','retry-after']) if(r.headers.has(h)) res.setHeader(h,r.headers.get(h))
      if(r.headers.get('content-type')?.startsWith('text/event-stream')){
        res.writeHead(r.status)
        for await(const chunk of r.body){if(res.destroyed)break;res.write(chunk)}
        return res.end()
      }
      return res.writeHead(r.status).end(await r.text())
    } catch(e){console.error('proxy 502',req.url.split('/').slice(0,3).join('/'),e?.name,e?.cause?.code||'');return res.writeHead(502).end('{}')}
  }
  if(req.method !== 'GET') return res.writeHead(405).end()
  if(['/api/health','/api/liveness','/api/readiness'].includes(req.url)){
    res.setHeader('Content-Type','application/json')
    try {
      const r=await fetch('http://api:8000'+req.url,{signal:AbortSignal.timeout(5000)})
      return res.writeHead(r.status).end(await r.text())
    } catch(e){console.error('proxy 502',req.url.split('/').slice(0,3).join('/'),e?.name,e?.cause?.code||'');return res.writeHead(502).end('{}')}
  }
  // Endereços da entrada de pessoas. O destino de volta é conferido na tela.
  const path=['/','/?tv','/primeiro-acesso','/recuperar','/minha-conta','/perfis','/usuarios'].includes(req.url)||/^\/entrar(\?volta=[\w%-]{1,120})?$/.test(req.url)?'/index.html':req.url
  if(!/^\/(index\.html|assets\/[\w.-]+\.(js|css))$/.test(path)) return res.writeHead(404).end()
  try {
    const file=await readFile('dist'+path)
    res.setHeader('Content-Type',{'html':'text/html','js':'text/javascript','css':'text/css'}[path.split('.').pop()])
    if(port && path==='/index.html'){
      const label={simulation:'Simulação · dados de exemplo',staging:'Homologação',production:'Produção · ensaio isolado'}[profile]+(instance?` · instância ${instance}`:'')
      return res.end(file.toString().replace('<div id="root">',`<aside style="position:sticky;top:0;z-index:9999;background:#102643;color:white;text-align:center;font:16px/1.6 sans-serif">${label} · ${protocol}://127.0.0.1:${port}</aside><div id="root">`))
    }
    res.end(file)
  } catch {res.writeHead(404).end()}
}
const server=tls?(await import('node:https')).createServer({
  key:await readFile('/run/secrets/tls_key'),
  cert:await readFile('/run/secrets/tls_cert'),minVersion:'TLSv1.2'
},handler):http.createServer(handler)
server.requestTimeout=15000
server.headersTimeout=10000
server.listen(4173,'0.0.0.0')
process.on('SIGTERM',()=>server.close())
