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
  await abrir(page,'Central MCP')
  const name='tela-'+Date.now()
  await page.locator('select[name=mode]').selectOption('build')
  await page.getByLabel('Nome do servidor').fill(name)
  await click('Criar rascunho')
  const card=page.getByRole('article',{name:name+' · Rascunho'})
  await card.waitFor()
  await card.locator('.tecnico summary').click()
  for(const width of [390,1280]){
    await page.setViewportSize({width,height:844})
    await card.locator('.tecnico summary').scrollIntoViewIfNeeded()
    assert(await sobra(page)<=0)
    await page.screenshot({path:'.local/tmp/tela60-'+width+'.png'})
  }
  await card.getByRole('button',{name:'Revisar, testar e conectar'}).click()
  await page.getByText(/Autoaprovação recusada/).waitFor()
  console.log('MCP Builder OK',name)
}finally{await browser.close()}
