// Primeiro acesso em instância descartável vazia, só com teclado, nos cinco tamanhos. Uso: . ./engine.sh; node tests/tela123.mjs <instância>
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {execFileSync,spawn} from 'node:child_process'
import {readFileSync} from 'node:fs'
import {sobra} from './ui.mjs'
const name=process.argv[2],box='forgeia121-'+name,origin='https://127.0.0.1:'+readFileSync(`.local/share/33/instancias/${name}/porta`,'utf8').trim()
const docker=(...a)=>execFileSync('docker',a,{encoding:'utf8',timeout:60000}).trim()
assert.equal(docker('inspect',box+'-api-1','--format','{{index .Config.Labels "forgeia.instancia"}}'),name,'não é instância descartável')
// O convite fica só na memória deste processo. O comando do terminal tem teste próprio.
const token=JSON.parse(docker('exec',box+'-api-1','python','-B','convite.py')).convite,PASS='Barco azul no cais'
const bridge=spawn('sh',['instancia','portal',name],{stdio:'ignore',detached:true}),browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try{
 const page=await (await browser.newContext({ignoreHTTPSErrors:true,viewport:{width:390,height:850}})).newPage(),errors=[],urls=[]
 page.setDefaultTimeout(12000);page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>urls.push(r.url()));page.on('dialog',d=>{errors.push('diálogo do navegador');d.dismiss()})
 for(let i=0;;i++)try{await page.goto(origin);break}catch(e){if(i>30)throw e;await page.waitForTimeout(400)}
 const title=t=>page.getByRole('heading',{level:1,name:t}).waitFor(),press=k=>page.keyboard.press(k)
 async function sizes(tag){
  for(const [width,height] of [[850,390],[800,850],[1280,850],[1920,1080],[390,850]]){
   await page.setViewportSize({width,height});assert.ok(await sobra(page)<=0,`${tag}: rolagem em ${width}`)
   await page.screenshot({path:`.local/tmp/tela123-${tag}-${width}x${height}.png`,fullPage:true})
  }
 }
 await title('Primeiro acesso');assert.equal(new URL(page.url()).pathname,'/primeiro-acesso')
 // A regra aparece antes de qualquer erro.
 assert.ok(await page.getByText(/^De 12 a 128 caracteres/).isVisible());assert.equal(await page.locator('.erro').count(),0);await sizes('primeiro')
 // Só teclado: Tab passa por campos e botões, Enter envia.
 await press('Tab');assert.equal(await page.evaluate(()=>document.activeElement.name),'convite')
 const type=async t=>{await page.keyboard.type(t);await press('Tab')}
 await type(token);await type('M');await type('marta');await type('Marta Reis');await page.keyboard.type('curta');await page.getByText('Curta: faltam 7 caracteres').waitFor()
 await press('Tab');assert.equal(await page.evaluate(()=>document.activeElement.getAttribute('aria-label')),'Mostrar senha');await press('Space');assert.equal(await page.locator('#campo-senha').getAttribute('type'),'text');await press('Space')
 await press('Tab');await page.keyboard.type('outra');await press('Enter')
 await page.getByText('Confira os campos marcados').waitFor();assert.equal(await page.locator('[aria-invalid=true]').count(),5);assert.equal(await page.evaluate(()=>document.activeElement.name),'nome');await sizes('erros')
 for(const [l,v] of [['Nome completo','Marta Reis'],['E-mail','marta@example.invalid'],['Login','Marta.Reis'],['Senha',PASS],['Repita a senha',PASS]])await page.getByLabel(l,{exact:true}).fill(v)
 await page.getByText('Boa',{exact:true}).waitFor()
 await page.getByLabel('Repita a senha',{exact:true}).press('Enter');await title('Boas-vindas, Marta');await sizes('boasvindas')
 await page.getByLabel('Nome da fábrica').fill('Fábrica Água Viva');await page.getByLabel('Sua função no processo').selectOption('Produto');await page.getByLabel('Nome da fábrica').press('Enter')
 await page.getByRole('navigation',{name:'Menu principal'}).or(page.getByRole('button',{name:'Abrir menu'})).first().waitFor();assert.equal(new URL(page.url()).pathname,'/')
 await page.locator('#rolagem').getByText('Fábrica Água Viva').first().waitFor();await sizes('painel')
 assert.equal(await page.getByText(/Convite/).count(),0)
 await page.getByRole('button',{name:'Conta de Marta Reis'}).click();await page.getByRole('button',{name:'Sair',exact:true}).click();await title('Entrar');assert.equal(new URL(page.url()).pathname,'/entrar')
 await page.goto(origin+'/primeiro-acesso');await title('Entrar');await sizes('entrar')
 await page.getByLabel('Login ou e-mail').fill('MARTA@example.invalid');await page.getByLabel('Senha',{exact:true}).fill('senha errada mesmo');await page.getByLabel('Senha',{exact:true}).press('Enter');await page.getByText('Login ou senha não conferem.').waitFor()
 await page.getByLabel('Senha',{exact:true}).fill(PASS);await page.getByRole('button',{name:'Entrar',exact:true}).click();await page.getByRole('navigation',{name:'Menu principal'}).or(page.getByRole('button',{name:'Abrir menu'})).first().waitFor()
 assert.ok(!urls.some(u=>u.includes(token)||decodeURIComponent(u).includes(PASS)),'segredo na URL');assert.deepEqual(errors,[]);console.log('tela123 OK')
}finally{await browser.close();try{process.kill(-bridge.pid)}catch{}}
