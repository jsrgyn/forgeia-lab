import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {abrir,aceita,emMarkdown,sobra} from './ui.mjs'
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try {
 const page=await browser.newPage({viewport:{width:390,height:844}})
 page.setDefaultTimeout(8000)
 await aceita(page);await emMarkdown(page)
 await page.goto('http://127.0.0.1:4232/')
 await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption('Ana')
 const button=name=>page.getByRole('button',{name,exact:true})
 await abrir(page,'Regras')
 await abrir(page,'Biblioteca editorial')
 await button('Lado a lado').click()
 const field=page.getByRole('textbox',{name:'Markdown',exact:true})
 await field.fill('# Guia de ação\n<img src=x onerror=alert(1)>')
 const preview=page.locator('[aria-label="Prévia Markdown"]')
 assert.equal(await preview.locator('img').count(),0)
 assert.match(await preview.innerText(),/onerror/)
 for(const width of [390,1280]){
   await page.setViewportSize({width,height:844})
   assert.ok(await sobra(page)<=0)
 }
 assert.ok((await field.boundingBox()).x<(await preview.boundingBox()).x)
 console.log('Editor 390 e 1280px, prévia inerte e colunas OK')
} finally { await browser.close() }
