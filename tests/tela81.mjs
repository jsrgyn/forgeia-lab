import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {abrir,aceita,escolhe,sobra} from './ui.mjs'
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try{
 const page=await browser.newPage()
 const origin='http://127.0.0.1:4232'
 const errors=[]
 page.on('pageerror',e=>errors.push(e.message))
 page.on('response',r=>{if(r.status()>=400)errors.push(r.status())})
 await aceita(page)
 await page.route('**/*',r=>new URL(r.request().url()).origin===origin?r.continue():r.abort())
 await page.goto(origin)
 await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption('Ana')
 const click=name=>page.getByRole('button',{name,exact:true}).click()
 await abrir(page,'Conhecimento · RAG')
 const name='jardim-'+Date.now().toString(36)
 await page.getByLabel('Alias único').fill(name)
 await escolhe(page.getByRole('form',{name:'Criar e testar base'}),'Agente autorizado','Rui agente')
 await click('Criar e testar base')
 await page.getByText(name,{exact:true}).first().waitFor({state:'attached',timeout:8000})
 const base=page.getByRole('article',{name:new RegExp(name)}).or(page.locator('article').filter({hasText:name})).first()
 await base.getByRole('button',{name:'Atualizar indexação'}).click()
 await base.getByRole('form',{name:'Buscar trechos'}).getByRole('button').last().click()
 const hit=page.getByText('O prazo de revisão das mudas é de quarenta dias.',{exact:true})
 await hit.waitFor()
 for(const width of [390,800,1280]){
   await page.setViewportSize({width,height:850})
   await hit.evaluate(el=>el.scrollIntoView({block:'center'}))
   await page.screenshot({path:'.local/tmp/rag81-'+width+'.png'})
   assert.ok(await sobra(page)<=0)
 }
 assert.deepEqual(errors,[])
 console.log(name,'recuperado em 390, 800 e 1280')
}finally{await browser.close()}
