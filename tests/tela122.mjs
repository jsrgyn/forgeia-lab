// Telas de uma instância descartável de homologação, recém-criada ou zerada: faixa, menu, motivo do módulo fechado, estado vazio e larguras.
// Uso: . ./engine.sh; node tests/tela122.mjs <instância>. O teste cadastra uma fábrica sem conteúdo só para conseguir entrar.
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {execFileSync,spawn} from 'node:child_process'
import {readFileSync,writeFileSync} from 'node:fs'
import {abrir,sobra,vai} from './ui.mjs'
const name=process.argv[2],box='forgeia121-'+name,port=readFileSync(`.local/share/33/instancias/${name}/porta`,'utf8').trim(),origin='https://127.0.0.1:'+port
const docker=(...a)=>execFileSync('docker',a,{encoding:'utf8',timeout:60000}).trim()
assert.equal(docker('inspect',box+'-api-1','--format','{{index .Config.Labels "forgeia.instancia"}}'),name,'não é instância descartável')
docker('exec',box+'-db-1','psql','-XAtq','-U','postgres','-d','lab','-c',"insert into people(person,name,login,owner) values('Pdonoinstancia','Marta Reis','marta',true) on conflict do nothing")
// Quem está em duas fábricas entra na primeira: reaproveita a que já existe.
const before=docker('exec',box+'-db-1','psql','-XAtq','-U','postgres','-d','lab','-c',"select project from factories where creator='Pdonoinstancia' order by created limit 1")
const keys=JSON.parse(docker('exec','-e','F='+before,box+'-api-1','python','-B','-c',`
import json,os,uuid,conta,people,senha
from catalog import connect,dict_row
s=uuid.uuid4().hex[:5];O='Pdonoinstancia'
with connect() as db:
    c=db.cursor(row_factory=dict_row);F=os.environ.get('F') or people.create_factory(c,O,'Fábrica Vazia '+s,'Pedidos','Produto')
    people.enter(c,F,O);A=people.add_person(c,F,'Íris Paz '+s,'iris'+s);people.link(c,F,A,'Autoria',lead=True)
    G=people.add_person(c,F,'Gil Sá '+s,'gil'+s);people.link(c,F,G,'Operações',lead=True);c.execute('UPDATE people SET admin=true WHERE person=%s',(G,)) # módulos de parâmetros pedem a função e o perfil
    for w in (O,A,G):conta.store(c,w,senha.make('Vento leve na varanda'))
    print(json.dumps([c.execute('SELECT login FROM people WHERE person=%s',(w,)).fetchone()['login'] for w in (O,A,G)]))
`))
const bridge=spawn('sh',['instancia','portal',name],{stdio:'ignore',detached:true})
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
const SIZES=[[390,850],[850,390],[800,850],[1280,850],[1920,1080]],errors=[],texts={},shut=[],denied=[],tried={}
const EXAMPLES=/Aurora|Boreal|Lua Azul|Sol Verde|\b(Ana|Bia|Lia|Carla|Davi|Eva|Bruno|Rui) (Sol|Mar|Lua|Reis)\b/
async function enter(login){
 const ctx=await browser.newContext({ignoreHTTPSErrors:true,viewport:{width:1280,height:850}}),page=await ctx.newPage()
 page.setDefaultTimeout(12000);page.on('pageerror',e=>errors.push(e.message))
 page.on('response',r=>{if(r.status()>=500)errors.push(r.status()+' '+r.url())})
 for(let i=0;;i++)try{await page.goto(origin);break}catch(e){if(i>30)throw e;await page.waitForTimeout(400)}
 await page.getByLabel('Login ou e-mail').fill(login);await page.getByLabel('Senha',{exact:true}).fill('Vento leve na varanda');await page.getByRole('button',{name:'Entrar',exact:true}).click()
 await page.getByRole('navigation',{name:'Menu principal'}).waitFor()
 return page
}
async function fits(page,tag,shot){
 for(const [width,height] of SIZES){
  await page.setViewportSize({width,height})
  const extra=await sobra(page)
  if(extra>0)errors.push(`${tag}: rolagem horizontal de ${extra}px em ${width}x${height}`)
  if(shot)await page.screenshot({path:`.local/tmp/tela122-${shot}-${width}x${height}.png`})
 }
 await page.setViewportSize({width:1280,height:850})
}
try{
 const [owner,author,operator]=await Promise.all(keys.map(enter))
 assert.match(await owner.locator('body').innerText(),new RegExp('Homologação · instância '+name+' · '+origin))
 await fits(owner,'Visão geral','inicio')
 const registro=JSON.parse(readFileSync('apps/web/telas.json','utf8')).telas.flatMap(t=>t.partes.map(p=>({...p,nome:p.modulo||p.pagina,url:`/${t.categoria}/${t.chave}`+(p===t.partes[0]?'':'?aba='+p.chave)})))
 for(const p of registro.filter(p=>p.pagina&&!['Usuários','Perfis'].includes(p.pagina))){await vai(author,p.url);await author.locator('#rolagem').waitFor();await author.waitForTimeout(700);texts['Página '+p.nome]=await author.locator('#rolagem').innerText();await fits(author,p.nome,p.nome==='Regras'?'conhecimento':'')}
 // Fábrica sem regras: a tela lista as seis que faltam e diz que alguém precisa aprovar antes de escrever.
 await abrir(owner,'Regras');await owner.getByRole('heading',{name:'Regras que faltam nesta fábrica'}).waitFor();await owner.getByRole('button',{name:'Escrever regra'}).or(owner.getByRole('link',{name:'Escrever regra'})).first().click()
 await owner.getByText('Falta um passo antes').waitFor();assert.equal(await owner.locator('.atencao li').count(),6)
 await fits(owner,'Primeiras regras','regras')
 // Módulo fechado aparece marcado no menu, com a categoria aberta.
 const names=p=>p.evaluate(async()=>{const e=await fetch('/api/account/eu',{method:'POST',headers:{'content-type':'application/json','x-lab':'1'},body:'{}'}).then(r=>r.json()),r=await fetch('/api/profiles/meu',{method:'POST',headers:{'content-type':'application/json','x-lab':'1','x-csrf':e.session.csrf},body:'{}'}).then(r=>r.json());return Object.keys(r.modulos||{})})
 const mods=registro.filter(p=>p.modulo),can=await names(author),all=mods.map(p=>p.modulo),mine=all.filter(k=>can.includes(k))
 await owner.goto(origin+mods.find(p=>p.modulo==='Kit Jurídico').url);await owner.getByRole('navigation',{name:'Menu principal'}).getByText('· indisponível').first().waitFor()
 async function visit(page,label){
  const area=label;await vai(page,mods.find(p=>p.modulo===label).url)
  await page.locator(`[data-modulo="${area}"][data-pronto=true],.recado-tela,.lista-padrao[aria-busy=false]`).first().waitFor();
  // A tela é de outra função ou perfil: passa a quem tem.
  if(await page.locator('.recado-tela').count()){const outras=[owner,author,operator].filter(x=>x!==page&&!(tried[label]||=[]).includes(x));tried[label].push(page);if(!outras.length)errors.push(area+': ninguém abre');else denied.push([outras.find(x=>x!==page),label]);return}
await page.waitForFunction(()=>!document.querySelector('#rolagem')?.innerText.includes('Carregando…'))
  // Abre as seções recolhidas: o aviso de vazio costuma ficar dentro delas.
  await page.locator('.modulo details').evaluateAll(x=>x.forEach(d=>{d.open=true}))
  const body=await page.locator('#rolagem').innerText();texts[area]=body.replace(/\nAuditoria[\s\S]*$/,'')
  const alert=await page.locator('.modulo [role=alert]').allInnerTexts()
  // Tela de outra função: a recusa é esperada e a conferência passa ao administrador e depois a Operações.
  if(page!==operator&&/^Acesso negado$|exige a função/.test(alert.join())){denied.push([page===author?owner:operator,label]);return}
  // Instância que nunca fez cópia: este aviso é o estado vazio correto.
  // Botão de ensaio não aparece fora da simulação.
  const trial=(await page.locator('.modulo button').allInnerTexts()).filter(x=>/ensaio|base descartável|comparar perfis|testar simulação|provocar|injetar|adiantar/i.test(x))
  if(trial.length)errors.push(area+': botão de ensaio · '+trial.join(', '))
  if(alert.length&&!/^Sem comprovante/.test(alert.join()))errors.push(area+': '+alert.join(' '))
  if(/Indisponível neste ambiente\./.test(body)){shut.push(area);if(!/Indisponível neste ambiente\. .+/.test(body)||!/O que falta: .+/.test(body))errors.push(area+': sem motivo')}
  await fits(page,area,['Kit de Marketing','Orquestração'].includes(area)?area.normalize('NFD').replace(/[^\w]+/g,'-').toLowerCase():'')
 }
 // Duas sessões dividem o menu para terminar em cerca de um minuto.
 const split=[all.filter((k,i)=>i%2===0||!mine.includes(k)),mine.filter(k=>{const i=all.indexOf(k);return i<0||i%2===1})]
 await Promise.all([owner,author].map(async(p,i)=>{for(const k of split[i])await visit(p,k)}))
 for(const [p,k] of denied)await visit(p,k)
 for(const [k,t] of Object.entries(texts))if(EXAMPLES.test(t))errors.push(k+': exemplo na tela · '+t.match(EXAMPLES)[0])
 writeFileSync('.local/tmp/tela122.json',JSON.stringify(texts,null,1))
 const quiet=Object.entries(texts).filter(([,t])=>!/nenhum|\bsem \w+|ainda não|não há|vazi|: 0\b|· 0\b|\b0 \w|indisponível neste|cadastre|crie /i.test(t)).map(([k])=>k)
 console.log(Object.keys(texts).length,'telas,',shut.length,'fechadas com motivo. Sem aviso de vazio reconhecido:',quiet.join(', ')||'nenhuma')
 assert.deepEqual(errors,[]);console.log('tela122 OK')
}catch(e){console.log(errors);let n=0;for(const x of browser.contexts())for(const p of x.pages())await p.screenshot({path:`.local/tmp/tela122-erro${n++}.png`}).catch(()=>{});throw e}finally{await browser.close();try{process.kill(-bridge.pid)}catch{}}
