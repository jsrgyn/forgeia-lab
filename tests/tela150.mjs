// Parte de tests/tela150.py: chave digitada na tela, termos, conferência, modelo, resposta e recusas. A conversa é com o servidor de contrato.
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {execFileSync,spawn} from 'node:child_process'
import {readFileSync} from 'node:fs'
import {acessivel,sobra} from './ui.mjs'
const name=process.argv[2],K=JSON.parse(process.env.CHAVES),box='forgeia121-'+name,origin='https://127.0.0.1:'+readFileSync(`.local/share/33/instancias/${name}/porta`,'utf8').trim()
const docker=a=>execFileSync('docker',a,{encoding:'utf8',timeout:90000}).trim(),token=JSON.parse(docker(['exec',box+'-api-1','python','-B','convite.py'])).convite,PASS='Barco azul no cais'
const bridge=spawn('sh',['instancia','portal',name],{stdio:'ignore',detached:true}),browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'}),errors=[],bodies=[]
const page=await (await browser.newContext({ignoreHTTPSErrors:true,viewport:{width:1280,height:850}})).newPage();page.setDefaultTimeout(12000)
await page.addInitScript(()=>localStorage.setItem('forgeia.formulario.inteiro','sim'))
page.on('pageerror',e=>errors.push(e.message));page.on('response',async r=>{if(r.status()>=500)errors.push(r.status()+' '+r.url());if(r.url().includes('/api/'))bodies.push(await r.text().catch(()=>''))})
const press=(n,w=page)=>w.getByRole('button',{name:n,exact:true}).click(),ve=(t,w=page)=>w.getByText(t,{exact:false}).first().waitFor()
async function sizes(tag){for(const [width,height] of [[390,850],[800,850],[1920,1080],[1280,850]]){await page.setViewportSize({width,height});await page.waitForTimeout(60);assert.ok(await sobra(page)<=0,`${tag}: rolagem em ${width}`);await page.screenshot({path:`.local/tmp/tela150-${tag}-${width}.png`,fullPage:true})}assert.deepEqual(await acessivel(page),[],tag)}
const abre=async()=>{for(const s of await page.locator('details:not([open]) > summary').filter({hasText:/Ver registro/}).all())await s.click()}
const oper=async(rot,w)=>{const s=w.locator('details.operacao:not([open]) > summary').filter({hasText:rot});if(await s.count())await s.first().click()}
const cartao=t=>page.locator('article,li').filter({has:page.getByText(t,{exact:false})}).filter({has:page.getByRole('button',{name:'Conferir chave'})}).last()
const confirma=async(n,w)=>{await press(n,w);await press(n,page.getByRole('dialog'))}
try{
 for(let i=0;;i++)try{await page.goto(origin);break}catch(e){if(i>30)throw e;await page.waitForTimeout(400)}
 for(const [l,v] of [['Convite',token],['Nome completo','Marta Reis'],['E-mail','marta@example.invalid'],['Login','marta'],['Senha',PASS],['Repita a senha',PASS]])await page.getByLabel(l,{exact:true}).fill(v)
 await page.getByLabel('Repita a senha',{exact:true}).press('Enter');await page.getByLabel('Nome da fábrica',{exact:true}).fill('Fábrica Pomar');await page.getByLabel('Sua função no processo').selectOption('Produto');await press('Criar a primeira fábrica');await page.getByRole('heading',{level:1,name:'Início'}).waitFor();await page.waitForLoadState('networkidle').catch(()=>{})
 // Endereço antigo dos modelos leva para a tela única.
 await page.goto(origin+'/inteligencia/modelos?aba=perfis-de-modelo');await page.getByRole('heading',{name:'Conexões e modelos'}).waitFor();await ve('Uma conexão só envia pedido ao destino cadastrado nela')
 const cria=async(provedor,apelido,chave,teto='20')=>{await page.getByRole('button',{name:'Cadastrar conexão…'}).click().catch(()=>{});const f=page.locator('form').filter({has:page.locator('[name=account]')});await f.locator('[name=provider]').selectOption(provedor);await ve('O que '+provedor.replace(' Developer','')+'',f);await f.locator('[name=account]').fill(apelido);await f.locator('[name=valor]').fill(chave);assert.equal(await f.locator('[name=valor]').getAttribute('type'),'password');if(teto)await f.locator('[name=teto]').fill(teto);if(apelido==='principal')await sizes('cadastro');await f.getByRole('button',{name:'Cadastrar',exact:true}).click();await ve(provedor+' · '+apelido)}
 await cria('OpenAI','principal',K.ok);await abre();let c=cartao('OpenAI · principal')
 // Termos: uma pessoa só na instalação pode aprovar, com a exceção escrita.
 await oper('Conferir termos do fornecedor',c);await ve('única pessoa',c);await c.locator('[name=result]').selectOption('aprovar');await c.locator('[name=note]').fill('Li os termos de uso de dados');await press('Registrar decisão',c);await ve('Decisão registrada')
 await confirma('Conferir chave',c);await ve('O provedor aceitou a chave e informou');await ve('Verificada em')
 await abre();c=cartao('OpenAI · principal');await oper('Liberar modelo',c);const m=c.getByLabel('Modelo',{exact:true}).first();await m.fill('contrato');await page.getByRole('option',{name:/contrato-1/}).first().click();await c.locator('[name=preco_entrada]').fill('1');await c.locator('[name=preco_saida]').fill('2');await c.locator('[name=fonte]').fill('Página de preços de ensaio');await sizes('liberar');await press('Liberar',c);await ve('contrato-1 liberado para Análise')
 await abre();c=cartao('OpenAI · principal');await confirma('Conferir resposta',c);await ve('100 tokens de entrada e 20 de saída');await ve('Pronta para agentes');await sizes('pronta')
 // A mensagem certa para cada recusa.
 for(const [caso,texto,selo] of [['credencial','O provedor recusou a chave','Recusada'],['saldo','sem saldo','Sem saldo'],['limite','pediu para esperar','Limite atingido'],['indisponivel','não atendeu','Fora do ar']]){await cria('OpenAI','caso-'+caso,K[caso],'5');await confirma('Conferir chave',cartao('caso-'+caso));await ve(texto);await cartao('caso-'+caso).getByText(selo,{exact:true}).first().waitFor()}
 await sizes('recusas')
 const left=await page.evaluate(()=>document.documentElement.outerHTML+JSON.stringify(localStorage)+JSON.stringify(sessionStorage));for(const k of Object.values(K))assert.ok(!left.includes(k)&&!bodies.join('').includes(k),'a chave ficou no navegador');assert.deepEqual(errors,[]);console.log('tela150 OK')
}catch(e){await page.screenshot({path:'.local/tmp/tela150-falha.png',fullPage:true}).catch(()=>{});console.log(page.url(),errors);throw e}finally{await browser.close();try{process.kill(-bridge.pid)}catch{}}
