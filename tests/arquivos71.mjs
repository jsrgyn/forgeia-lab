import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try {
  const page=await browser.newPage({viewport:{width:390,height:844}})
  const external=[]
  await page.route('**/*',r=>{if(new URL(r.request().url()).origin==='http://127.0.0.1:4232')return r.continue();external.push(r.request().url());return r.abort()})
  page.setDefaultTimeout(90000)
  const click=name=>page.getByRole('button',{name,exact:true}).click()
  const login=async who=>{await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption(who);await page.getByRole('button',{name:'Administração',exact:true}).waitFor()}
  await page.goto('http://127.0.0.1:4232/')
  await login('Lia')
  await click('Administração')
  const id=process.argv[2]
  assert.ok(id,'Informe o código SOC- da entrega agendada')
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  await click('Kit de Social & Conteúdo')
  await click('Ver arquivos de '+id)
  await page.getByLabel('PDF do e-book').waitFor({timeout:15000})
  assert.match(await page.getByLabel('PDF do e-book').innerText(),/5 páginas/)
  assert.equal(await page.locator('img[alt^="Card "]').count(),5)
  for(const w of [390,1280]){
    await page.setViewportSize({width:w,height:844})
    await page.getByText('Carrossel',{exact:true}).last().scrollIntoViewIfNeeded()
    assert.ok(await page.locator('img[alt^="Card "]').first().evaluate(img=>img.clientWidth>=240))
    await page.screenshot({path:'.local/tmp/audit71-'+w+'.png'})
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),w)
  }
  assert.deepEqual(errors,[])
  assert.deepEqual(external,[])
  console.log('OK',id)
}finally{await browser.close()}
