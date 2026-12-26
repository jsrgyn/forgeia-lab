import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {abrir,sobra,aceita} from './ui.mjs'
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try {
 const page=await browser.newPage({viewport:{width:390,height:844}})
 await aceita(page)
 page.setDefaultTimeout(8000)
 await page.goto('http://127.0.0.1:4232/')
 await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption('Ana')
 const button=name=>page.getByRole('button',{name,exact:true})
 await abrir(page,'Bancos de dados')
 await page.locator('select[name=engine]').selectOption('PostgreSQL')
 const alias='consulta-'+Date.now()
 await page.locator('input[name=alias]').fill(alias)
 await button('Registrar perfil').click()
 const card=page.locator('article').filter({hasText:alias})
 await card.getByRole('button',{name:'Testar conexão'}).click()
 await page.getByText(/Somente leitura/).first().waitFor()
 await card.getByRole('button',{name:'Consultar amostra'}).click()
 await card.getByRole('cell',{name:/A\*\*\*/}).first().waitFor()
 assert.ok(await sobra(page)<=0)
 await button('Revogar '+alias).click()
 await card.waitFor({state:'detached'})
 console.log('Cadastro, teste, consulta mascarada e revogação em 390 px OK')
} finally { await browser.close() }
