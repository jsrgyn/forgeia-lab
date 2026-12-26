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
  await abrir(page,'Central de APIs')
  const name='tela-'+Date.now()
  await page.getByLabel('Nome da conexão').fill(name)
  await page.getByLabel('Autorizar rede local').check()
  await page.getByLabel('Motivo do acesso local').fill('Teste visual da loja local')
  const check=async width=>{
    await page.setViewportSize({width,height:844})
    assert(await sobra(page)<=0)
    await page.getByRole('heading',{name:'Central de APIs',level:2}).scrollIntoViewIfNeeded()
    await page.screenshot({path:'.local/tmp/tela59-'+width+'.png'})
  }
  await check(390)
  await click('Criar conexão')
  await click('Testar conexão')
  assert.match(await page.getByRole('status',{name:'Teste da conexão'}).innerText(),/Situação\s+200/)
  await click('Importar contrato')
  await page.getByText('Operações de Loja fictícia').waitFor()
  await page.getByLabel(/listarProdutos/).check()
  await check(390)
  await check(1280)
  await click('Ativar como revisor')
  await page.getByText(/Autoaprovação recusada/).waitFor()
  console.log('Central de APIs OK',name,'390 e 1280 px')
}finally{await browser.close()}
