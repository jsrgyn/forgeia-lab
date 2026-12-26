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
 await abrir(page,'Notificações')
 await page.locator('select[name=channel]').selectOption('WhatsApp')
 await page.locator('select[name=fallback]').selectOption('Interna')
 await page.locator('select[name=zone]').selectOption('UTC')
 await page.locator('input[name=summary]').check()
 await page.locator('input[name=reminder]').check()
 assert.ok(!await page.locator('input[name=consent]').isChecked())
 assert.ok(await sobra(page)<=0)
 console.log('Central pessoal, canais, fuso, consentimento e lembrete em 390px OK')
} finally { await browser.close() }
