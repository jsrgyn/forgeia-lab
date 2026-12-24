// Etapa 83 · Personalidades: ficha, matriz, avaliação, roteamento e escritório em 390, 850x390, 800 e 1280 px.
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try{
 const page=await browser.newPage()
 const origin='http://127.0.0.1:4232'
 const errors=[]
 page.on('pageerror',e=>errors.push(e.message))
 page.on('console',m=>{if(m.type()==='error')errors.push(m.text())})
 page.on('response',r=>{if(r.status()>=400)errors.push(r.status()+' '+r.url())})
 await page.route('**/*',r=>new URL(r.request().url()).origin===origin?r.continue():r.abort())
 await page.goto(origin)
 const click=name=>page.getByRole('button',{name,exact:true}).click()
 await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption('Ana')
 await click('Administração')
 await click('Personalidades e especializações')
 await page.getByRole('heading',{name:'Personalidades e especializações'}).waitFor()
 await page.getByRole('heading',{name:/^DBA Multiplataforma · Especialização · Ativo/}).waitFor()
 await page.getByRole('tab',{name:'Avaliação e roteamento'}).click()
 await page.getByLabel('Exercício').selectOption('mysql57-otimizacao')
 await page.getByLabel('Agente avaliado').selectOption({label:'André DBA'})
 await click('Avaliar em base descartável')
 const nota=page.getByRole('heading',{name:/^Nota 100\/100/})
 await nota.waitFor()
 await click('Escolher especialista')
 const escolhido=page.getByRole('heading',{name:/^Escolhido: André DBA/})
 await escolhido.waitFor()
 await page.getByRole('tab',{name:'Matriz'}).click()
 await page.getByLabel(/Filtrar por agente/).fill('André')
 await page.getByRole('cell',{name:'consultas lentas'}).first().waitFor()
 for(const [width,height] of [[390,850],[850,390],[800,850],[1280,850]]){
   await page.setViewportSize({width,height})
   await page.screenshot({path:`.local/tmp/perfis83-${width}x${height}.png`})
   assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width)
 }
 await page.getByRole('tab',{name:'Fichas'}).click()
 await page.getByRole('article',{name:'Ficha André DBA'}).waitFor()
 // Escritório virtual mostra a ficha profissional.
 await click('Operação')
 await click('Fábrica ao vivo')
 await page.getByLabel('Buscar agente').fill('André DBA')
 const andre=page.getByRole('button',{name:/André DBA/}).first()
 await andre.waitFor({timeout:15000})
 await andre.click()
 await page.getByLabel('Ficha do agente').getByText(/Personalidade Analítico orientado a evidências/).waitFor()
 await page.screenshot({path:'.local/tmp/perfis83-escritorio.png'})
 assert.deepEqual(errors,[])
 console.log('Perfis, avaliação 100/100, roteamento, matriz, ficha e escritório OK em 390, 850x390, 800 e 1280')
}finally{await browser.close()}
