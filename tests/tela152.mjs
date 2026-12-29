// Parte de tests/tela152.py: guia, conexão com um servidor deste Mac, licença, memória, capacidades e pergunta na bancada.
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
async function sizes(tag){for(const [width,height] of [[390,850],[800,850],[1280,850]]){await page.setViewportSize({width,height});await page.waitForTimeout(60);assert.ok(await sobra(page)<=0,`${tag}: rolagem em ${width}`);await page.screenshot({path:`.local/tmp/tela152-${tag}-${width}.png`,fullPage:true})}assert.deepEqual(await acessivel(page),[],tag)}
const abre=async()=>{for(const s of await page.locator('details:not([open]) > summary').filter({hasText:/Ver registro/}).all())await s.click()}
const oper=async(rot,w)=>{const s=w.locator('details.operacao:not([open]) > summary').filter({hasText:rot});if(await s.count())await s.first().click()}
const cartao=t=>page.locator('article,li').filter({has:page.getByText(t,{exact:false})}).filter({has:page.getByRole('button',{name:'Conferir conexão'})}).last()
const confirma=async(n,w)=>{await press(n,w);await press(n,page.getByRole('dialog'))}
try{
 for(let i=0;;i++)try{await page.goto(origin);break}catch(e){if(i>30)throw e;await page.waitForTimeout(400)}
 for(const [l,v] of [['Convite',token],['Nome completo','Marta Reis'],['E-mail','marta@example.invalid'],['Login','marta'],['Senha',PASS],['Repita a senha',PASS]])await page.getByLabel(l,{exact:true}).fill(v)
 await page.getByLabel('Repita a senha',{exact:true}).press('Enter');await page.getByLabel('Nome da fábrica',{exact:true}).fill('Fábrica Pomar');await page.getByLabel('Sua função no processo').selectOption('Produto');await press('Criar a primeira fábrica');await page.getByRole('heading',{level:1,name:'Início'}).waitFor();await page.waitForLoadState('networkidle').catch(()=>{})
 // Sem servidor: o guia aparece e nada impede o uso da plataforma.
 await page.goto(origin+'/inteligencia/modelos?aba=modelos-locais');await page.getByRole('heading',{name:'Modelos locais'}).waitFor();await ve('Nenhum servidor cadastrado');await ve('A plataforma não instala programa nem baixa modelo');await ve('32 GB');await page.locator('summary').filter({hasText:/^Ollama$/}).click();await ve('Baixar um modelo',page.locator('details[open]').filter({hasText:'ollama'}).last());await sizes('guia')
 await page.goto(origin+'/inteligencia/modelos');await page.getByRole('heading',{name:'Conexões e modelos'}).waitFor()
 await page.getByRole('button',{name:'Cadastrar conexão…'}).click().catch(()=>{});const f=page.locator('form').filter({has:page.locator('[name=account]')});await f.locator('[name=provider]').selectOption('Ollama');await ve('na porta 11434',f);assert.equal(await f.locator('[name=teto]').count(),0);await f.locator('[name=account]').fill('mesa');await sizes('cadastro');await f.getByRole('button',{name:'Cadastrar',exact:true}).click();await ve('Ollama · mesa')
 await abre();let c=cartao('Ollama · mesa');await confirma('Conferir conexão',c);await ve('Verificada em')
 const libera=async(m,risco)=>{await abre();c=cartao('Ollama · mesa');await oper('Liberar modelo',c);const tr=c.getByRole('button',{name:'Trocar',exact:true});if(await tr.count())await tr.click();await c.getByLabel('Modelo',{exact:true}).first().fill(m);await page.locator('[role=option]').filter({hasText:m}).first().click();await c.locator('[name=origem]').fill('https://ollama.com/library/contrato');const l=c.locator('[name=licenca]');if(!await l.inputValue())await l.fill('Apache 2.0');if(risco)await ve('Aceito o risco de o Mac travar',c)}
 await libera('gigante:70b',true);await sizes('naocabe')
 await libera('bom:8b');await c.locator('[name=lido]').check();await c.getByLabel('Revisão',{exact:true}).check();await sizes('liberar');await press('Liberar',c);await ve('bom:8b liberado para Análise, Revisão')
 await abre();c=cartao('Ollama · mesa');await confirma('Conferir resposta',c.locator('.modelos-conexao li').first());for(const t=Date.now();;){await page.waitForTimeout(700);await page.reload();await page.getByRole('heading',{name:'Conexões e modelos'}).waitFor();await ve('Ollama · mesa');if(await page.getByText('respondeu em',{exact:false}).count())break;assert.ok(Date.now()-t<30000,'a conferência não terminou')}await ve('Pronta para agentes');await abre()
 await sizes('pronta');c=cartao('Ollama · mesa');await oper('Testar modelo',c);const b=c.locator('form').filter({has:page.locator('[name=texto]')});await b.locator('[name=texto]').fill('Quantas caixas cabem no barco?');await b.getByRole('button',{name:'Enviar pergunta',exact:true}).click();await ve('Pronto em',c.locator('.bancada'));await sizes('bancada')
 await page.goto(origin+'/inteligencia/modelos?aba=modelos-locais');await page.getByRole('heading',{name:'Modelos locais'}).waitFor();await abre();await ve('Liberado');await sizes('servidores')
 assert.deepEqual(errors,[]);console.log('tela152 OK')
}catch(e){await page.screenshot({path:'.local/tmp/tela152-falha.png',fullPage:true}).catch(()=>{});console.log(page.url(),errors,await page.locator('.erro,[role=alert],[role=status]').allInnerTexts(),bodies.slice(-2).map(b=>b.slice(0,300)));throw e}finally{await browser.close();try{process.kill(-bridge.pid)}catch{}}
