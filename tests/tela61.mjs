import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {abrir,sobra} from './ui.mjs'
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try {
  const page=await browser.newPage({viewport:{width:390,height:844}})
  await page.route('**/*',r=>new URL(r.request().url()).origin==='http://127.0.0.1:4232'?r.continue():r.abort())
  page.setDefaultTimeout(10000)
  const click=name=>page.getByRole('button',{name,exact:true}).click()
  await page.goto('http://127.0.0.1:4232/')
  await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption('Ana')
  await abrir(page,'Gateway de IA')
  const name='sim-'+Date.now()
  await page.getByText('Provedores e orçamento').click()
  await page.locator('input[name=name]').fill(name)
  await click('Cadastrar simulador')
  await page.getByRole('button',{name:'Desativar '+name}).waitFor()
  await page.locator('select[name=primary]').selectOption({label:name+' · ativo'})
  await page.locator('textarea[name=prompt]').fill('Material fictício de Aurora')
  await click('Enfileirar pedido')
  await page.getByRole('heading',{name:'texto · Na fila'}).waitFor()
  await page.waitForTimeout(2000)
  await click('Atualizar estado')
  await page.getByRole('heading',{name:'texto · Concluído'}).waitFor()
  await page.getByText('Proveniência e custo').click()
  for(const width of [390,1280]){
    await page.setViewportSize({width,height:844})
    await page.getByText('Proveniência e custo').scrollIntoViewIfNeeded()
    assert(await sobra(page)<=0)
    await page.screenshot({path:'.local/tmp/tela61-'+width+'.png'})
  }
  await click('Aprovar como revisor')
  await page.getByRole('alert').last().waitFor()
  console.log('Gateway de IA OK',name)
}finally{await browser.close()}
