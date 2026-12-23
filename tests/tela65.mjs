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
  await click('Áudio local')
  await page.locator('textarea[name=text]').fill('Boas-vindas a Aurora')
  await click('Gerar áudio')
  await page.getByRole('heading',{name:'Na fila · Tonal v1'}).waitFor()
  for(let n=0;n<8;n++){
    await page.waitForTimeout(800)
    await click('Atualizar narração')
    if(await page.getByText('Transcrição · Boas-vindas a Aurora').isVisible())break
  }
  await page.getByText('Erro por palavra · 0%').waitFor()
  for(const width of [390,1280]){
    await page.setViewportSize({width,height:844})
    await page.getByText('Erro por palavra · 0%').scrollIntoViewIfNeeded()
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
    await page.screenshot({path:'.local/tmp/tela65-'+width+'.png'})
  }
  console.log('Tela de áudio OK')
}finally{await browser.close()}
