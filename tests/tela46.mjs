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
 await abrir(page,'Serviços e Git')
 await page.locator('select[name=provider]').selectOption('Wiki')
 await button('Consultar').click()
 await page.getByText(/Artigo privado · local:manual/).waitFor()
 await button('Próxima página').click()
 await page.getByText(/Artigo 3 · local:manual/).waitFor()
 assert.ok(await sobra(page)<=0)
 console.log('Wiki autorizada, origem e paginação em 390 px OK')
} finally { await browser.close() }
