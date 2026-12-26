import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {abrir,sobra} from './ui.mjs'
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try{
 for(const user of ['Ana','Davi']){
 const page=await browser.newPage({viewport:{width:390,height:844}})
 page.setDefaultTimeout(7000)
 await page.goto('http://127.0.0.1:4232/')
 await page.getByLabel(/PERFIL LOCAL/).selectOption(user)
 if(user!=='Davi'){await page.getByRole('button',{name:'Conta de '+user}).waitFor();await page.goto('http://127.0.0.1:4232/sistema/recuperacao');await page.getByText('Recuperação pede a função Operações no processo.').waitFor();console.log(user,'sem acesso, com o motivo');await page.close();continue}
 const req=page.waitForResponse(r=>r.url().endsWith('/admin/Aurora')&&r.request().postDataJSON().area==='Recuperação')
 await abrir(page,'Recuperação')
 const response=await req
 assert.equal(response.status(),user==='Davi'?200:403)
 if(user==='Davi'){
   await page.getByText('Central de recuperação').waitFor()
   const result=await response.json()
   assert.equal(result.status.environment,'simulation')
   assert.ok(!result.status.volume&&!result.status.ref)
   assert.ok(await sobra(page)<=0)
 }
 console.log(user,response.status())
 await page.close()
 }
}finally{await browser.close()}
