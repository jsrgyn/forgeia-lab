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
  await click('Estúdio de imagem')
  const title='Círculos no oceano '+Math.random().toString(36).slice(2,7)
  await page.locator('textarea[name=brief]').fill(title)
  await page.locator('input[name=noPerson]').check()
  await page.locator('input[name=rights]').check()
  await click('Gerar peça')
  await page.locator('select[name=piece] option:checked').filter({hasText:title}).waitFor({state:'attached'})
  await page.locator('select[name=instruction]').selectOption('aplicar marca')
  await click('Aplicar edição')
  await page.getByText(/marca Aurora/).waitFor()
  await click('Ver imagem')
  const image=page.getByAltText(title)
  await image.waitFor()
  assert(await image.evaluate(el=>el.naturalWidth===1080))
  for(const width of [390,1280]){
    await page.setViewportSize({width,height:844})
    await image.scrollIntoViewIfNeeded()
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
    await page.screenshot({path:'.local/tmp/tela63-'+width+'.png'})
  }
  console.log('Estúdio OK',title)
}finally{await browser.close()}
