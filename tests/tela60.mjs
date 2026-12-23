import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try {
  const page=await browser.newPage({viewport:{width:390,height:844}})
  await page.route('**/*',r=>new URL(r.request().url()).origin==='http://127.0.0.1:4232'?r.continue():r.abort())
  page.setDefaultTimeout(10000)
  const click=name=>page.getByRole('button',{name,exact:true}).click()
  await page.goto('http://127.0.0.1:4232/')
  await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption('Ana')
  await click('Administração')
  await click('Central MCP')
  const name='tela-'+Date.now()
  await page.locator('select[name=mode]').selectOption('build')
  await page.getByLabel('Nome do servidor').fill(name)
  await click('Criar rascunho')
  await page.getByRole('heading',{name:name+' · Rascunho'}).waitFor()
  await page.getByText('Manifesto do Builder').click()
  for(const width of [390,1280]){
    await page.setViewportSize({width,height:844})
    await page.getByText('Manifesto do Builder').scrollIntoViewIfNeeded()
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
    await page.screenshot({path:'.local/tmp/tela60-'+width+'.png'})
  }
  await click('Revisar, testar e conectar')
  await page.getByText(/Autoaprovação recusada/).waitFor()
  console.log('MCP Builder OK',name)
}finally{await browser.close()}
