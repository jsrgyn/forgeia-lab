// Destino e chave de uma conexão: cadastro, recusas, conferência no servidor de modelos deste Mac, troca e revogação. Em instância descartável vazia.
// Uso: . ./engine.sh; node tests/tela145.mjs <instância>
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import http from 'node:http'
import {execFileSync,spawn} from 'node:child_process'
import {readFileSync} from 'node:fs'
import {acessivel,sobra} from './ui.mjs'
const name=process.argv[2],box='forgeia121-'+name,origin='https://127.0.0.1:'+readFileSync(`.local/share/33/instancias/${name}/porta`,'utf8').trim(),CHAVE='chave-DE-TESTE-de-tela-0145'
const docker=a=>execFileSync('docker',a,{encoding:'utf8',timeout:90000}).trim(),sql=q=>docker(['exec',box+'-db-1','psql','-XAtq','-U','postgres','-d','lab','-c',q])
assert.equal(docker(['inspect',box+'-api-1','--format','{{index .Config.Labels "forgeia.instancia"}}']),name,'não é instância descartável');assert.equal(sql('select count(*) from people'),'0','a instância precisa estar vazia')
const token=JSON.parse(docker(['exec',box+'-api-1','python','-B','convite.py'])).convite,PASS='Barco azul no cais'
const bridge=spawn('sh',['instancia','portal',name],{stdio:'ignore',detached:true}),browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'}),errors=[],bodies=[]
const mac=http.createServer((q,r)=>{r.setHeader('Content-Type','application/json');r.end(q.headers.authorization===undefined||q.headers.authorization==='Bearer '+CHAVE?'{"data":[{"id":"outro"}]}':'{}')})
let port=0;for(const p of [8080,8000,11434]){port=await new Promise(ok=>{mac.once('error',()=>ok(0));mac.listen(p,'127.0.0.1',()=>ok(p))});if(port)break}
assert.ok(port,'as três portas do Mac estão em uso')
const page=await (await browser.newContext({ignoreHTTPSErrors:true,viewport:{width:1280,height:850}})).newPage();page.setDefaultTimeout(12000)
page.on('pageerror',e=>errors.push(e.message));page.on('response',async r=>{if(r.status()>=500)errors.push(r.status()+' '+r.url());if(r.url().includes('/api/'))bodies.push(await r.text().catch(()=>''))})
const press=(n,w=page)=>w.getByRole('button',{name:n,exact:true}).click(),ve=t=>page.getByText(t,{exact:false}).first().waitFor(),ficha=t=>page.locator('.fichas article,.fichas li,.fichas > *').filter({hasText:t}).first()
async function sizes(tag){for(const [width,height] of [[390,850],[850,390],[800,850],[1920,1080],[1280,850]]){await page.setViewportSize({width,height});await page.waitForTimeout(60);assert.ok(await sobra(page)<=0,`${tag}: rolagem em ${width}`);await page.screenshot({path:`.local/tmp/tela145-${tag}-${width}x${height}.png`})}assert.deepEqual(await acessivel(page),[],tag)}
try{
 for(let i=0;;i++)try{await page.goto(origin);break}catch(e){if(i>30)throw e;await page.waitForTimeout(400)}
 for(const [l,v] of [['Convite',token],['Nome completo','Marta Reis'],['E-mail','marta@example.invalid'],['Login','marta'],['Senha',PASS],['Repita a senha',PASS]])await page.getByLabel(l,{exact:true}).fill(v)
 await page.getByLabel('Repita a senha',{exact:true}).press('Enter');await page.getByLabel('Nome da fábrica',{exact:true}).fill('Fábrica Pomar');await page.getByLabel('Sua função no processo').selectOption('Produto');await press('Criar a primeira fábrica');await page.getByRole('heading',{level:1,name:'Início'}).waitFor();await page.waitForLoadState('networkidle').catch(()=>{})
 await page.goto(origin+'/inteligencia/modelos?aba=conexoes');await ve('Uma conexão só envia pedido ao destino cadastrado nela')
 const cria=async(provedor,apelido)=>{await page.getByRole('button',{name:'Cadastrar conexão…'}).click();const f=page.locator('form').filter({has:page.locator('[name=account]')});await f.locator('[name=provider]').selectOption(provedor);await f.locator('[name=account]').fill(apelido);await f.locator('[name=model]').fill('modelo-x');await f.locator('[name=expires]').fill('2030-01-01');await f.getByRole('button',{name:'Configurar'}).click();await ve(apelido)}
 await cria('Compatível','conta-mac');await ve('Sem destino: nenhum pedido sai por esta conexão');await sizes('lista')
 // Endereço por número é recusado no campo; nada é gravado.
 const abre=async rot=>{for(const s of await page.locator('details:not([open]) > summary').filter({hasText:/Ver registro/}).all())await s.click();const s=page.locator('details.operacao:not([open]) > summary').filter({hasText:rot});if(await s.count())await s.first().click()}
 const f=page.locator('form').filter({has:page.locator('[name=valor]')}).first();await abre('Destino e chave');assert.equal(await f.locator('[name=valor]').getAttribute('type'),'password');assert.equal(await f.locator('[name=valor]').getAttribute('autocomplete'),'new-password')
 await f.locator('[name=nome]').fill('10.0.0.1');await f.locator('[name=valor]').fill(CHAVE);await f.getByRole('button',{name:'Guardar'}).click();await ve('Informe o nome público do servidor');assert.equal(sql('select count(*) from vault_secrets'),'0');await sizes('destino')
 // Servidor deste Mac, com chave: guarda, mostra só o fim e limpa o campo.
 await f.locator('[name=onde]').selectOption('mac');await f.locator('[name=servidor]').selectOption(String(port));await f.locator('[name=valor]').fill(CHAVE);await f.getByRole('button',{name:'Guardar'}).click();await ve('termina em '+CHAVE.slice(-4));await ve(`servidor de modelos deste Mac, porta ${port}`);assert.equal(await page.locator('[name=valor]').first().inputValue(),'','o campo guardou a chave');await sizes('guardada')
 await press('Conferir conexão');await press('Conferir conexão',page.getByRole('dialog'));await ve('O destino respondeu e a conexão está conferida');await ve('não apareceu na lista dele');await ve('Conferido em')
 await press('Revogar a chave');await press('Revogar a chave',page.getByRole('dialog'));await ve('Credencial revogada');assert.equal(sql("select count(*) from vault_secrets where cipher is not null"),'0')
 // Provedor conhecido: o endereço é fixo, e sem fornecedor aprovado nada sai.
 await cria('OpenAI','conta-aberta');await page.reload();await ve('conta-aberta');await abre('Destino e chave');const g=page.locator('form').filter({hasText:'api.openai.com'}).first();assert.equal(await g.locator('[name=nome]').count(),0);await g.locator('[name=valor]').fill(CHAVE);await g.getByRole('button',{name:'Guardar'}).click();await ve('Destino: api.openai.com · Credencial guardada')
 await page.getByRole('button',{name:'Conferir conexão'}).first().click();await press('Conferir conexão',page.getByRole('dialog'));await ve('Pedido não enviado. Destino sem cadastro de fornecedor');await sizes('recusada')
 // A chave não ficou na página, no navegador nem em resposta alguma.
 const left=await page.evaluate(()=>document.documentElement.outerHTML+JSON.stringify(localStorage)+JSON.stringify(sessionStorage));assert.ok(!left.includes(CHAVE)&&!bodies.join('').includes(CHAVE));assert.equal(sql(`select count(*) from admin_log where info::text like '%${CHAVE}%'`),'0');assert.deepEqual(errors,[]);console.log('tela145 OK')
}catch(e){await page.screenshot({path:'.local/tmp/tela145-falha.png'}).catch(()=>{});console.log(page.url(),errors);throw e}finally{mac.close();await browser.close();try{process.kill(-bridge.pid)}catch{}}
