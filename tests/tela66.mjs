import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {abrir,sobra,aceita} from './ui.mjs'
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try {
  const page=await browser.newPage({viewport:{width:390,height:844}})
 await aceita(page)
  await page.route('**/*',r=>new URL(r.request().url()).origin==='http://127.0.0.1:4232'?r.continue():r.abort())
  page.setDefaultTimeout(10000)
  const click=name=>page.getByRole('button',{name,exact:true}).click()
  await page.goto('http://127.0.0.1:4232/')
  await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption('Ana')
  await abrir(page,'Documentos locais')
  await page.locator('select[name=format]').selectOption('XLSX')
  await page.locator('input[name=values]').fill('8,13')
  await page.getByLabel('Texto anterior para revisão DOCX').fill('Rascunho inicial')
  await page.getByLabel('Texto proposto').fill('Resumo da entrega fictícia')
  await click('Gerar documento')
  await page.locator('article[data-aberto] .dados > div').filter({hasText:/^Valor guardado no arquivo\s*42$/}).waitFor({timeout:30000})
  for(const width of [390,1280]){
    await page.setViewportSize({width,height:844})
    await page.locator('article[data-aberto] .dados > div').filter({hasText:/^Valor guardado no arquivo\s*42$/}).scrollIntoViewIfNeeded()
    assert(await sobra(page)<=0)
    await page.screenshot({path:'.local/tmp/tela66-'+width+'.png'})
  }
  console.log('Planilha 42 OK')
}finally{await browser.close()}
