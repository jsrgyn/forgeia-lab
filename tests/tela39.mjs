import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {abrir,sobra,aceita} from './ui.mjs'
const b=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try{
 const p=await b.newPage({viewport:{width:390,height:844}})
 await aceita(p)
 p.setDefaultTimeout(8000)
 const button=name=>p.getByRole('button',{name,exact:true})
 await p.goto('http://127.0.0.1:4232/')
 await p.getByLabel(/PERFIL LOCAL/).selectOption('Ana')
 await abrir(p,'Central de integrações')
 const alias='teste-'+Date.now().toString(36)
 await p.getByLabel('Alias da instância').fill(alias)
 await p.getByLabel('Conta lógica').fill('conta-local')
 await p.getByLabel('Setor autorizado').selectOption('Requisitos')
 await button('Instalar desativada').click()
 const panel=p.locator('article').filter({has:p.locator('h4',{hasText:alias})}).last()
 const act=name=>panel.getByRole('button',{name,exact:true}).click()
 await act('Testar conexão')
 await act('Publicar leitura')
 await act('Consultar por alias')
 await p.getByText(/^Projects$/).first().waitFor()
 await act('Revogar')
 await panel.getByText(/Revogada/).waitFor()
 assert.ok(await sobra(p)<=0)
 console.log('Leitura e revogação em 390 OK',alias)
}finally{await b.close()}
