import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {abrir,aceita,sobra} from './ui.mjs'
// Etapa 68 pela tela (depois de tests/devkit68.py): kit ativo, documentação pela versão e captura do navegador isolado.
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try {
  const page=await browser.newPage({viewport:{width:390,height:844}})
  await page.route('**/*',r=>new URL(r.request().url()).origin==='http://127.0.0.1:4232'?r.continue():r.abort())
  page.setDefaultTimeout(60000)
  await aceita(page)
  const click=name=>page.getByRole('button',{name,exact:true}).click()
  const result=()=>page.getByRole('article',{name:'Resultado'})
  await page.goto('http://127.0.0.1:4232/')
  await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption('Lia')
  await abrir(page,'Kit de Programação')
  await page.getByRole('article',{name:'Téo'}).getByText(/Kit: Programação · Téo v\d+ · Ativo · Agente: Téo agente · Persona efetiva: Téo/).waitFor()
  await page.getByRole('article',{name:'Ada'}).getByText(/Persona efetiva: Ada/).waitFor()
  await page.getByRole('form',{name:'Consultar documentação'}).getByRole('button').click()
  await result().getByText('1.4.0',{exact:true}).first().waitFor()
  await result().getByText(/cliente\.buscar\(codigo\)/).first().waitFor()
  await click('Testar página no navegador isolado')
  const img=result().getByRole('img',{name:'Captura do teste de navegador'})
  await img.waitFor()
  assert((await img.evaluate(i=>i.naturalWidth))===390)
  for(const width of [390,1280]){
    await page.setViewportSize({width,height:900})
    await img.scrollIntoViewIfNeeded()
    assert(await sobra(page)<=0,'rolagem horizontal em '+width)
    await page.screenshot({path:'.local/tmp/tela68-'+width+'.png'})
  }
  console.log('Tela do kit de Programação OK: Téo e Ada ativos, documentação 1.4.0 e captura do navegador isolado em 390 e 1280 px')
}finally{await browser.close()}
