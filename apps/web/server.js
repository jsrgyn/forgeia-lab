import http from 'node:http'
import {readFile} from 'node:fs/promises'

const server=http.createServer(async (req,res)=>{
  res.setHeader('Cache-Control','no-store')
  if(req.method==='POST' && /^\/api\/(session|catalog|backlog|jobs|defects|admin|live)\/[A-Za-z]+$/.test(req.url)){
    if(req.headers.host!==(process.env.FORGEIA_ENSAIO==='ciclo'?'127.0.0.1:4175':process.env.FORGEIA_ENSAIO==='12'?'127.0.0.1:4174':'127.0.0.1:4173')) return res.writeHead(403).end()
    const headers={'content-type':'application/json'}
    for(const k of ['cookie','origin','x-csrf','x-lab']) if(req.headers[k]) headers[k]=req.headers[k]
    try {
      let body=''
      req.setEncoding('utf8')
      for await(const chunk of req){body+=chunk;if(body.length>8192)return res.writeHead(413).end()}
      const r=await fetch('http://api:8000'+req.url,{method:'POST',headers,body,signal:AbortSignal.timeout(8000)})
      for(const h of ['content-type','set-cookie','content-disposition']) if(r.headers.has(h)) res.setHeader(h,r.headers.get(h))
      if(r.headers.get('content-type')?.startsWith('text/event-stream')){
        res.writeHead(r.status)
        for await(const chunk of r.body){if(res.destroyed)break;res.write(chunk)}
        return res.end()
      }
      return res.writeHead(r.status).end(await r.text())
    } catch {return res.writeHead(502).end('{}')}
  }
  if(req.method !== 'GET') return res.writeHead(405).end()
  if(req.url === '/api/health'){
    res.setHeader('Content-Type','application/json')
    try {
      const r=await fetch('http://api:8000/api/health',{signal:AbortSignal.timeout(5000)})
      return res.writeHead(r.status).end(await r.text())
    } catch {return res.writeHead(502).end('{}')}
  }
  const path=req.url==='/'?'/index.html':req.url
  if(!/^\/(index\.html|assets\/[\w.-]+\.(js|css))$/.test(path)) return res.writeHead(404).end()
  try {
    const file=await readFile('dist'+path)
    res.setHeader('Content-Type',{'html':'text/html','js':'text/javascript','css':'text/css'}[path.split('.').pop()])
    res.end(file)
  } catch {res.writeHead(404).end()}
}).listen(4173,'0.0.0.0')
process.on('SIGTERM',()=>server.close())
