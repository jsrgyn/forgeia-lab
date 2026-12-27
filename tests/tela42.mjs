import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {abrir,sobra} from './ui.mjs'
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell',args:process.env.PONTE?[`--host-resolver-rules=MAP 127.0.0.1:4232 127.0.0.1:${process.env.PONTE}`]:[]})
try {
 const page=await browser.newPage({viewport:{width:390,height:844}})
 page.setDefaultTimeout(8000)
 await page.goto('http://127.0.0.1:4232/')
 await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption('Lia')
 const button=name=>page.getByRole('button',{name,exact:true})
 await abrir(page,'Entrada de incidentes')
 const row=page.locator('article').filter({hasText:/painel · ERR_LOCAL · Encaminhado · 2 recebimento/}).first()
 await row.waitFor()
 const code=(await row.innerText()).match(/D[0-9]{6}/)[0]
 assert.ok(await sobra(page)<=0)
 await abrir(page,'Minha fila');await page.getByRole('link',{name:'Tudo',exact:true}).click()
 await page.getByLabel('Buscar por código, texto, setor, agente ou pessoa').fill(code);await page.locator('tr[data-id=demanda-'+code+']').waitFor()
 await abrir(page,'Suporte')
 await page.getByLabel('Buscar por código ou texto').fill(code);await page.locator('tr[data-id='+code+']').waitFor()
 await abrir(page,'Operação')
 await abrir(page,'Fábrica ao vivo')
 // A lista de demandas mora em Atividades, já conferida acima. A cena abre sem rolagem lateral.
 await page.getByText('Sincronizado com a fábrica.').waitFor();await page.getByRole('region',{name:'Linha do tempo'}).waitFor();assert.ok(await sobra(page)<=0)
 console.log(code,'Recepções, Minha fila, Suporte e escritório em 390 px OK')
} finally { await browser.close() }
