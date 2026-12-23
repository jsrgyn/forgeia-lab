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
  await click('Vídeo local')
  await page.locator('textarea[name=script]').fill('Caminhos de Aurora\nVeja o catálogo')
  await click('Montar vídeo')
  await page.getByRole('heading',{name:/Na fila · 6 s/}).waitFor()
  for(let n=0;n<10;n++){
    await page.waitForTimeout(800)
    await click('Atualizar montagem')
    if(await page.getByText('Ver miniatura e legendas').isVisible())break
  }
  await click('Ver miniatura e legendas')
  const image=page.getByAltText('Caminhos de Aurora')
  await image.waitFor()
  for(const width of [390,1280]){
    await page.setViewportSize({width,height:844})
    await image.scrollIntoViewIfNeeded()
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
    await page.screenshot({path:'.local/tmp/tela64-'+width+'.png'})
  }
  console.log('Vídeo local e legendas OK')
}finally{await browser.close()}
