import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {abrir,sobra} from './ui.mjs'
// PONTE=porta usa outra ponte aberta, quando o portal da 4232 é de uma versão antiga.
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell',args:process.env.PONTE?[`--host-resolver-rules=MAP 127.0.0.1:4232 127.0.0.1:${process.env.PONTE}`]:[]})
const base='http://127.0.0.1:4232/'
const portrait={width:390,height:844}, landscape={width:844,height:390}
try{
 const p=await browser.newPage({viewport:portrait,hasTouch:true})
 const errors=[]
 p.on('pageerror',e=>errors.push(e.message))
 p.setDefaultTimeout(10000)
 const button=name=>p.getByRole('button',{name,exact:true})
 await p.goto(base)
 const login=p.waitForResponse(r=>r.url().endsWith('/session/Ana'))
 await p.getByLabel(/PERFIL LOCAL/).selectOption('Ana')
 const {csrf}=await (await login).json()
 await abrir(p,'Operação')
 const quadro=p.waitForResponse(r=>r.url().endsWith('/cena/Aurora')&&r.request().postDataJSON()?.op==='quadro')
 await abrir(p,'Fábrica ao vivo')
 const data=await (await quadro).json()
 await p.getByText('Sincronizado com a fábrica.').waitFor()
 // Em pé, no celular, começa pela lista.
 await p.locator('.mesas-lista').waitFor()
 const queue=async()=>Number(await p.locator('[data-queue]').textContent())
 const fila=await (await p.request.post(base+'api/admin/Aurora',{headers:{'Origin':base.slice(0,-1),'X-Lab':'1','X-CSRF':csrf},data:{area:'Fábrica ao vivo',op:'list',args:{}}})).json()
 assert.equal(await queue(),fila.work.filter(j=>j.state==='fila').length)
 // A cena e a lista antiga do servidor dão a mesma situação.
 assert.ok(data.mesas.length&&data.mesas.every(m=>fila.people.some(x=>x.id===m.id)||fila.cortes?.people>fila.people.length))
 await button('Desconectar').click()
 await p.getByText(/Sem conexão desde/).waitFor()
 await button('Reconectar').click()
 await p.getByText('Sincronizado com a fábrica.').waitFor()
 // Demonstração: só aqui, sempre com o aviso, e sem tocar na fábrica.
 const start=performance.now()
 await p.getByLabel('Exibição').selectOption('Demonstração')
 await p.getByRole('note').getByText('Nada aqui aconteceu na fábrica.',{exact:false}).waitFor()
 await p.getByText('100 agentes · página 1 de',{exact:false}).waitFor()
 assert.equal(await queue(),20)
 await button('Ver salas').click()
 const mesas=()=>p.locator('.desk').count(),primeira=await mesas();assert.ok(primeira>=48&&primeira<=72,primeira)
 await button('Próxima').click();await p.getByText('página 2 de',{exact:false}).waitFor();const segunda=await mesas();assert.equal(primeira+segunda,100)
 console.log('100 agentes em duas páginas, abrir e paginar ms',Math.round(performance.now()-start));await button('Anterior').click()
 await button('Ampliar').click()
 await p.locator('.desk').first().click()
 const ficha=p.getByRole('region',{name:'Ficha do agente'}),selected=await ficha.locator('h3').innerText()
 for(const viewport of [landscape,portrait,landscape]){
   await p.setViewportSize(viewport)
   assert.equal(await ficha.locator('h3').innerText(),selected)
   assert.equal(await p.locator('.piso').evaluate(el=>el.style.zoom),'1.2')
   assert.ok(await sobra(p)<=0)
 }
 await button('Fechar ficha').click()
 // Carga: cem agentes e rajadas seguidas, em tela cheia de mesas. Quadros por segundo contados pelo navegador e memória pelo depurador.
 await p.setViewportSize({width:1920,height:1080});await button('Mapa geral').click()
 const cdp=await p.context().newCDPSession(p),memoria=async()=>{await cdp.send('HeapProfiler.collectGarbage');return Math.round((await cdp.send('Runtime.getHeapUsage')).usedSize/1e5)/10}
 const quadros=s=>p.evaluate(s=>new Promise(ok=>{let n=0,pior=0,antes=performance.now();const fim=antes+s*1000;const bate=t=>{n++;pior=Math.max(pior,t-antes);antes=t;t<fim?requestAnimationFrame(bate):ok({fps:Math.round(n/s*10)/10,pior:Math.round(pior)})};requestAnimationFrame(bate)}),s)
 const m0=await memoria(),calmo=await quadros(5);for(let i=0;i<3;i++)await button('Simular rajada').click();const cheio=await quadros(10);await p.screenshot({path:'.local/tmp/tela35-rajada.png'})
 const clique=performance.now();await p.locator('.desk').nth(5).click();await ficha.waitFor();const resposta=Math.round(performance.now()-clique);await button('Fechar ficha').click();await p.waitForTimeout(12000);const m1=await memoria(),nos=(await cdp.send('Memory.getDOMCounters')).nodes
 console.log('CARGA',JSON.stringify({mesas:await mesas(),calmo,rajada:cheio,'900 fatos':true,'abrir ficha ms':resposta,'memória MB':[m0,m1],nos}))
 assert.ok(cheio.fps>=20,'quadros por segundo em rajada: '+cheio.fps);assert.ok(resposta<1500);assert.ok(m1<m0+40,`memória ${m0} → ${m1}`)
 // Fora da vista não anima.
 await p.setViewportSize(landscape);await p.waitForTimeout(300);assert.ok(await p.locator('.desk.freeze').count()>0)
 await button('Modo lista').click()
 await button('Reduzir movimento').click()
 assert.ok(await p.locator('[data-quieto]').count())
 await p.getByRole('button',{name:/TV · encerrar/}).click()
 await p.getByText('Agentes 100').waitFor()
 await p.setViewportSize({width:1920,height:1080})
 await p.getByText('Fila 20',{exact:true}).waitFor()
 const headers={'Origin':base.slice(0,-1),'X-Lab':'1','X-CSRF':csrf}
 const denied=await p.request.post(base+'api/backlog/Aurora',{headers,data:{action:'Consultar'}})
 assert.equal(denied.status(),401)
 const write=await p.request.post(base+'api/admin/Aurora',{headers,data:{area:'Pessoas e acesso',op:'invite',args:{subject:'Lia'}}})
 assert.equal(write.status(),401)
 const result=await p.request.post(base+'api/display/read',{headers,data:{}})
 assert.deepEqual(await result.json(),{agents:100,blocked:0,queue:20,demo:true})
 assert.equal((await p.request.post(base+'api/display/read',{headers,data:{op:'write'}})).status(),403)
 await p.screenshot({path:'.local/ciclo/tv35.png'})
 await p.goto(base)
  const code=await p.evaluate(async()=>{
    const login=await fetch('/api/session/Eva',{method:'POST',headers:{'X-Lab':'1','Content-Type':'application/json'},body:'{}'})
    const {csrf}=await login.json()
    async function post(body){
      const r=await fetch('/api/backlog/Boreal',{method:'POST',headers:{'Content-Type':'application/json','X-Lab':'1','X-CSRF':csrf},body:JSON.stringify(body)})
      if(!r.ok)throw Error(await r.text())
      return r.json()
    }
    const {items}=await post({action:'Consultar'})
    let n=650000
    while(items['D'+n])n++
    const code='D'+n
    const base={code,reason:'Ensaio do portal',evidence:'Filtro por nome fictício'}
    await post({...base,key:crypto.randomUUID(),action:'Cadastrar',content:{problema:'Busca incompleta',objetivo:'Encontrar Sol Verde',perfis:'Operador',fluxo:'Consultar Clientes',regras:'Ignorar caixa',referencias:'C001',prioridade:'Média',responsavel:'Eva'}})
    await post({...base,key:crypto.randomUUID(),action:'Especificar',expected:1})
    return code
  })
 await p.getByLabel(/PERFIL LOCAL/).selectOption('Bia')
 await abrir(p,'Minha fila')
 await p.locator('tr[data-id="demanda-'+code+'"]').getByRole('link').first().click()
 await button('Aprovar').click()
 await p.getByLabel('O que você conferiu').fill('Teste de rotação '+code)
 await p.setViewportSize(portrait);await p.waitForTimeout(200);assert.equal(await p.getByLabel('O que você conferiu').inputValue(),'Teste de rotação '+code)
 await p.setViewportSize(landscape)
 let count=0
 p.on('request',r=>{if(r.url().endsWith('atividades/Boreal')&&r.postDataJSON().op==='decidir')count++})
 p.once('dialog',d=>d.accept())
 await button('Confirmar · Aprovar').click()
 await p.getByRole('tab',{name:'Linha do tempo'}).click()
 await p.locator('ol.historico').getByText('Teste de rotação '+code,{exact:true}).waitFor()
 assert.equal(count,1)
 assert.deepEqual(errors,[])
 console.log(code,'Uma aprovação simulada, reconexão e TV OK')
}finally{await browser.close()}
