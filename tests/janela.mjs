import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try {
 const p=await browser.newPage({viewport:{width:1200,height:860},locale:'pt-BR'})
 await p.goto('http://127.0.0.1:4188/')
 const today=new Intl.DateTimeFormat('sv-SE',{timeZone:'America/Sao_Paulo'}).format(new Date())
 async function act(action,user,deny=false){
   const button=p.getByRole('button',{name:'Confirmar · '+action,exact:true})
   const form=p.locator('form').filter({has:button})
   await form.locator('select').selectOption(user)
   await form.locator('[name=motivo]').fill('Teste local · '+action)
   if(action==='propor candidato'){
     await form.locator('[type=date]').fill(today)
     await form.locator('[type=checkbox]').check()
   }
   await Promise.all([p.waitForNavigation(),button.click()])
   const error=await p.locator('aside[role=alert]').innerText()
   if(deny)assert.match(error,/Papel/)
   else assert.equal(error,'')
 }
 const pointer=()=>p.locator('article').first().locator('code').last().innerText()
 const original=await pointer()
 await act('revisar manual','Eva',true)
 await act('revisar manual','Rui')
 await p.screenshot({path:'.local/janela08.png',fullPage:true})
 await act('propor candidato','Davi')
 await act('fechar janela','Davi')
 await act('regressão','Carla')
 assert.match(await p.locator('details[open]').innerText(),/Ran 8 tests/)
 await act('aceitar QA','Carla')
 await act('autorizar implantação','Davi')
 await act('publicar','Davi')
 assert.notEqual(await pointer(),original)
 await p.setViewportSize({width:390,height:844})
 assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
 await p.screenshot({path:'.local/publicada08.png',fullPage:true})
 await act('retornar','Davi')
 assert.equal(await pointer(),original)
 console.log('Tela OK · perfil incorreto recusado, seleção, QA, publicação e retorno',original)
} finally {await browser.close()}
