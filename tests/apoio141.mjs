// Apoio dos ensaios em instância descartável: confere o rótulo, abre a ponte e o navegador e dá a cada pessoa a sua janela.
// A senha e o convite ficam só na memória do processo que chama.
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {execFileSync,spawn} from 'node:child_process'
import {readFileSync} from 'node:fs'
import {abrir,acessivel,emMarkdown,sobra} from './ui.mjs'
export const SIZES=[[390,850],[850,390],[800,850],[1920,1080],[1280,850]]
export function instancia(name){
 const pasta=`.local/share/33/instancias/${name}/`,box='forgeia121-'+name,env=readFileSync(pasta+'ambiente','utf8'),origin='https://127.0.0.1:'+readFileSync(pasta+'porta','utf8').trim()
 const docker=(a,input)=>execFileSync('docker',a,{encoding:'utf8',timeout:170000,input,maxBuffer:3e7}).trim(),sql=q=>docker(['exec',box+'-db-1','psql','-XAtq','-U','postgres','-d','lab','-c',q])
 assert.equal(docker(['inspect',box+'-api-1','--format','{{index .Config.Labels "forgeia.instancia"}}']),name,'não é instância descartável')
 return {name,box,env,origin,docker,sql,convite:()=>JSON.parse(docker(['exec',box+'-api-1','python','-B','convite.py'])).convite,python:(code,...e)=>docker(['exec','-i',...e.flatMap(x=>['-e',x]),box+'-api-1','python','-B','-'],code)}
}
export async function navegador(I,tag){
 const bridge=spawn('sh',['instancia','portal',I.name],{stdio:'ignore',detached:true}),browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'}),errors=[],abertas=[]
 async function janela(quem){
  const ctx=await browser.newContext({ignoreHTTPSErrors:true,acceptDownloads:true,viewport:{width:1280,height:850}}),page=await ctx.newPage();page.setDefaultTimeout(15000);await emMarkdown(page)
  // Antes de a ponte abrir, a página de erro do navegador também acusa; ela não é do portal.
  page.on('pageerror',e=>{if(!/'localStorage'.*Access is denied/.test(e.message))errors.push(quem+': '+e.message)});page.on('requestfailed',r=>{if(/arquivo|account|baixar/.test(r.url()))console.log('caiu',quem,r.url(),r.failure()?.errorText)});page.on('response',async r=>{const t=r.request().timing();if(t.responseStart>3000)console.log('lento',quem,Math.round(t.responseStart),r.url())});page.on('dialog',d=>{errors.push(quem+': diálogo do navegador');d.dismiss()});page.on('response',r=>{if(r.status()>=500)errors.push(quem+': '+r.status()+' '+r.url())});page.on('console',m=>{if(m.type()==='error'&&/Content Security|Refused/.test(m.text()))errors.push(m.text().slice(0,300))})
  page.on('request',r=>{const c=r.headers()['x-csrf'];if(c)W.csrf=c});const ficha=page.locator('.registro'),dlg=page.getByRole('dialog'),W={quem,ctx,page,ficha,dlg,
   vai:async p=>{for(let i=0;;i++)try{await page.goto(I.origin+p);return}catch(e){if(i>40)throw e;await page.waitForTimeout(400)}},
   abrir:n=>abrir(page,n),press:(n,o=page)=>o.getByRole('button',{name:n,exact:true}).first().click(),fill:(l,v,o=page)=>o.getByLabel(l,{exact:true}).first().fill(v),
   pick:(l,v,o=page)=>o.getByLabel(l,{exact:true}).first().selectOption({label:v}),title:(t,level=2)=>page.getByRole('heading',{level,name:t,exact:true}).first().waitFor(),
   // Lista curta: escolhe pelo começo do texto, depois que ela carregou.
   marca:async(l,t,o=ficha)=>{const c=o.getByLabel(l,{exact:true}).first();await c.locator('option:not([value=""])').filter({hasText:t}).first().waitFor({state:'attached'});await c.selectOption({label:(await c.locator('option:not([value=""])').allTextContents()).find(x=>x.startsWith(t))})},
   // A mesma sessão, direto no servidor: a recusa não pode depender do botão que a tela esconde.
   api:(rota,corpo={})=>page.evaluate(async([r,b,c])=>{const x=await fetch('/api/'+r,{method:'POST',headers:{'Content-Type':'application/json','X-Lab':'1','X-CSRF':c},body:JSON.stringify(b)});return {status:x.status,corpo:await x.json().catch(()=>null)}},[rota,corpo,W.csrf]),
   selo:t=>ficha.locator('.registro-topo .selo').getByText(t,{exact:true}).waitFor(),aba:n=>ficha.getByRole('tab',{name:n}).click(),botoes:()=>ficha.locator('.registro-topo .acoes button').allTextContents(),
   faz:async(n,o=ficha)=>{await W.press(n,o);await W.press(n,dlg);await dlg.waitFor({state:'detached'})},
   entra:async(login,senha)=>{await W.vai('/entrar');await W.fill('Login ou e-mail',login);await W.fill('Senha',senha);await page.getByLabel('Senha',{exact:true}).press('Enter')},
   // Primeira entrada com a senha provisória: a pessoa é levada a trocar.
   estreia:async(login,provisoria,senha)=>{await W.entra(login,provisoria);await page.locator('#campo-confirma').waitFor();await page.locator('#campo-senha').fill(senha);await page.locator('#campo-confirma').fill(senha);await page.locator('#campo-confirma').press('Enter');await page.locator('#rolagem').waitFor();await page.locator('#campo-confirma').waitFor({state:'detached'})},
   sizes:async nome=>{for(const [width,height] of SIZES){await page.setViewportSize({width,height});await page.waitForTimeout(80);await page.screenshot({path:`.local/tmp/${tag}-${nome}-${width}x${height}.png`});assert.ok(await sobra(page)<=0,`${nome}: rolagem lateral em ${width}`)}assert.deepEqual(await acessivel(page),[],nome)}}
  abertas.push(W);return W
 }
 const falha=async()=>{let n=0;for(const w of abertas){console.log(w.quem,w.page.url(),(await w.page.getByRole('alert').allInnerTexts().catch(()=>[])).join(' | ').slice(0,400));await w.page.screenshot({path:`.local/tmp/${tag}-erro${n++}.png`,fullPage:true}).catch(()=>{})}console.log(errors)}
 const fecha=async()=>{await browser.close();try{process.kill(-bridge.pid)}catch{}}
 return {browser,errors,janela,falha,fecha,abertas}
}
