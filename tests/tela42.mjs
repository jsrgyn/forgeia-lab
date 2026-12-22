import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try {
 const page=await browser.newPage({viewport:{width:390,height:844}})
 page.setDefaultTimeout(8000)
 await page.goto('http://127.0.0.1:4232/')
 await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption('Lia')
 const button=name=>page.getByRole('button',{name,exact:true})
 await button('Administração').click()
 await button('Entrada de incidentes').click()
 const row=page.locator('article').filter({hasText:/painel · ERR_LOCAL · Encaminhado · 2 recebimento/}).first()
 await row.waitFor()
 const code=(await row.innerText()).match(/D[0-9]{6}/)[0]
 assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
 await button('Minha fila').click()
 await page.locator('[data-code='+code+']').waitFor()
 await button('Suporte').click()
 await page.locator('[data-code='+code+']').waitFor()
 await button('Operação').click()
 await button('Fábrica ao vivo').click()
 await page.locator('.office p').filter({hasText:code}).first().waitFor()
 console.log(code,'Recepções, Minha fila, Suporte e escritório em 390 px OK')
} finally { await browser.close() }
