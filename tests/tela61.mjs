import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {abrir,sobra,aceita,escolhe} from './ui.mjs'
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try {
  const page=await browser.newPage({viewport:{width:390,height:844}})
 await aceita(page)
  await page.route('**/*',r=>new URL(r.request().url()).origin==='http://127.0.0.1:4232'?r.continue():r.abort())
  page.setDefaultTimeout(10000)
  const click=name=>page.getByRole('button',{name,exact:true}).click()
  await page.goto('http://127.0.0.1:4232/')
  await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption('Ana')
  // O provedor da fila é uma conexão do tipo Simulador: o cadastro é um só.
  await abrir(page,'IA · Conexões')
  const name='sim-'+Date.now(),nova=page.locator('form').filter({has:page.locator('[name=account]')}).first()
  await nova.locator('[name=account]').fill(name);await nova.locator('[name=teto]').fill('50')
  await nova.getByRole('button',{name:'Cadastrar',exact:true}).click();await page.getByText('Simulador · '+name).first().waitFor()
  await abrir(page,'Gateway de IA')
  await page.getByRole('button',{name:'Desativar '+name}).waitFor()
  await escolhe(page,'Provedor principal',new RegExp('^'+name+' · ativo'),name) // com mais de 100 provedores, a lista vira busca
  await page.locator('textarea[name=prompt]').fill('Material fictício de Aurora')
  await click('Enfileirar pedido')
  await page.getByRole('heading',{name:'texto · Na fila'}).first().waitFor()
  await page.waitForTimeout(2000)
  await page.getByRole('button',{name:'Atualizar estado',exact:true}).first().click()
  await page.getByRole('heading',{name:'texto · Concluído'}).first().waitFor()
  await page.getByText('Proveniência e custo').first().click()
  for(const width of [390,1280]){
    await page.setViewportSize({width,height:844})
    await page.getByText('Proveniência e custo').first().scrollIntoViewIfNeeded()
    assert(await sobra(page)<=0)
    await page.screenshot({path:'.local/tmp/tela61-'+width+'.png'})
  }
  await page.getByRole('button',{name:'Aprovar como revisor',exact:true}).first().click()
  await page.getByRole('alert').last().waitFor()
  console.log('Gateway de IA OK',name)
}finally{await browser.close()}
