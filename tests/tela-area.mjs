import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {abrir,sobra} from './ui.mjs'
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try {
  const page=await browser.newPage({viewport:{width:390,height:844}})
  const external=[]
  await page.route('**/*',r=>{if(new URL(r.request().url()).origin==='http://127.0.0.1:4232')return r.continue();external.push(r.request().url());return r.abort()})
  page.setDefaultTimeout(90000)
  const click=name=>page.getByRole('button',{name,exact:true}).click()
  const login=async who=>{await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption(who);await page.getByRole('button',{name:'Conta de '+who.split('@')[0],exact:true}).waitFor()}
  await page.goto('http://127.0.0.1:4232/')
  await login(process.argv[6]||'Lia')
  const [n,title,trigger,check]=process.argv.slice(2)
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  await abrir(page,(title==='Interoperabilidade'?title:title==='Jurídico'?'Kit Jurídico':'Kit de '+title))
  await page.getByRole('heading',{name:(title==='Interoperabilidade'?title:title==='Jurídico'?'Kit Jurídico':'Kit de '+title),exact:true}).first().waitFor()
  if(trigger)await page.getByRole('button',{name:trigger,exact:true}).first().click()
  const target=page.getByText(check,{exact:true}).first()
  await target.waitFor({timeout:15000}).catch(async e=>{console.error(await page.getByRole('alert').allTextContents(),errors);throw e})
  for(const w of [390,1280]){
    await page.setViewportSize({width:w,height:844})
    await target.evaluate(el=>el.scrollIntoView({block:'center'}))
    await page.screenshot({path:'.local/tmp/tela'+n+'-'+w+'.png'})
    assert.ok(await sobra(page)<=0)
  }
  assert.deepEqual(errors,[])
  assert.deepEqual(external,[])
  console.log(title,'OK 390 e 1280')
}finally{await browser.close()}
