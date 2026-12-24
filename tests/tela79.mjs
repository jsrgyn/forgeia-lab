import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
const tag=process.argv[2]
assert.match(tag,/^[a-f0-9]{10}$/)
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try {
  const page=await browser.newPage()
  const origin='http://127.0.0.1:4232'
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  page.on('response',r=>{if(r.status()>=400)errors.push(r.status())})
  await page.route('**/*',r=>{
    if(new URL(r.request().url()).origin===origin)return r.continue()
    errors.push('externa')
    return r.abort()
  })
  await page.goto(origin)
  await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption('Lia')
  for(const name of ['Administração','Orquestração'])await page.getByRole('button',{name,exact:true}).click()
  const title='Campanha local '+tag
  const plans=page.getByRole('article',{name:'Plano '+title,exact:true})
  await plans.first().waitFor()
  assert.equal(await plans.count(),2)
  for(const plan of await plans.all()){
    assert.equal(await plan.getByRole('heading',{name:title+' · Entregue',exact:true}).count(),1)
    assert.equal(await plan.locator('progress').getAttribute('value'),'6')
    assert.equal(await plan.getByRole('list',{name:'Árvore do plano'}).locator(':scope > li').count(),6)
  }
  for(const width of [390,1280]){
    await page.setViewportSize({width,height:844})
    await plans.first().locator('h4').evaluate(el=>el.scrollIntoView({block:'center'}))
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width)
    await page.screenshot({path:'.local/tmp/campanha79-'+width+'.png'})
  }
  assert.deepEqual(errors,[])
  console.log('Dois planos entregues, seis tarefas por plano, 390 e 1280 px')
}finally{await browser.close()}
