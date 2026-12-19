import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try{
 for(const user of ['Ana','Davi']){
 const page=await browser.newPage({viewport:{width:390,height:844}})
 page.setDefaultTimeout(7000)
 await page.goto('http://127.0.0.1:4232/')
 await page.getByLabel(/PERFIL LOCAL/).selectOption(user)
 await page.getByRole('button',{name:'Administração',exact:true}).click()
 const req=page.waitForResponse(r=>r.url().endsWith('/admin/Aurora')&&r.request().postDataJSON().area==='Recuperação')
 await page.getByRole('button',{name:'Recuperação',exact:true}).click()
 const response=await req
 assert.equal(response.status(),user==='Davi'?200:403)
 if(user==='Davi'){
   await page.getByText('Central de recuperação').waitFor()
   const result=await response.json()
   assert.equal(result.status.environment,'simulation')
   assert.ok(!result.status.volume&&!result.status.ref)
   assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
 }
 console.log(user,response.status())
 await page.close()
 }
}finally{await browser.close()}
