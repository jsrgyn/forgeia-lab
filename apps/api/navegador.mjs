// Um pedido do navegador dos agentes. Entra um JSON com o que fazer, nunca código. Sai um JSON com o que a página mostrou.
// Regra de rede: até uma pessoa aprovar, só leitura (GET e HEAD). Depois de preencher um campo, nada sai até o envio aprovado.
import {chromium} from '/opt/webtest/node_modules/playwright-core/index.mjs'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {connect} from 'node:net'
const p=JSON.parse(readFileSync(0,'utf8')),out={ok:false,modo:p.modo,bloqueados:0,recusados:[],saiu:false}
class Para extends Error{constructor(erro,motivo=''){super(erro);this.erro=erro;this.motivo=motivo}}
// Recado para a passagem local, que é quem abre as conexões.
const avisa=verbo=>!p.proxy?Promise.resolve():new Promise((ok,no)=>{const u=new URL(p.proxy),k=connect(+u.port,u.hostname,()=>k.write(verbo+' / HTTP/1.1\r\n\r\n'));k.once('data',()=>{k.destroy();ok()});k.once('error',no)})
let respondeu=false
const cabe=h=>p.dominios.some(d=>h===d||d.startsWith('*.')&&h.endsWith(d.slice(1)))
let fase='ler',destino='',baixou=null
const browser=await chromium.launch({executablePath:'/usr/bin/chromium',...(p.proxy?{proxy:{server:p.proxy}}:{}),
  args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-first-run','--disable-extensions','--disable-background-networking','--disable-component-update','--disable-sync','--force-webrtc-ip-handling-policy=disable_non_proxied_udp','--proxy-bypass-list=<-loopback>']})
// robots.txt: vale o grupo de ForgeIA ou, sem ele, o de todos; ganha a regra mais longa. Erro do servidor conta como recusa.
function robos(texto,caminho){
  const grupos=[];let g=null,regras=false
  for(const l of texto.split(/\r?\n/)){const m=/^\s*(user-agent|allow|disallow)\s*:\s*([^#]*)/i.exec(l);if(!m)continue;const k=m[1].toLowerCase(),v=m[2].trim()
    if(k==='user-agent'){if(!g||regras){g={quem:[],r:[]};grupos.push(g);regras=false}g.quem.push(v.toLowerCase())}else if(g){regras=true;if(v)g.r.push([k==='allow',v])}}
  const meus=grupos.filter(g=>g.quem.includes('forgeia')),vale=meus.length?meus:grupos.filter(g=>g.quem.includes('*'));let melhor=[true,-1]
  for(const [sim,v] of vale.flatMap(g=>g.r)){const fim=v.endsWith('$'),rx=new RegExp('^'+(fim?v.slice(0,-1):v).split('*').map(s=>s.replace(/[.+?^${}()|[\]\\]/g,'\\$&')).join('.*')+(fim?'$':''));if(rx.test(caminho)&&(v.length>melhor[1]||v.length===melhor[1]&&sim))melhor=[sim,v.length]}
  return melhor[0]
}
try{
  const ctx=await browser.newContext({viewport:{width:1000,height:800},acceptDownloads:p.modo==='baixar',serviceWorkers:'block',locale:'pt-BR'}),page=await ctx.newPage();page.setDefaultTimeout(8000)
  let abrindo=false;ctx.on('page',x=>{if(x!==page&&!abrindo)x.close().catch(()=>{})});page.on('dialog',d=>d.dismiss().catch(()=>{}));page.on('download',d=>{if(p.modo==='baixar')baixou=d;else d.cancel().catch(()=>{})})
  await ctx.routeWebSocket('**/*',w=>w.close())
  await ctx.route('**/*',r=>{
    const q=r.request(),u=new URL(q.url()),le=['GET','HEAD'].includes(q.method())
    if(['data:','blob:'].includes(u.protocol))return r.continue()
    if(u.protocol!=='https:'||!cabe(u.hostname)){out.recusados.push(u.hostname.slice(0,100));return r.abort('blockedbyclient')}
    if(fase==='preenchido'||!le&&fase!=='enviando'){out.bloqueados++;return r.abort('blockedbyclient')}
    if(fase==='enviando'&&(!le||u.origin+u.pathname===destino)){
      // Um envio só, para o endereço que a pessoa viu.
      if(out.saiu||u.origin+u.pathname!==destino){out.bloqueados++;return r.abort('blockedbyclient')}
      out.saiu=true}
    if(p.paginas){const v=p.paginas[(q.method()==='POST'?'POST ':'')+u.origin+u.pathname];if(v?.para&&!cabe(new URL(v.para).hostname)){out.recusados.push(new URL(v.para).hostname);return r.abort('blockedbyclient')}return v?r.fulfill({status:v.status||200,headers:{'content-type':v.tipo||'text/html; charset=utf-8',...(v.nome?{'content-disposition':`attachment; filename="${v.nome}"`}:{})},body:v.corpo||''}):r.fulfill({status:404,contentType:'text/plain',body:''})}
    return r.continue()})
  const lidos={}
  const pode=async url=>{
    const u=new URL(url);if(!cabe(u.hostname)||u.protocol!=='https:')throw new Para('dominio',u.hostname)
    if(lidos[u.origin]===undefined){
      abrindo=true;const t=await ctx.newPage().then(async x=>{try{const r=await x.goto(u.origin+'/robots.txt',{waitUntil:'commit',timeout:15000});return r.status()>=500?'User-agent: *\nDisallow: /':r.status()>=400?'':(await r.body()).toString('utf8').slice(0,200000)}catch(e){return /ERR_ABORTED|download/i.test(e.message)?'':null}finally{await x.close()}}).catch(()=>null);abrindo=false
      if(t===null)throw new Para('fora',u.hostname)
      lidos[u.origin]=t}
    if(!robos(lidos[u.origin],u.pathname+u.search))throw new Para('robos',u.hostname)}
  const parou=async()=>{
    const u=new URL(page.url());if(u.protocol==='chrome-error:'||!cabe(u.hostname))throw new Para(out.recusados.length?'dominio':'fora',out.recusados.at(-1)||'')
    if(await page.evaluate(()=>!!document.querySelector('iframe[src*="captcha" i],iframe[src*="challenges.cloudflare.com"],[class*="captcha" i],#challenge-form')))throw new Para('verificacao',u.hostname)}
  const vai=async url=>{await pode(url);let r;try{r=await page.goto(url,{waitUntil:'domcontentloaded',timeout:25000})}catch(e){if(baixou||/Download is starting/i.test(e.message))return null;const fora=out.recusados.at(-1);throw new Para(fora?'dominio':'fora',fora||'')}
    if(r&&[401,403,429].includes(r.status()))throw new Para('recusou',String(r.status()));await page.waitForLoadState('networkidle',{timeout:4000}).catch(()=>{});await parou();await pode(page.url());return r}
  const resposta=await vai(p.url);if(resposta)out.status=resposta.status()
  const alvo=async nome=>{for(const papel of ['link','button','tab']){const l=page.getByRole(papel,{name:nome,exact:true});if(await l.count())return l.first()}throw new Para('alvo',nome)}
  for(const nome of p.cliques||[]){
    const l=await alvo(nome),ligacao=await l.evaluate(e=>e.closest('a[href]')?.href||'')
    if(p.modo==='baixar'&&nome===p.cliques.at(-1)){if(ligacao)await pode(ligacao);const espera=page.waitForEvent('download',{timeout:12000}).catch(()=>null);await l.click();baixou=await espera||baixou;break}
    // Ligação é aberta como endereço, com as mesmas conferências. Botão só mexe na página: gravar está bloqueado.
    if(/^https?:/.test(ligacao))await vai(ligacao);else{await l.click();await page.waitForLoadState('networkidle',{timeout:3000}).catch(()=>{});await parou()}}
  const ve=()=>page.evaluate(()=>{const visivel=e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>1&&r.height>1&&s.visibility!=='hidden'&&+s.opacity>.05},nome=e=>(e.getAttribute('aria-label')||e.innerText||e.value||'').trim().replace(/\s+/g,' ').slice(0,100)
    return {titulo:document.title.slice(0,200),texto:document.body?.innerText.slice(0,20000)||'',ligacoes:[...document.querySelectorAll('a[href]')].filter(visivel).slice(0,60).map(a=>({nome:nome(a),url:a.href.slice(0,400)})).filter(a=>a.nome),
      campos:[...document.querySelectorAll('input:not([type=hidden]):not([type=submit]):not([type=button]),select,textarea')].filter(visivel).slice(0,40).map(e=>({rotulo:(e.labels?.[0]?.innerText||e.getAttribute('aria-label')||e.placeholder||e.name||'').trim().slice(0,100),tipo:e.type,obrigatorio:e.required})),
      botoes:[...document.querySelectorAll('button,input[type=submit]')].filter(visivel).slice(0,30).map(nome).filter(Boolean)}})
  if(p.modo==='baixar'){
    if(!baixou)throw new Para('download');const s=await baixou.createReadStream(),L=[];let n=0
    for await(const c of s){n+=c.length;if(n>p.maximo)throw new Para('grande');L.push(c)}
    const b=Buffer.concat(L);out.arquivo={nome:baixou.suggestedFilename().slice(0,120),bytes:b.length,corpo:b.toString('base64')}
  }else if(p.modo==='preparar'||p.modo==='enviar'){
    const b=page.getByRole('button',{name:p.botao,exact:true});if(await b.count()!==1)throw new Para('alvo',p.botao)
    // O formulário é o do botão. Senha, cartão e arquivo ficam com a pessoa.
    const f=await b.evaluate(e=>{const f=e.form||e.closest('form');if(!f)return null;const u=new URL(e.getAttribute('formaction')||f.getAttribute('action')||location.href,location.href);return {acao:u.origin+u.pathname,metodo:(e.getAttribute('formmethod')||f.method||'get').toUpperCase(),campos:[...f.elements].filter(c=>c.name).map(c=>[c.name,c.type,c.type==='hidden'?c.value.length>0:'']),sensivel:[...f.elements].some(c=>c.type==='password'||c.type==='file'||/^cc-|one-time-code/.test(c.autocomplete||''))}})
    if(!f)throw new Para('formulario');if(f.sensivel)throw new Para('sensivel');const u=new URL(f.acao);if(u.protocol!=='https:'||!cabe(u.hostname))throw new Para('dominio',u.hostname)
    destino=f.acao;fase='preenchido'
    for(const [rotulo,valor] of Object.entries(p.campos)){
      let c=page.getByLabel(rotulo,{exact:true});if(!await c.count())c=page.getByPlaceholder(rotulo,{exact:true});if(await c.count()!==1)throw new Para('campo',rotulo)
      const tipo=await c.evaluate(e=>e.tagName==='SELECT'?'select':e.type);if(['password','file','hidden'].includes(tipo))throw new Para('sensivel')
      try{if(tipo==='select')await c.selectOption({label:String(valor)});else if(['checkbox','radio'].includes(tipo))await c.setChecked(valor===true||/^(sim|true)$/i.test(String(valor)));else await c.fill(String(valor))}catch{throw new Para('campo',rotulo)}}
    const cheio=await b.evaluate(e=>[...(e.form||e.closest('form')).elements].filter(c=>c.name&&c.type!=='hidden'&&c.type!=='submit').map(c=>[c.name,['checkbox','radio'].includes(c.type)?c.checked:c.value]))
    out.formulario={acao:f.acao,metodo:f.metodo,impressao:createHash('sha256').update(JSON.stringify([page.url().split('?')[0],f,cheio,p.botao])).digest('hex')}
    if(p.modo==='enviar'){
      if(out.formulario.impressao!==p.impressao)throw new Para('mudou')
      await avisa('FECHA');await page.waitForTimeout(300);page.on('response',r=>{if(out.saiu&&!respondeu&&r.url().startsWith(destino)){respondeu=true;avisa('ABRE').catch(()=>{})}})
      fase='enviando';await b.click({noWaitAfter:true});for(let i=0;i<40&&!out.saiu;i++)await page.waitForTimeout(100)
      if(!out.saiu)throw new Para('nao_enviou');await page.waitForLoadState('networkidle',{timeout:15000}).catch(()=>{});fase='ler';out.pagina=await ve();out.url=page.url();out.captura=(await page.screenshot({type:'jpeg',quality:60})).toString('base64')
      if(page.url().startsWith('chrome-error:'))throw new Para('fora')
    }else out.captura=(await page.screenshot({type:'jpeg',quality:60,clip:{x:0,y:0,width:1000,height:Math.min(3000,await page.evaluate(()=>document.documentElement.scrollHeight))},fullPage:true})).toString('base64')
  }else{out.pagina=await ve();if(p.modo==='capturar')out.captura=(await page.screenshot({type:'jpeg',quality:60,clip:{x:0,y:0,width:1000,height:Math.min(3000,await page.evaluate(()=>document.documentElement.scrollHeight))},fullPage:true})).toString('base64')}
  out.url??=page.url();out.ok=true
}catch(e){out.erro=e instanceof Para?e.erro:'pagina';out.motivo=e instanceof Para?e.motivo:String(e.message||e).split('\n')[0].slice(0,160)}
finally{await browser.close().catch(()=>{})}
out.recusados=[...new Set(out.recusados)].slice(0,20);process.stdout.write(JSON.stringify(out)+'\n')
