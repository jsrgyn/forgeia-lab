// Etapa 82 · tela de vínculos. Uso: node tests/tela82.mjs <alias de base ativa do Rui agente criada pela tela81>
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {abrir,aceita,sobra} from './ui.mjs'
const alias=process.argv[2]
assert.ok(alias,'Informe o alias impresso por tests/tela81.mjs')
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try{
 const page=await browser.newPage()
 const origin='http://127.0.0.1:4232'
 const errors=[]
 page.on('pageerror',e=>errors.push(e.message))
 page.on('response',r=>{if(r.status()>=400)errors.push(r.status()+' '+r.url())})
 await aceita(page)
 await page.route('**/*',r=>new URL(r.request().url()).origin===origin?r.continue():r.abort())
 await page.goto(origin)
 const click=(name,scope=page)=>scope.getByRole('button',{name,exact:true}).click()
 const as=async person=>{
   await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption(person)
   await abrir(page,'Conhecimento e RAG')
   await page.getByRole('heading',{name:'Conhecimento e RAG',level:2}).waitFor()
 }
 const card=()=>page.locator('article').filter({has:page.getByRole('heading',{name:new RegExp(alias)})})
 // Ana chega pela ficha do agente e cria vínculo com fonte obrigatória.
 await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption('Ana')
 await abrir(page,'Pessoas e agentes')
 await page.getByLabel('Buscar por nome, função ou setor').fill('Rui agente')
 await page.getByRole('row',{name:/^Rui agente /}).getByRole('link',{name:'Rui agente',exact:true}).click()
 await page.getByRole('link',{name:'Ver o conhecimento ligado a este agente'}).click()
 await page.getByRole('heading',{name:'Conhecimento e RAG',level:2}).waitFor()
 assert.match(await page.getByLabel('Filtrar agente').inputValue(),/./)
 await card().locator('input[name=mandatory][value="Mudas"]').check()
 await click('Enviar vínculo para revisão',card())
 await card().getByRole('button',{name:'Aprovar vínculo'}).last().waitFor()
 await card().getByRole('button',{name:'Aprovar vínculo'}).last().click()
 await page.getByRole('alert').waitFor()  // autora não aprova o próprio vínculo
 // Davi (Operações) aprova.
 await as('Davi')
 await card().getByRole('button',{name:'Aprovar vínculo'}).last().click()
 await card().getByRole('button',{name:'Revogar vínculo'}).last().waitFor()
 // Ana testa o contexto efetivo.
 await as('Ana')
 await card().getByText(/^Automático · \d+ bytes$/).waitFor()
 await card().getByRole('form',{name:'Testar contexto'}).getByRole('button').click()
 const proof=card().getByText(/fontes · \d+ bytes · .* impressão digital [0-9a-f]{64}/)
 await proof.waitFor()
 const text=await proof.textContent()
 assert.ok(!/quarenta/.test(text))
 for(const [width,height] of [[390,850],[850,390],[800,850],[1280,850]]){
   await page.setViewportSize({width,height})
   await proof.evaluate(el=>el.scrollIntoView({block:'center'}))
   await page.screenshot({path:`.local/tmp/rag82-${width}x${height}.png`})
   assert.ok(await sobra(page)<=0)
 }
 // Davi revoga e o contexto deixa de chegar.
 await as('Davi')
 await card().getByRole('button',{name:'Revogar vínculo'}).last().click()
 await card().getByText('Sem vínculo aprovado').waitFor()
 const unexpected=errors.filter(e=>!/^(403|409) /.test(e))
 assert.deepEqual(unexpected,[])
 console.log(alias,'vínculo criado, autora recusada, aprovado por Davi, contexto testado sem conteúdo exposto, revogado; 390, 850x390, 800, 1280',text)
}catch(e){console.log(await browser.contexts()[0].pages()[0].getByRole('alert').allInnerTexts(),(await browser.contexts()[0].pages()[0].locator('article').filter({hasText:alias}).allInnerTexts()).join('\n').slice(0,600));throw e}finally{await browser.close()}
