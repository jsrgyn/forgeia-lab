// Ensaio da fase pela tela, em instância descartável: demanda criada em passos no celular, com rascunho recuperado, conferida no banco.
// Uso: . ./engine.sh; node tests/ensaio149.mjs <instância>. A fábrica nasce pelo mesmo preparo de atividades137.py.
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {execFileSync,spawn} from 'node:child_process'
import {readFileSync} from 'node:fs'
import {mede} from './leitura148.mjs'
const name=process.argv[2],box='forgeia121-'+name,origin='https://127.0.0.1:'+readFileSync(`.local/share/33/instancias/${name}/porta`,'utf8').trim()
const docker=(a,input)=>execFileSync('docker',a,{encoding:'utf8',timeout:120000,input,maxBuffer:3e7}).trim()
assert.equal(docker(['inspect',box+'-api-1','--format','{{index .Config.Labels "forgeia.instancia"}}']),name,'não é instância descartável')
const sql=q=>docker(['exec',box+'-db-1','psql','-XAtq','-U','postgres','-d','lab','-c',q])
if(sql('select count(*) from people where owner')==='0')sql("insert into people(person,name,login,owner) values('Pdonoinstancia','Marta Reis','marta',true)")
const dono=sql('select person from people where owner'),seed=readFileSync('tests/atividades137.py','utf8').split("INSIDE=r'''")[1].split('# 1 ·')[0]+readFileSync('tests/monitor139.py','utf8').split("COMUM=r'''")[1].split("'''")[0]+`
steps=[dict(id='n1',kind='Triagem',owner=P['Íris'],queue='Triagem')];pr=op('draft','Designer',name='Atender',nodes=steps)['id'];op('simulate','Designer',id=pr,name='Atender',nodes=steps);op('publish','Designer',id=pr);op('activate','Designer',id=pr)
print('JSON'+json.dumps(dict(cookie=catalog.cookie_name,s={w:v[0] for w,v in J.items()}),ensure_ascii=False))
`
const D=JSON.parse(docker(['exec','-i','-e','O='+dono,box+'-api-1','python','-B','-'],seed).split('\n').find(l=>l.startsWith('JSON')).slice(4));console.log('· fábrica preparada')
const bridge=spawn('sh',['instancia','portal',name],{stdio:'ignore',detached:true}),browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'}),erros=[]
try{
 const ctx=await browser.newContext({ignoreHTTPSErrors:true,viewport:{width:390,height:850},hasTouch:true,isMobile:true});await ctx.addCookies([{name:D.cookie,value:D.s['Íris'],domain:'127.0.0.1',path:'/api',secure:true,httpOnly:true,sameSite:'Strict'}])
 const page=await ctx.newPage();page.setDefaultTimeout(15000);page.on('pageerror',e=>erros.push(e.message))
 const abre=async()=>{for(let i=0;;i++)try{await page.goto(origin+'/trabalho/demandas');break}catch(e){if(i>30)throw e;await page.waitForTimeout(400)}await page.getByRole('button',{name:'Nova demanda',exact:true}).tap();await page.locator('.registro form .passo-nome').waitFor()}
 await abre();const f=page.locator('.registro form'),b=n=>f.getByRole('button',{name:n,exact:true}),passo=()=>f.locator('.passo-nome').innerText(),nome='Ensaio em passos'
 assert.match(await passo(),/^Passo 1 de/);await b('Continuar').tap();assert.ok(await f.locator('[aria-invalid=true]').count(),'vazio não passa')
 await f.getByLabel('Problema',{exact:true}).fill(nome);await page.waitForTimeout(700);page.on('dialog',d=>d.accept());await abre();await b('Recuperar').tap();assert.equal(await f.getByLabel('Problema',{exact:true}).inputValue(),nome);console.log('· rascunho recuperado depois de recarregar')
 for(let i=0;i<6&&!/Confira/.test(await passo());i++){
  for(const s of await f.locator('select:visible').all())if(!await s.inputValue())await s.selectOption({index:1})
  for(const r of await f.locator('[role=combobox]:visible').all())if(!await r.inputValue()){await r.tap();await f.locator('[role=option]').first().tap()}
  for(const t of await f.locator('input[aria-required=true]:visible,textarea[aria-required=true]:visible,textarea:visible').all())if(!await t.inputValue())await t.fill('Texto do ensaio')
  assert.deepEqual(await mede(page),[],await passo());await b('Continuar').tap()}
 assert.match(await passo(),/Confira antes de enviar/);assert.ok((await f.locator('.resumo-envio').innerText()).includes(nome));await page.screenshot({path:'.local/tmp/ensaio149-resumo.png'})
 await f.locator('.barra-fixa button.principal').tap();await page.locator('.registro h2').filter({hasText:nome}).waitFor();await page.screenshot({path:'.local/tmp/ensaio149-criada.png'})
 assert.equal(sql("select count(*) from demand_events where demand_events::text like '%"+nome+"%'"),'1','gravada uma vez');assert.deepEqual(erros,[]);console.log('· demanda gravada uma vez no banco\nensaio149 OK')
}catch(e){for(const c of browser.contexts())for(const p of c.pages())await p.screenshot({path:'.local/tmp/ensaio149-erro.png'}).catch(()=>{});throw e}finally{await browser.close();try{process.kill(-bridge.pid)}catch{}}
