// Rotas, menu, busca, gaveta e status pelo navegador. Instância descartável em que tests/usuarios126.py já rodou.
// Uso: . ./engine.sh; node tests/tela127.mjs <instância>
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {execFileSync,spawn} from 'node:child_process'
import {readFileSync} from 'node:fs'
import {abrir,sobra} from './ui.mjs'
const name=process.argv[2],box='forgeia121-'+name,origin='https://127.0.0.1:'+readFileSync(`.local/share/33/instancias/${name}/porta`,'utf8').trim()
const docker=(...a)=>execFileSync('docker',a,{encoding:'utf8',timeout:60000}).trim(),sql=q=>docker('exec',box+'-db-1','psql','-XAtq','-U','postgres','-d','lab','-c',q)
assert.equal(docker('inspect',box+'-api-1','--format','{{index .Config.Labels "forgeia.instancia"}}'),name,'não é instância descartável')
sql('delete from login_tries')
// A pessoa que só monitora sai de usuarios126 com senha provisória vencida.
docker('exec','-e','O='+sql('select person from people where owner'),'-e','P='+sql("select person from people where login='monmonmon'"),box+'-api-1','python','-B','-c',`
import os,conta,senha
from catalog import connect,dict_row
with connect() as db:
    c=db.cursor(row_factory=dict_row);c.execute("SELECT set_config('lab.person',%s,true)",(os.environ['O'],));conta.store(c,os.environ['P'],senha.make('Vento leve na varanda'))
`)
const bridge=spawn('sh',['instancia','portal',name],{stdio:'ignore',detached:true}),browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'}),errors=[]
async function nova(largura=1280){
 const page=await (await browser.newContext({ignoreHTTPSErrors:true,viewport:{width:largura,height:850}})).newPage();page.setDefaultTimeout(12000)
 page.on('pageerror',e=>errors.push(e.message));page.on('console',m=>{if(m.type()==='error'&&/Content Security Policy/.test(m.text()))errors.push(m.text())})
 const title=t=>page.getByRole('heading',{level:1,name:t,exact:true}).waitFor(),path=()=>{const u=new URL(page.url());return u.pathname+u.search}
 const login=async(who,pass)=>{await page.getByLabel('Login ou e-mail').fill(who);await page.getByLabel('Senha',{exact:true}).fill(pass);await page.getByLabel('Senha',{exact:true}).press('Enter')}
 async function sizes(tag){for(const [width,height] of [[390,850],[850,390],[800,850],[1920,1080],[1280,850]]){await page.setViewportSize({width,height});await page.waitForTimeout(60);assert.ok(await sobra(page)<=0,`${tag}: rolagem em ${width}`);await page.screenshot({path:`.local/tmp/tela127-${tag}-${width}x${height}.png`})}}
 return {page,title,path,login,sizes}
}
try{
 const {page,title,path,login,sizes}=await nova()
 for(let i=0;;i++)try{await page.goto(origin+'/status');break}catch(e){if(i>30)throw e;await page.waitForTimeout(400)}
 // 1 · Status sem entrar: só a situação, com volta à plataforma.
 await title('Status');await page.getByText('Operacional',{exact:true}).first().waitFor();assert.equal(await page.getByText('Banco de dados').count(),0);await sizes('status-publico')
 // 2 · Caminhos: conhecido entrega a página, o resto é 404. Resposta com política restritiva.
 for(const [u,s] of [['/cadastros/usuarios',200],['/cadastros/usuarios/P123?aba=dados',200],['/nada',404],['/cadastros/nada',404],['/cadastros/usuarios/a/b',404],['/api/nada',404],['/assets/../server.js',404],['/%2e%2e/server.js',404]])assert.equal((await page.request.get(origin+u)).status(),s,u)
 // Quem erra o endereço no navegador lê o que houve e tem por onde voltar.
 {const p=await page.context().newPage();await p.goto(origin+'/cadastros/nada');await p.getByRole('heading',{name:'Este endereço não existe'}).waitFor();await p.getByRole('link',{name:'Ir para o início'}).click();await p.waitForURL(origin+'/**');assert.equal(new URL(p.url()).pathname==='/cadastros/nada',false);await p.close()}
 const csp=(await page.request.get(origin+'/')).headers()['content-security-policy'];assert.match(csp,/default-src 'none'/);assert.match(csp,/script-src 'self';/)
 // 3 · Endereço compartilhado: sem sessão vai ao login e volta à tela pedida, com os filtros.
 await page.goto(origin+'/trabalho/demandas?corte=paradas');await title('Entrar');await login('marta','Jardim calmo às sete');await title('Demandas');assert.equal(path(),'/trabalho/demandas?corte=paradas')
 await page.reload();await title('Demandas')
 // 4 · Voltar e avançar.
 await abrir(page,'Usuários');await title('Usuários');await abrir(page,'Estrutura');await title('Fábrica, escritórios e setores');await page.goBack();await title('Usuários');await page.goBack();await title('Demandas');await page.goForward();await title('Usuários')
 assert.equal(await page.evaluate(()=>document.activeElement.tagName),'H1','o foco começa no título')
 // 5 · Lista longa: menu, título e ação principal ficam à vista.
 await page.waitForFunction(()=>document.querySelectorAll('#rolagem tbody tr,#rolagem li').length>5);await page.setViewportSize({width:1280,height:420});await page.evaluate(()=>{const r=document.getElementById('rolagem');r.scrollTop=r.scrollHeight})
 assert.ok(await page.evaluate(()=>document.getElementById('rolagem').scrollTop)>0,'a lista rola')
 for(const l of [page.getByRole('heading',{level:1}),page.getByRole('button',{name:'Novo usuário',exact:true}),page.getByRole('navigation',{name:'Menu principal'})]){const b=await l.boundingBox();assert.ok(b.y>=0&&b.y<420,'fora da vista')}
 assert.equal(await page.evaluate(()=>scrollY),0);await page.setViewportSize({width:1280,height:850})
 // 6 · Só teclado: pular para o conteúdo, busca com setas, menu com Enter, categoria lembrada, menu em ícones.
 await page.goto(origin+'/');await title('Início');await page.keyboard.press('Tab');assert.equal(await page.evaluate(()=>document.activeElement.textContent),'Ir para o conteúdo');await page.keyboard.press('Enter');assert.equal(await page.evaluate(()=>document.activeElement.tagName),'H1')
 await page.keyboard.press('Control+k');const campo=page.getByRole('combobox',{name:'Buscar telas'});assert.ok(await campo.evaluate(e=>e===document.activeElement));await page.keyboard.type('suspender');await page.locator('[role=option]').first().waitFor();await sizes('busca')
 const ativa=()=>campo.getAttribute('aria-activedescendant'),uma=await ativa();assert.ok(await page.locator('#'+uma).count());await page.keyboard.press('Escape');assert.equal(await campo.getAttribute('aria-expanded'),'false');await page.keyboard.type('suspender');await page.keyboard.press('Enter');await title('Usuários')
 const menu=page.getByRole('navigation',{name:'Menu principal'}),cat=menu.getByRole('button',{name:'Conhecimento',exact:true});await cat.focus();await page.keyboard.press('Enter');assert.equal(await cat.getAttribute('aria-expanded'),'true');await page.reload();await title('Usuários');assert.equal(await cat.getAttribute('aria-expanded'),'true');assert.equal(await menu.getByRole('link',{name:'Usuários',exact:true}).getAttribute('aria-current'),'page')
 await page.getByRole('button',{name:'Recolher o menu'}).click();assert.ok((await menu.boundingBox()).width<90);await page.reload();await title('Usuários');assert.ok((await menu.boundingBox()).width<90,'lembra que ficou recolhido');await sizes('icones');await page.getByRole('button',{name:'Mostrar os nomes do menu'}).click()
 // 7 · Celular: gaveta por teclado, com o foco preso, Esc fecha.
 await page.setViewportSize({width:390,height:850});const abre=page.getByRole('button',{name:'Abrir menu'});await abre.focus();await page.keyboard.press('Enter');const gaveta=page.getByRole('dialog',{name:'Menu'});await gaveta.waitFor();await page.screenshot({path:'.local/tmp/tela127-gaveta.png'})
 for(let i=0;i<8;i++){await page.keyboard.press('Tab');assert.ok(await page.evaluate(()=>!!document.activeElement.closest('dialog')||document.activeElement===document.body),'o foco saiu da gaveta')}
 await page.keyboard.press('Escape');await gaveta.waitFor({state:'detached'});await abre.click();await gaveta.getByRole('link',{name:'Início',exact:true}).first().click();await title('Início');assert.equal(await gaveta.count(),0);await page.setViewportSize({width:1280,height:850})
 await sizes('inicio')
 // 8 · Aparência: claro e escuro mudam de fato e a escolha fica.
 const fundo=()=>page.evaluate(()=>getComputedStyle(document.body).backgroundColor);const tons=[]
 for(const v of ['Claro','Escuro']){await page.getByRole('button',{name:'Conta de Marta Reis'}).click();await page.getByLabel('Aparência').selectOption({label:v});tons.push(await fundo());await page.keyboard.press('Escape')}
 assert.notEqual(tons[0],tons[1]);await page.reload();await title('Início');assert.equal(await fundo(),tons[1]);await sizes('inicio-escuro')
 // 9 · Sem permissão a tela explica e o endereço fica.
 const m=await nova();await m.page.goto(origin+'/cadastros/usuarios');await m.title('Entrar');await m.login('monmonmon','Vento leve na varanda');await m.page.getByRole('heading',{name:'Você não tem acesso a esta tela'}).waitFor();await m.page.getByText(/Quem pode conceder: Marta Reis/).waitFor();assert.equal(m.path(),'/cadastros/usuarios');await m.sizes('sem-acesso')
 await m.page.goto(origin+'/');await m.title('Início');await m.sizes('inicio-monitor')
 // 10 · Executor parado: o atalho avisa e a página explica.
 docker('stop',box+'-worker-1')
 try{
  sql("update heartbeat set beat=now()-interval '40 seconds' where singleton");await page.goto(origin+'/cadastros/usuarios');await page.getByRole('link',{name:'Situação dos serviços: Com problema'}).waitFor();await title('Usuários');await page.screenshot({path:'.local/tmp/tela127-aviso.png'})
  await page.getByRole('link',{name:'Situação dos serviços: Com problema'}).click();await title('Status');await page.getByText(/Os agentes ficam parados e a fila espera/).waitFor();await sizes('status-parado')
 }finally{docker('start',box+'-worker-1')}
 await page.getByRole('link',{name:'Voltar à plataforma'}).click();await page.locator('#rolagem').waitFor()
 // 11 · O tamanho do que se baixa para a primeira tela.
 const js=await page.evaluate(()=>performance.getEntriesByType('resource').filter(x=>x.name.endsWith('.js')).reduce((n,x)=>n+x.decodedBodySize,0));assert.ok(js<1310705,js+' bytes')
 assert.deepEqual(errors,[]);console.log('tela127 OK')
}catch(e){let n=0;for(const x of browser.contexts())for(const p of x.pages())await p.screenshot({path:`.local/tmp/tela127-erro${n++}.png`}).catch(()=>{});throw e}finally{await browser.close();try{process.kill(-bridge.pid)}catch{}}
