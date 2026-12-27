import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {abrir,sobra} from './ui.mjs'
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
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
 const office=p.waitForResponse(r=>r.url().endsWith('/admin/Aurora')&&r.request().postDataJSON()?.area==='Fábrica ao vivo')
 await abrir(p,'Fábrica ao vivo')
 const data=await (await office).json()
 await p.getByText(/Sincronizado/).waitFor()
 const queue=async()=>Number(await p.locator('[data-queue]').textContent())
 assert.equal(await queue(),data.work.filter(j=>j.state==='fila').length)
 await button('Desconectar').click()
 await p.getByText(/quadro congelado/).waitFor()
 await button('Reconectar').click()
 await p.getByText(/Sincronizado/).waitFor()
 const start=performance.now()
 await p.getByLabel('Exibição').selectOption('Demonstração')
 assert.equal(await queue(),data.demo.filter(a=>a.state==='Esperando fila').length)
 assert.equal(data.demo.length,100)
 await button('Abrir mapa').tap()
 assert.equal(await p.locator('.desk').count(),12)
 await button('Próxima').click()
 await p.getByText('Exemplo 13',{exact:true}).waitFor()
 console.log('100 agentes, 12 mesas, abrir e paginar ms',Math.round(performance.now()-start))
 await button('Ampliar').click()
 await p.locator('.desk').first().click()
 const selected=await p.locator('.sheet h3').innerText()
 for(const viewport of [landscape,portrait,landscape]){
   await p.setViewportSize(viewport)
   assert.equal(await p.locator('.sheet h3').innerText(),selected)
   assert.equal(await p.locator('.rooms').evaluate(el=>el.style.zoom),'1.2')
   console.log(await p.evaluate(()=>[innerWidth,document.documentElement.scrollWidth,...[...document.querySelectorAll('body *')].filter(e=>e.getBoundingClientRect().right>innerWidth&&!e.closest('.plan')).slice(0,5).map(e=>e.outerHTML.slice(0,90))]))
   assert.ok(await sobra(p)<=0)
 }
 await button('Fechar ficha').click()
 await button('Modo lista').click()
 await button('Reduzir movimento').click()
 assert.ok(await p.locator('.office.freeze').count())
 const cdp=await p.context().newCDPSession(p)
 console.log('Heap JS em bytes',(await cdp.send('Runtime.getHeapUsage')).usedSize)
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
