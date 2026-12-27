// Entrada, volta ao destino, sessão retomada, sessão terminada sem perder texto e Minha conta. Instância em que tests/sessao124.py já rodou.
// Uso: . ./engine.sh; node tests/tela124.mjs <instância>
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {execFileSync,spawn} from 'node:child_process'
import {readFileSync} from 'node:fs'
import {abrir,sobra} from './ui.mjs'
const name=process.argv[2],box='forgeia121-'+name,origin='https://127.0.0.1:'+readFileSync(`.local/share/33/instancias/${name}/porta`,'utf8').trim()
const docker=(...a)=>execFileSync('docker',a,{encoding:'utf8',timeout:60000}).trim(),sql=q=>docker('exec',box+'-db-1','psql','-XAtq','-U','postgres','-d','lab','-c',q)
assert.equal(docker('inspect',box+'-api-1','--format','{{index .Config.Labels "forgeia.instancia"}}'),name,'não é instância descartável')
sql('delete from login_tries')
// A demanda só abre com um processo ativo: a pessoa dona monta o mínimo, pelas mesmas operações da tela.
docker('exec',box+'-api-1','python','-c',`import sys
F,dona,iris,setor=sys.argv[1:]
from evo import call
if not any(x.get('status')=='Ativo' for x in call(F,dona,'Designer')['records']):
 if not any(a['name']=='Orquestrador da casa' for a in call(F,dona,'Pessoas e agentes')['records']):call(F,dona,'Pessoas e agentes','create',dict(name='Orquestrador da casa',function='Líder técnico',level='Orquestrador',human=dona,node=setor,ativar=True))
 chefe=next(a['id'] for a in call(F,dona,'Pessoas e agentes')['records'] if a['name']=='Orquestrador da casa');call(F,dona,'Pessoas e agentes','create',dict(name='Analista da casa',function='Analista',human=dona,node=setor,superior=chefe,ativar=True))
 n=[dict(id='n1',kind='Triagem',owner=iris,queue='Triagem')];i=call(F,dona,'Designer','draft',dict(name='Atender pedido',nodes=n))['id']
 for op,a in (('simulate',dict(name='Atender pedido',nodes=n)),('publish',{}),('activate',{})):call(F,dona,'Designer',op,dict(a,id=i))`,sql("select q.project from queue_members q join people p using(person) where p.login='iris' order by q.project limit 1"),sql("select person from people where login='marta' limit 1"),sql("select person from people where login='iris' limit 1"),sql("select n.id from nodes n join lab_orgs o on o.org_id=n.org join queue_members q on q.project=o.project join people p using(person) where p.login='iris' and n.kind='Setor' and not n.archived order by q.project,n.name limit 1"))
const bridge=spawn('sh',['instancia','portal',name],{stdio:'ignore',detached:true}),browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try{
 const page=await (await browser.newContext({ignoreHTTPSErrors:true,viewport:{width:1280,height:850}})).newPage(),errors=[]
 page.setDefaultTimeout(12000);page.on('pageerror',e=>errors.push(e.message))
 const title=t=>page.getByRole('heading',{level:1,name:t}).waitFor(),path=()=>{const u=new URL(page.url());return u.pathname+u.search}
 const press=(n,where=page)=>where.getByRole('button',{name:n,exact:true}).first().click(),fill=(l,v,where=page)=>where.getByLabel(l,{exact:true}).fill(v)
 const login=async(who,pass,where=page)=>{await fill('Login ou e-mail',who,where);await fill('Senha',pass,where);await where.getByLabel('Senha',{exact:true}).press('Enter')}
 const leave=async()=>{await page.locator('button[aria-label^="Conta de"]').click();await press('Sair')}
 async function sizes(tag){for(const [width,height] of [[390,850],[850,390],[800,850],[1920,1080],[1280,850]]){await page.setViewportSize({width,height});assert.ok(await sobra(page)<=0,`${tag}: rolagem em ${width}`);await page.screenshot({path:`.local/tmp/tela124-${tag}-${width}x${height}.png`,fullPage:true})}}
 for(let i=0;;i++)try{await page.goto(origin+'/minha-conta');break}catch(e){if(i>30)throw e;await page.waitForTimeout(400)}
 // 1 · Sem sessão, qualquer endereço leva à entrada e volta depois. Destino de fora vira o início.
 await title('Entrar');assert.equal(path(),'/entrar?volta=%2Fminha-conta');assert.equal(await page.getByText('PERFIL LOCAL').count(),0)
 await page.getByText('Esqueci a senha',{exact:true}).click();await page.getByText('sh lab32 recuperar').waitFor();await sizes('entrar')
 await login('iris','errada mesmo');await page.getByText('Login ou senha não conferem.').waitFor()
 await login('IRIS','Vento leve na varanda');await title('Minha conta');assert.equal(path(),'/minha-conta')
 await page.getByText('iris@example.invalid').waitFor();await sizes('conta');assert.equal(await page.getByRole('heading',{name:'Propriedade da instância'}).count(),0)
 // 2 · Recarregar mantém a sessão. Encerrar as outras pede confirmação em janela própria.
 await page.reload();await title('Minha conta');await page.getByText('· esta sessão').waitFor()
 if(await page.getByRole('button',{name:'Encerrar as outras',exact:true}).count()){await press('Encerrar as outras');const d=page.getByRole('dialog');await d.getByText(/precisará entrar de novo/).waitFor();await sizes('janela');await press('Encerrar as outras',d);await page.getByText('As outras sessões foram encerradas.').waitFor()}
 await page.getByRole('link',{name:'Início',exact:true}).first().click();await title('Início');assert.equal(path(),'/')
 // 3 · Sessão terminada com texto digitado: a entrada abre por cima e o texto continua.
 await abrir(page,'Demandas');await press('Nova demanda');await page.getByLabel('Problema',{exact:true}).fill('Texto longo que não pode sumir')
 sql("update sessions set until=now() where person=(select person from people where login='iris')")
 await page.getByLabel('Buscar por código ou texto').fill('mandar');const d=page.getByRole('dialog');await d.getByText('Sua sessão terminou').waitFor();await sizes('terminou');await login('iris','Vento leve na varanda',d);await d.waitFor({state:'detached'})
 assert.equal(await page.getByLabel('Problema',{exact:true}).inputValue(),'Texto longo que não pode sumir');await page.getByLabel('Buscar por código ou texto').fill('');await page.waitForTimeout(500);assert.equal(await page.getByRole('dialog').count(),0)
 await leave();await title('Entrar')
 for(const bad of ['https:%2F%2Ffora.example.invalid','%2F%2Ffora.example.invalid','%2Fnao-existe']){const r=await page.goto(origin+'/entrar?volta='+bad);if(r.status()===404)continue;await title('Entrar');await login('iris','Vento leve na varanda');await title('Início');assert.equal(page.url(),origin+'/');await leave();await title('Entrar')}
 // 4 · Dono: troca de fábrica no topo e regras da instância.
 await page.goto(origin+'/entrar');await login('marta','Farol aceso na ilha');await page.locator('#rolagem').waitFor()
 // Pelo portal chegam dois cookies: o da sessão, com o prazo dela, e o do navegador conhecido, que evita bloqueio por erro alheio.
 {const k=await page.context().cookies(),nav=k.find(x=>x.name.endsWith('_nav')),s=k.find(x=>x!==nav),dias=x=>(x.expires-Date.now()/1000)/86400;assert.ok(nav&&s&&k.length===2,k.map(x=>x.name).join());assert.ok((s.expires<0||dias(s)<1)&&dias(nav)>30&&s.httpOnly&&nav.httpOnly&&s.secure&&nav.secure,JSON.stringify(k.map(x=>[x.name,x.expires])))}
 const top=page.getByLabel('Fábrica',{exact:true});await top.selectOption({label:'Fábrica Dois'});await page.locator('#rolagem').getByText('Fábrica Dois',{exact:true}).waitFor();await page.reload();await page.locator('#rolagem').getByText('Fábrica Dois',{exact:true}).waitFor()
 await press('Conta de Marta Reis');await page.getByRole('link',{name:'Minha conta',exact:true}).click();await page.getByRole('heading',{name:'Regras de entrada da instância'}).waitFor();await fill('Minutos sem uso até pedir a senha','2');await press('Salvar regras');await page.getByText('Use um número de 5 a 240').waitFor();await fill('Minutos sem uso até pedir a senha','30');await press('Salvar regras');await page.getByText('Regras de entrada salvas.').waitFor();await sizes('dono')
 await leave();assert.deepEqual(errors,[]);console.log('tela124 OK')
}catch(e){let n=0;for(const x of browser.contexts())for(const p of x.pages())await p.screenshot({path:`.local/tmp/tela124-erro${n++}.png`}).catch(()=>{});throw e}finally{await browser.close();try{process.kill(-bridge.pid)}catch{}}
