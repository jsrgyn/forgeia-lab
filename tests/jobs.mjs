import {JSDOM} from '../.local/render/node_modules/jsdom/lib/api.js'
import assert from 'node:assert/strict'
const url='http://127.0.0.1:4173/'
const dom=new JSDOM(await (await fetch(url)).text(),{url,runScripts:'outside-only'})
const w=dom.window
let cookie=''
w.fetch=async (path,opts)=>{
 console.log("request",path)
 const r=await fetch(new URL(path,url),{...opts,headers:{...opts.headers,Origin:url.slice(0,-1),Cookie:cookie}})
 if(r.headers.has('set-cookie'))cookie=r.headers.get('set-cookie').split(';')[0]
 console.log(path,r.status)
 return r
}
w.AbortSignal=AbortSignal
w.eval(await (await fetch(w.document.querySelector('script[type=module]').src)).text())
const wait=()=>new Promise(r=>setTimeout(r,1800))
await wait()
const select=w.document.querySelector('select')
const tick=()=>new Promise(r=>setTimeout(r,70))
async function click(label){
 const button=[...w.document.querySelectorAll('.queue button')].find(b=>b.textContent.startsWith(label))
 assert(button,label)
 button.click()
 await tick()
}
for(const user of ['Ana','Lia']){
 select.value=user
 select.dispatchEvent(new w.Event('change',{bubbles:true}))
 await wait()
 let queue=w.document.querySelector('.queue')
 assert.equal(queue.querySelectorAll('.ticket').length,4)
 if(user==='Ana'){
   await click('Minha fila')
   await click('D01')
   assert.match(queue.textContent,/Comparar versões/)
   assert.match(queue.textContent,/Devolver/)
   assert.match(queue.textContent,/Rejeitar/)
   await click('Aprovar')
   assert(queue.querySelector('input[name=reason]').required)
 }else{
   await click('D01')
   await wait()
   assert.match(queue.querySelector('.jobs').textContent,/Analista · concluído/)
   await click('D02')
   assert.match(queue.textContent,/QA-02 reprovado/)
   await click('D03')
   assert.match(queue.textContent,/D02/)
   await click('D04')
   assert.match(queue.textContent,/Regra ausente/)
   await wait()
   assert.match(queue.querySelector('.jobs').textContent,/Qual regra define/)
   await click('Responder em Regras')
   assert(queue.querySelector('input[name=regras]'))
   await click('Nova demanda')
   assert.equal(queue.querySelectorAll('form label').length,12)
 }
 console.log(user,'OK')
}
w.close()
