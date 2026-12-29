// Parte de tests/tela153.py: ponte pessoal ligada com o código do terminal, testada e desligada.
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {execFileSync,spawn} from 'node:child_process'
import {readFileSync} from 'node:fs'
import {acessivel,sobra} from './ui.mjs'
const name=process.argv[2],box='forgeia121-'+name,origin='https://127.0.0.1:'+readFileSync(`.local/share/33/instancias/${name}/porta`,'utf8').trim()
const docker=a=>execFileSync('docker',a,{encoding:'utf8',timeout:90000}).trim(),token=JSON.parse(docker(['exec',box+'-api-1','python','-B','convite.py'])).convite,PASS='Barco azul no cais'
const sql=q=>docker(['exec',box+'-db-1','psql','-XAtq','-U','postgres','-d','lab','-c',q])
const bridge=spawn('sh',['instancia','portal',name],{stdio:'ignore',detached:true}),browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'}),errors=[],bodies=[]
const page=await (await browser.newContext({ignoreHTTPSErrors:true,viewport:{width:1280,height:850}})).newPage();page.setDefaultTimeout(12000)
await page.addInitScript(()=>{try{localStorage.setItem('forgeia.formulario.inteiro','sim')}catch{}})
page.on('pageerror',e=>errors.push(e.message));page.on('response',async r=>{if(r.status()>=500)errors.push(r.status()+' '+r.url());if(r.url().includes('/api/'))bodies.push(await r.text().catch(()=>''))})
const press=(n,w=page)=>w.getByRole('button',{name:n,exact:true}).click(),ve=(t,w=page)=>w.getByText(t,{exact:false}).first().waitFor()
async function sizes(tag){for(const [width,height] of [[390,850],[800,850],[1280,850]]){await page.setViewportSize({width,height});await page.waitForTimeout(60);assert.ok(await sobra(page)<=0,`${tag}: rolagem em ${width}`);await page.screenshot({path:`.local/tmp/tela153-${tag}-${width}.png`,fullPage:true})}assert.deepEqual(await acessivel(page),[],tag)}
const abre=async()=>{for(const s of await page.locator('details:not([open]) > summary').filter({hasText:/Ver registro/}).all())await s.click()}
const oper=async(rot,w)=>{const s=w.locator('details.operacao:not([open]) > summary').filter({hasText:rot});if(await s.count())await s.first().click()}
const cartao=t=>page.locator('article,li').filter({has:page.getByText(t,{exact:false})}).filter({has:page.getByRole('button',{name:'Conferir conexão'})}).last()
const confirma=async(n,w)=>{await press(n,w);await press(n,page.getByRole('dialog'))}
try{
 for(let i=0;;i++)try{await page.goto(origin);break}catch(e){if(i>30)throw e;await page.waitForTimeout(400)}
 for(const [l,v] of [['Convite',token],['Nome completo','Marta Reis'],['E-mail','marta@example.invalid'],['Login','marta'],['Senha',PASS],['Repita a senha',PASS]])await page.getByLabel(l,{exact:true}).fill(v)
 await page.getByLabel('Repita a senha',{exact:true}).press('Enter');await page.getByLabel('Nome da fábrica',{exact:true}).fill('Fábrica Pomar');await page.getByLabel('Sua função no processo').selectOption('Produto');await press('Criar a primeira fábrica');await page.getByRole('heading',{level:1,name:'Início'}).waitFor();await page.waitForLoadState('networkidle').catch(()=>{})
 await page.goto(origin+'/inteligencia/modelos');await page.getByRole('heading',{name:'Conexões e modelos'}).waitFor();const c=page.locator('details.operacao').filter({hasText:'Ponte pessoal com Claude Code'}).first();await c.locator('summary').first().click()
 await ve('Leva só texto, um pedido por vez',c);await ve('Os termos da OpenAI proíbem',c);const f=c.locator('form').first();await f.locator('[name=codigo]').fill(process.env.CODIGO);await f.locator('[name=trabalhos]').check();await press('Ligar a ponte',f);await ve('leu os termos');await sizes('ligar');await f.locator('[name=aceite]').check();await press('Ligar a ponte',f);await ve('Ligada à sua conta')
 if(!await c.getAttribute('open').then(v=>v!==null))await c.locator('summary').first().click();await ve('Atende os testes e os trabalhos',c);await oper('Testar modelo',c);const b=c.locator('form').filter({has:page.locator('[name=texto]')});await b.locator('[name=texto]').fill('Bom dia?');await b.getByRole('button',{name:'Enviar pergunta',exact:true}).click();await ve('Bom dia da ponte',c);await ve('assinatura pessoal, sem valor informado',c.locator('.bancada'));await sizes('ligada')
 await confirma('Desligar a ponte',c);await ve('Ponte desligada da sua conta')
 assert.deepEqual(errors,[]);console.log('tela153 OK')
}catch(e){await page.screenshot({path:'.local/tmp/tela153-falha.png',fullPage:true}).catch(()=>{});console.log(page.url(),errors,await page.locator('.erro,[role=alert],[role=status]').allInnerTexts(),bodies.slice(-2).map(b=>b.slice(0,300)));throw e}finally{await browser.close();try{process.kill(-bridge.pid)}catch{}}
