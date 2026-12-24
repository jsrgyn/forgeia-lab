import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try{
 const page=await browser.newPage()
 const origin='http://127.0.0.1:4232'
 const errors=[]
 page.on('pageerror',e=>errors.push(e.message))
 page.on('response',r=>{if(r.status()>=400)errors.push(r.status())})
 await page.route('**/*',r=>new URL(r.request().url()).origin===origin?r.continue():r.abort())
 await page.goto(origin)
 await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption('Ana')
 const click=name=>page.getByRole('button',{name,exact:true}).click()
 await click('Administração')
 await click('Conhecimento · RAG')
 await page.getByText('Assistente de configuração',{exact:true}).click()
 const name='jardim-'+Date.now().toString(36)
 await page.getByLabel('Alias único').fill(name)
 await page.getByLabel('Agente autorizado').selectOption({label:'Rui agente'})
 await click('Criar e testar base')
 await page.getByText(name,{exact:true}).first().waitFor({state:'attached',timeout:8000})
 await click('Atualizar indexação')
 await click('Buscar trechos')
 const hit=page.getByText('O prazo de revisão das mudas é de quarenta dias.',{exact:true})
 await hit.waitFor()
 for(const width of [390,800,1280]){
   await page.setViewportSize({width,height:850})
   await hit.evaluate(el=>el.scrollIntoView({block:'center'}))
   await page.screenshot({path:'.local/tmp/rag81-'+width+'.png'})
   assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width)
 }
 assert.deepEqual(errors,[])
 console.log(name,'recuperado em 390, 800 e 1280')
}finally{await browser.close()}
