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
// Endereços da plataforma: os fixos e os do registro único de telas. O resto é 404.
const registro=JSON.parse(await readFile(new URL('./telas.json',import.meta.url),'utf8'))
// Só o arquivo aberto na tela pode ser mostrado dentro da página, e nada nele executa nesta origem.
const CSP_ARQUIVO="default-src 'none'; style-src 'unsafe-inline'; img-src data:; media-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'self'"
const TELAS=new Set([...registro.telas.filter(t=>!t.simulacao||profile==='simulation'||profile===undefined).map(t=>`/${t.categoria}/${t.chave}`),...Object.keys(registro.antigos||{}).map(k=>'/'+k)])
const FIXOS=new Set(['/','/entrar','/primeiro-acesso','/recuperar','/minha-conta','/status','/perfis','/usuarios'])
function pagina(url){
  const [caminho,busca='',...resto]=url.split('?')
  if(resto.length||url.length>2000||!/^[\w.~%!'()*+:=&,;@/-]*$/.test(busca))return false
  if(FIXOS.has(caminho))return true
  const [,tela,registro]=caminho.match(/^(\/[a-z-]+\/[a-z0-9-]+)(?:\/([\w.~%!'()*:-]{1,400}))?$/)||[]
  return TELAS.has(tela)&&registro!=='..'
}
// Só código da própria origem. Estilo em linha fica: o editor e os gráficos posicionam por ele.
const CSP="default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; media-src 'self' data: blob:; font-src 'self' data:; connect-src 'self'; frame-src 'self' blob: data:; worker-src 'self' blob:; manifest-src 'none'; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'"
const tls=profile==='production'||profile==='staging'
const protocol=tls?'https':'http'
// A API pode cair com a resposta já começada. Aí só resta cortar a conexão: escrever outro cabeçalho derrubaria este servidor.
const semApi=(req,res,e)=>{console.error('proxy 502',req.url.split('/').slice(0,3).join('/'),e?.name,e?.cause?.code||'');return res.headersSent?res.destroy():res.writeHead(502).end('{}')}
// Endereço errado não pode virar página em branco: diz o que houve e leva ao início.
const PERDIDA='<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Endereço não encontrado</title><style>body{font:1.125rem/1.5 system-ui;margin:3rem auto;max-width:36rem;padding:0 1rem;color-scheme:light dark}</style><main><h1>Este endereço não existe</h1><p>Confira se o endereço foi copiado inteiro. Pelo início você chega a qualquer tela.</p><p><a href="/">Ir para o início</a></p></main></html>'
const perdida=(req,res)=>/text\/html/.test(req.headers.accept||'')?res.writeHead(404,{'Content-Type':'text/html; charset=utf-8'}).end(PERDIDA):res.writeHead(404).end()
const handler=async (req,res)=>{
  res.setHeader('X-Content-Type-Options','nosniff')
  res.setHeader('Referrer-Policy','no-referrer')
  res.setHeader('X-Frame-Options','DENY')
  res.setHeader('Cache-Control','no-store')
  res.setHeader('Content-Security-Policy',CSP)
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
    }catch(e){return semApi(req,res,e)}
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
    }catch(e){return semApi(req,res,e)}
  }
  // Arquivo binário: rota única que devolve bytes, em partes quando o reprodutor pede. A permissão é conferida na API a cada pedido.
  if(/^\/api\/arquivo\/[A-Za-z0-9-]{1,60}\/[0-9a-f-]{36}\/(ver|baixar|legenda|miniatura)$/.test(req.url)){
    if(!port||req.headers.host!=='127.0.0.1:'+port)return res.writeHead(403).end()
    if(req.method!=='GET')return res.writeHead(405,{Allow:'GET'}).end()
    const headers={'accept-encoding':'identity'},stop=new AbortController()
    for(const k of ['cookie','range','sec-fetch-site'])if(req.headers[k])headers[k]=req.headers[k]
    res.on('close',()=>stop.abort())
    try{
      const r=await fetch('http://api:8000'+req.url,{headers,redirect:'error',signal:AbortSignal.any([stop.signal,AbortSignal.timeout(60000)])})
      for(const h of ['content-type','content-length','content-range','accept-ranges','content-disposition'])if(r.headers.has(h))res.setHeader(h,r.headers.get(h))
      res.setHeader('X-Frame-Options','SAMEORIGIN');res.setHeader('Content-Security-Policy',CSP_ARQUIVO+(r.headers.get('content-type')==='application/pdf'?'':'; sandbox'))
      res.writeHead(r.status)
      for await(const chunk of r.body){if(res.destroyed)break;if(!res.write(chunk))await new Promise(ok=>{res.once('drain',ok);res.once('close',ok)})}
      return res.end()
    }catch(e){if(stop.signal.aborted&&!res.headersSent)return;console.error('proxy 502','/api/arquivo',e?.name,e?.cause?.code||'');return res.headersSent?res.destroy():res.writeHead(502).end()}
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
    }catch(e){return semApi(req,res,e)}
  }
  if(req.method==='POST' && /^\/api\/(evo|rag|documents|editor|runtimes|promotion|display|session|account|profiles|users|fabricas|status|catalog|backlog|filas|atividades|monitor|cena|bancada|arquivos|roteiro|jobs|defects|admin|live)\/[A-Za-z]+$/.test(req.url)){
    if(req.headers.host!==(port?'127.0.0.1:'+port:process.env.FORGEIA_ENSAIO==='ciclo'?'127.0.0.1:4175':process.env.FORGEIA_ENSAIO==='12'?'127.0.0.1:4174':'127.0.0.1:4173')) return res.writeHead(403).end()
    const headers={'content-type':'application/json'}
    for(const k of ['cookie','origin','x-csrf','x-lab','x-idle']) if(req.headers[k]) headers[k]=req.headers[k]
    // Corpo grande só de quem já entrou: sem sessão, recusa antes de ler.
    const grande=/^\/api\/(arquivos|evo|rag|documents|promotion|editor|runtimes|admin)\//.test(req.url);if(grande&&!(headers.cookie&&headers.origin&&headers['x-lab']))return res.writeHead(401,{'Content-Type':'application/json',Connection:'close'}).end('{"detail":"Entre novamente"}')
    headers['x-agent']=String(req.headers['user-agent']||'').slice(0,300)
    try {
      // Resposta de modelo pode levar minutos. Se a pessoa fecha a tela, o pedido termina também na API e no provedor.
      const longa=req.url.startsWith('/api/bancada/'),corta=new AbortController();if(longa)res.once('close',()=>corta.abort())
      let body=''
      req.setEncoding('utf8')
      for await(const chunk of req){body+=chunk;if(body.length>(req.url.startsWith('/api/arquivos/')?14000000:req.url.startsWith('/api/evo/')?1500000:req.url.startsWith('/api/rag/')?420000:req.url.startsWith('/api/documents/')?420000:req.url.startsWith('/api/promotion/')?3000000:req.url.startsWith('/api/editor/')?260000:/^\/api\/(runtimes|admin)\//.test(req.url)?65536:8192))return res.writeHead(413).end()}
      // A conta da senha é lenta de propósito e atende duas pessoas por vez: no começo do dia, há fila.
      const r=await fetch('http://api:8000'+req.url,{method:'POST',headers,body,signal:longa?AbortSignal.any([corta.signal,AbortSignal.timeout(620000)]):AbortSignal.timeout(req.url.startsWith('/api/arquivos/')?45000:/^\/api\/(account|admin|documents|evo)\//.test(req.url)?30000:8000)})
      for(const h of ['content-type','content-disposition','retry-after']) if(r.headers.has(h)) res.setHeader(h,r.headers.get(h))
      // Um cabeçalho por cookie: juntos em um só, o navegador guarda o primeiro com a validade do último.
      const cookies=r.headers.getSetCookie();if(cookies.length)res.setHeader('set-cookie',cookies)
      if(r.headers.get('content-type')?.startsWith('text/event-stream')){
        res.writeHead(r.status)
        for await(const chunk of r.body){if(res.destroyed)break;res.write(chunk)}
        return res.end()
      }
      return res.writeHead(r.status).end(await r.text())
    } catch(e){return semApi(req,res,e)}
  }
  if(req.method !== 'GET') return res.writeHead(405).end()
  if(['/api/health','/api/liveness','/api/readiness'].includes(req.url)){
    res.setHeader('Content-Type','application/json')
    try {
      const r=await fetch('http://api:8000'+req.url,{signal:AbortSignal.timeout(5000)})
      return res.writeHead(r.status).end(await r.text())
    } catch(e){return semApi(req,res,e)}
  }
  const path=pagina(req.url)?'/index.html':req.url
  if(!/^\/(index\.html|assets\/[\w.-]+\.(js|css))$/.test(path)) return perdida(req,res)
  try {
    const file=await readFile('dist'+path)
    res.setHeader('Content-Type',{'html':'text/html','js':'text/javascript','css':'text/css'}[path.split('.').pop()])
    if(path.startsWith('/assets/'))res.setHeader('Cache-Control','public, max-age=31536000, immutable')
    if(port && path==='/index.html'){
      const nome={simulation:'Simulação · dados de exemplo',staging:'Homologação',production:'Produção · ensaio isolado'}[profile]+(instance?` · instância ${instance}`:'')
      return res.end(file.toString().replace('<div id="root">',`<div id="root" data-ambiente="${nome}" data-endereco="${protocol}://127.0.0.1:${port}">`))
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
