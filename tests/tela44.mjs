import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {abrir,sobra,aceita,emMarkdown} from './ui.mjs'
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try {
 const page=await browser.newPage({viewport:{width:390,height:844}});await emMarkdown(page)
 await aceita(page)
 page.setDefaultTimeout(8000)
 await page.goto('http://127.0.0.1:4232/')
 await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption('Ana')
 const button=name=>page.getByRole('button',{name,exact:true})
 await abrir(page,'E-mail')
 const alias='movel-'+Date.now()
 await page.locator('input[name=alias]').fill(alias)
 await button('Adicionar conta').click()
 await page.locator('.modulo').getByLabel(/^Conta/).selectOption(alias)
 await page.getByLabel(/^Idioma/).selectOption('en')
 await page.getByLabel('Demanda',{exact:true}).fill('D01')
 await page.getByRole('button',{name:/Prévia da versão/}).click()
 const frame=page.frameLocator('iframe[title="Prévia móvel"]')
 await frame.getByText('Approval request · D01').waitFor()
 assert.ok(await frame.locator('body').evaluate(e=>e.scrollWidth<=e.clientWidth))
 assert.ok(await sobra(page)<=0)
 await button('Desativar conta').click()
 await page.waitForFunction(()=>!document.querySelector('.modulo > fieldset:disabled'))
 console.log('Conta, prévia en em 390px e desativação OK')
} finally { await browser.close() }
