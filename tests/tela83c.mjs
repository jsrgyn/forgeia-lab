// Etapa 83 · tela do conector Google: conexões da bateria google83, etapas, atribuição e acesso efetivo, sem tráfego externo.
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try{
 const page=await browser.newPage()
 const origin='http://127.0.0.1:4232'
 const errors=[],outside=[]
 page.on('pageerror',e=>errors.push(e.message))
 page.on('console',m=>{if(m.type()==='error')errors.push(m.text())})
 page.on('response',r=>{if(r.status()>=400)errors.push(r.status()+' '+r.url())})
 await page.route('**/*',r=>{const u=new URL(r.request().url());if(u.origin===origin)return r.continue();outside.push(u.href);return r.abort()})
 await page.goto(origin)
 const click=name=>page.getByRole('button',{name,exact:true}).click()
 await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption('Ana')
 await click('Administração')
 await click('Integrações · Google Workspace')
 await page.getByRole('heading',{name:'Google Drive e Workspace'}).waitFor()
 const art=page.getByRole('article',{name:/^Conexão drive-/}).first()
 await art.waitFor()
 assert.ok(!/a1|r1|GOCSPX|secret/.test(await page.locator('main,body').first().innerText()))
 await art.getByText(/^Atribuir a agente/).click()
 await art.getByLabel('Acesso efetivo do agente').selectOption({label:'Rui agente'})
 await art.getByText(/nenhuma operação|Automático por tarefa ·/).first().waitFor()
 for(const [width,height] of [[390,850],[850,390],[800,850],[1280,850]]){
   await page.setViewportSize({width,height})
   await page.screenshot({path:`.local/tmp/google83-${width}x${height}.png`})
   assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),width)
 }
 assert.deepEqual(errors,[]);assert.deepEqual(outside,[])
 // Retorno do OAuth pela tela: endereço sem código, consentimento negado e estado que não confere são recusados.
 const alias='tela-'+Date.now().toString(36)
 await page.getByText('Nova conexão',{exact:true}).click()
 for(const [l,v] of [['Alias',alias],['Client ID OAuth','000000-laboratorio.apps.googleusercontent.com'],['Referência do segredo no cofre','cofre/google'],['URI de retorno (HTTPS)','https://retorno.invalid/google'],['ID da pasta raiz','raiz-ficticia']])await page.getByLabel(l,{exact:true}).first().fill(v)
 await page.getByLabel(/Servidor simulado/).fill('http://127.0.0.1:59999')
 await page.getByLabel(/^drive\.list · /).first().check()
 await click('Cadastrar')
 const mine=page.getByRole('article',{name:'Conexão '+alias,exact:true}),form=mine.getByRole('form',{name:'Concluir retorno '+alias})
 await mine.getByRole('button',{name:'Conectar (consentimento)'}).click()
 await mine.getByText(/Abra o consentimento/).waitFor()
 for(const [url,text] of [['https://retorno.invalid/google','não contém o código'],['https://retorno.invalid/google?error=access_denied','Consentimento recusado: access_denied']]){
  await form.getByRole('textbox').fill(url);await form.getByRole('button').click();await form.getByText(new RegExp(text)).waitFor()}
 await form.getByRole('textbox').fill('https://retorno.invalid/google?code=x&state=errado');await form.getByRole('button').click()
 await page.getByText('Estado OAuth inválido').waitFor()
 await mine.getByRole('button',{name:'Revogar',exact:true}).click()
 await mine.getByRole('heading',{name:/Revogada/}).waitFor()
 assert.deepEqual(outside,[])
 console.log('Conector: conexões sem token exposto, acesso efetivo e etapas em 390, 850x390, 800 e 1280, sem tráfego externo')
}finally{await browser.close()}
