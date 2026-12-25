// Apoio comum às telas 85+: navegador local, só origem 4232, erros de página coletados, larguras padrão.
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
export const origin='http://127.0.0.1:4232'
export async function start(){
 const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
 const ctx=await browser.newContext({acceptDownloads:true,viewport:{width:1280,height:850}})
 const page=await ctx.newPage(),errors=[],external=[]
 page.setDefaultTimeout(10000)
 page.on('pageerror',e=>errors.push(e.message))
 page.on('dialog',d=>d.accept())
 await page.route('**/*',r=>{const u=new URL(r.request().url());if(u.origin===origin||['blob:','data:'].includes(u.protocol))return r.continue();external.push(u.origin);return r.abort()})
 async function open(person,area){
  await page.goto(origin)
  await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption(person)
  await page.getByRole('button',{name:'Administração',exact:true}).click()
  await page.getByLabel('Localizar módulo').fill(area)
  await page.getByRole('navigation',{name:'Módulos'}).getByRole('button',{name:area,exact:true}).click()
  await page.locator('fieldset fieldset h2, fieldset section h2').filter({hasText:/./}).first().waitFor()
 }
 async function sizes(tag){
  for(const [width,height] of [[390,850],[850,390],[800,850],[1280,850]]){
   await page.setViewportSize({width,height})
   await page.screenshot({path:`.local/tmp/${tag}-${width}x${height}.png`})
   const extra=await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth)
   assert.ok(extra<=0,`rolagem horizontal de ${extra}px em ${width}`)
  }
 }
 async function done(name){assert.deepEqual(errors,[]);assert.deepEqual(external,[]);console.log(name+' OK')}
 return {browser,ctx,page,open,sizes,done,assert}
}
