// Usuários: criar, primeiro acesso, ficha, suspender com substituto, reativar, filtros e Minha conta. Instância em que tests/usuarios126.py já rodou.
// Uso: . ./engine.sh; node tests/tela126.mjs <instância>
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {execFileSync,spawn} from 'node:child_process'
import {readFileSync} from 'node:fs'
import {abrir,sobra} from './ui.mjs'
const name=process.argv[2],box='forgeia121-'+name,origin='https://127.0.0.1:'+readFileSync(`.local/share/33/instancias/${name}/porta`,'utf8').trim(),tag=Date.now().toString(36).slice(-5)
const docker=(...a)=>execFileSync('docker',a,{encoding:'utf8',timeout:60000}).trim(),sql=q=>docker('exec',box+'-db-1','psql','-XAtq','-U','postgres','-d','lab','-c',q)
assert.equal(docker('inspect',box+'-api-1','--format','{{index .Config.Labels "forgeia.instancia"}}'),name,'não é instância descartável')
sql('delete from login_tries')
const bridge=spawn('sh',['instancia','portal',name],{stdio:'ignore',detached:true}),browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'}),errors=[]
async function open(){
 const page=await (await browser.newContext({ignoreHTTPSErrors:true,viewport:{width:1280,height:850}})).newPage();page.setDefaultTimeout(12000);page.on('pageerror',e=>errors.push(e.message))
 for(let i=0;;i++)try{await page.goto(origin+'/entrar');break}catch(e){if(i>30)throw e;await page.waitForTimeout(400)}
 const press=(n,w=page)=>w.getByRole('button',{name:n,exact:true}).first().click(),fill=(l,v,w=page)=>w.getByLabel(l,{exact:true}).fill(v)
 const enter=async(who,pass)=>{await fill('Login ou e-mail',who);await fill('Senha',pass);await page.getByLabel('Senha',{exact:true}).press('Enter')}
 async function sizes(t){for(const [width,height] of [[390,850],[850,390],[800,850],[1920,1080],[1280,850]]){await page.setViewportSize({width,height});assert.ok(await sobra(page)<=0,`${t}: rolagem em ${width}`);await page.screenshot({path:`.local/tmp/tela126-${t}-${width}x${height}.png`})}}
 return {page,press,fill,enter,sizes}
}
try{
 const A=await open(),{page,press,fill,sizes}=A,abre=n=>page.getByRole('link',{name:n,exact:true}).click();await A.enter('marta','Jardim calmo às sete');await abrir(page,'Usuários');await page.getByRole('heading',{level:1,name:'Usuários'}).waitFor();assert.equal(new URL(page.url()).pathname,'/cadastros/usuarios')
 // 1 · Lista: página, busca sem acento, filtro e vazio.
 await page.getByText(/Página 1 de/).waitFor();await sizes('lista');await press('Próxima');await page.getByText(/Página 2 de/).waitFor();await fill('Buscar por nome, login ou e-mail','sá');await page.getByText('Mina Sá').waitFor();await fill('Buscar por nome, login ou e-mail','ninguém assim');await page.getByText('Nada encontrado').waitFor();await fill('Buscar por nome, login ou e-mail','')
 await page.getByLabel('Situação',{exact:true}).selectOption('Inativo');await page.getByText('Aldo Reis').waitFor();await page.getByLabel('Situação',{exact:true}).selectOption('todos')
 // 2 · Novo usuário: erro junto do campo, login sugerido, alcance e senha uma vez.
 await press('Novo usuário');await fill('Nome completo','Iara Souza '+tag);await page.getByLabel('E-mail',{exact:true}).focus();{const c=await page.getByLabel('Login',{exact:true}).elementHandle();await page.waitForFunction(e=>e.value.startsWith('iara.'),c)};await fill('E-mail','torto');await press('Criar usuário');await page.getByText('Escreva um e-mail completo',{exact:false}).waitFor()
 await fill('E-mail',`iara.${tag}@example.invalid`);await page.locator('#mais-fabrica').selectOption({label:'Fábrica Um'});await press('Incluir');await page.getByLabel('Função no processo').selectOption('Autoria');await page.getByLabel('Responsável por setor',{exact:true}).check();await press('Criar usuário');await page.getByText('Escolha o alcance de Responsável por setor',{exact:false}).waitFor()
 await page.getByLabel('Setor A',{exact:true}).check();await sizes('novo');const login=await page.getByLabel('Login',{exact:true}).inputValue();await press('Criar usuário');const secret=await page.locator('.segredo code').textContent();assert.match(secret,/^([a-z2-9]{5}-){3}[a-z2-9]{5}$/);{const b=await page.locator('.segredo code').boundingBox();assert.ok(b.y>0&&b.y+b.height<850,'senha fora da vista')}await sizes('senha');await press('Já entreguei');assert.equal(await page.locator('.segredo').count(),0)
 // 3 · A pessoa entra, troca a senha e vê o próprio menu.
 const B=await open();await B.enter(login,secret);await B.page.locator('#campo-confirma').waitFor();await B.page.locator('#campo-senha').fill('Vento leve na varanda');await B.page.locator('#campo-confirma').fill('Vento leve na varanda');await B.page.locator('#campo-confirma').press('Enter');await abrir(B.page,'Demandas');await B.page.getByRole('combobox',{name:'Buscar telas'}).fill('Usuários');assert.equal(await B.page.locator('[data-nome="Usuários"]').count(),0)
 await B.page.goto(origin+'/minha-conta');await B.page.getByRole('heading',{name:'Seu uso'}).waitFor();await B.page.getByText('Só você e os administradores veem estes números.',{exact:false}).waitFor();await B.sizes('minha-conta');await B.page.goto(origin+'/usuarios');await B.page.getByRole('heading',{name:'Você não tem acesso a esta tela'}).waitFor()
 // 4 · Ficha: abas, acesso em frases, uso e teclado.
 const person=sql(`select person from people where login='${login}'`);sql(`update nodes set owner_name='${person}' where name='Setor A'`)
 await fill('Buscar por nome, login ou e-mail','iara');await abre('Iara Souza '+tag);await page.getByRole('tab',{name:'Dados'}).focus();await page.keyboard.press('ArrowRight');await page.getByText('Alcance de Responsável por setor').waitFor();await page.getByText('Demandas e execuções:',{exact:false}).waitFor();await sizes('acesso')
 await page.getByRole('tab',{name:'Uso',exact:true}).click();await page.getByText('Acessos em 30 dias').waitFor();await sizes('uso');await page.getByRole('tab',{name:'Responsabilidades'}).click();await page.getByText('Setor · Setor A').waitFor()
 // 5 · Suspender: responsabilidades, substituto com teclado, sessão da pessoa cai; reativar.
 await press('Suspender');const d=page.getByRole('dialog');await d.getByText('responsabilidade em aberto',{exact:false}).waitFor();await fill('Motivo','Férias',d);await sizes('suspender');await press('Suspender acesso',d);await d.getByText('Escolha uma pessoa ativa').waitFor()
 await d.getByRole('combobox').fill('sara');assert.equal(await d.getByRole('option').count(),0,'lista da busca anterior');await page.keyboard.press('Enter');await d.getByRole('option').first().waitFor();await page.keyboard.press('ArrowDown');await page.keyboard.press('Enter');await d.getByRole('button',{name:'Trocar'}).waitFor();await press('Suspender acesso',d);await page.getByText(/Acesso suspenso\. \d+ sessão/).waitFor();await page.getByText('Suspenso',{exact:false}).first().waitFor()
 await B.page.goto(origin+'/minha-conta');await B.page.getByRole('heading',{level:1,name:'Entrar'}).waitFor();await press('Reativar');await press('Reativar',page.getByRole('dialog'));await page.getByText('Usuário reativado.',{exact:false}).waitFor();await B.page.reload();await B.page.getByRole('heading',{level:1,name:'Entrar'}).waitFor()
 await page.getByRole('tab',{name:'Histórico'}).click();await page.getByText('Férias').waitFor();await page.getByText('Sara Dias').first().waitFor();await sizes('historico')
 // 6 · O próprio cadastro não tem botões de situação nem mudança de acesso.
 await press('Fechar registro');await fill('Buscar por nome, login ou e-mail','marta');await abre('Marta Reis');await page.getByText('Este é o seu cadastro.',{exact:false}).waitFor();for(const n of ['Suspender','Inativar','Redefinir senha'])assert.equal(await page.getByRole('button',{name:n,exact:true}).count(),0);await page.getByRole('tab',{name:'Acesso'}).click();await page.getByText('Ninguém muda o próprio acesso.',{exact:false}).waitFor()
 assert.deepEqual(errors,[]);console.log('tela126 OK')
}catch(e){let n=0;for(const x of browser.contexts())for(const p of x.pages())await p.screenshot({path:`.local/tmp/tela126-erro${n++}.png`,fullPage:true}).catch(()=>{});throw e}finally{await browser.close();try{process.kill(-bridge.pid)}catch{}}
