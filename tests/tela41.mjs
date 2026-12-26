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
 await abrir(page,'Webhooks de saída')
 await button('Criar assinatura').click()
 await button('Enfileirar teste').first().click()
 await button('Enviar agora').first().click()
 await page.getByText(/Teste · Entregue/).first().waitFor()
 await button('Rotacionar segredo').first().click()
 await button('Encerrar assinatura').first().click()
 await page.waitForFunction(()=>!document.querySelector('.modulo > fieldset:disabled'))
 assert.ok(await sobra(page)<=0)
 console.log('Assinatura, teste, entrega, rotação e encerramento em 390px OK')
} finally { await browser.close() }
