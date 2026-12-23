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
  await click('Revisão de texto')
  await page.locator('textarea[name=text]').fill('Ana enviou a proposta para voce tambem.')
  await click('Revisar texto')
  await page.locator('input[name=reason]').first().fill('Acento confirmado')
  await page.getByRole('button',{name:'Registrar decisão'}).first().click()
  await page.getByText('Ana enviou a proposta para você tambem.',{exact:true}).waitFor()
  await page.locator('select[name=decision]').selectOption('rejeitar')
  await page.locator('input[name=reason]').fill('Exemplo de rejeição')
  await click('Registrar decisão')
  await page.getByText('rejeitar · Exemplo de rejeição',{exact:true}).waitFor()
  await click('Gerar versão')
  await page.locator('blockquote').first().waitFor()
  for(const width of [390,1280]){
    await page.setViewportSize({width,height:844})
    await page.getByText('Acentuação',{exact:true}).first().scrollIntoViewIfNeeded()
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
    await page.screenshot({path:'.local/tmp/tela62-'+width+'.png'})
  }
  console.log('Revisão parcial, histórico e tom OK')
}finally{await browser.close()}
