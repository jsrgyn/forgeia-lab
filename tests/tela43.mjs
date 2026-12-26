import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {abrir,sobra} from './ui.mjs'
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try {
 const page=await browser.newPage({viewport:{width:390,height:844}})
 page.setDefaultTimeout(8000)
 await page.goto('http://127.0.0.1:4232/')
 await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption('Ana')
 const button=name=>page.getByRole('button',{name,exact:true})
 await abrir(page,'Clientes da API')
 await page.locator('select[name=aud]').selectOption('forgeia-mcp')
 await page.locator('input[value=propose]').check()
 await page.getByText(/MCP · propor_agente · Analista .*Pendente/).first().waitFor()
 const name='local-'+Date.now()
 await page.locator('input[placeholder=painel-local]').fill(name)
 await button('Emitir acesso').click()
 await button('Revogar '+name).waitFor()
 const field=page.getByLabel('Credencial temporária')
 assert.ok(!await field.isVisible())
 await page.getByText(/Exibir credencial/).click()
 assert.ok((await field.inputValue()).length>=40)
 await button('Ocultar e descartar').click()
 assert.equal(await field.count(),0)
 await button('Revogar '+name).click()
 await button('Revogar '+name).waitFor({state:'detached'})
 assert.ok(await sobra(page)<=0)
 console.log('Proposta, emissão MCP, divulgação sob demanda, descarte e revogação em 390px OK')
} finally { await browser.close() }
