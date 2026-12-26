import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {abrir,sobra} from './ui.mjs'
const b=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try{
 const p=await b.newPage({viewport:{width:390,height:844}})
 p.setDefaultTimeout(7000)
 const button=name=>p.getByRole('button',{name,exact:true})
 await p.goto('http://127.0.0.1:4232/')
 await p.getByLabel(/PERFIL LOCAL/).selectOption('Ana')
 await abrir(p,'Portabilidade')
 await p.getByText('Importar e comparar ZIP',{exact:true}).click()
 await p.getByLabel('Pacote assinado').setInputFiles(process.argv[2])
 await button('Prévia sem aplicação').click()
 await button('Aprovar e registrar versão').waitFor()
 assert.ok(await sobra(p)<=0)
 await button('Histórico de importações').click()
 await p.getByText(/Restaurar versão/).first().waitFor()
 console.log('Prévia e histórico no Chromium 390 OK')
}finally{await b.close()}
