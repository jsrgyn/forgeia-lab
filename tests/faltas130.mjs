// Cada dependência ausente: a tela diz antes de abrir o formulário e a API recusa com a mesma frase. Quem não pode criar avisa quem pode.
// Instância descartável vazia. Uso: . ./engine.sh; node tests/faltas130.mjs <instância>
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {execFileSync,spawn} from 'node:child_process'
import {readFileSync} from 'node:fs'
import {abrir,acessivel,sobra,vai} from './ui.mjs'
const name=process.argv[2],box='forgeia121-'+name,origin='https://127.0.0.1:'+readFileSync(`.local/share/33/instancias/${name}/porta`,'utf8').trim()
const docker=(...a)=>execFileSync('docker',a,{encoding:'utf8',timeout:60000}).trim(),sql=q=>docker('exec',box+'-db-1','psql','-XAtq','-U','postgres','-d','lab','-c',q)
assert.equal(docker('inspect',box+'-api-1','--format','{{index .Config.Labels "forgeia.instancia"}}'),name,'não é instância descartável')
const dono=sql('select person from people where owner')||(sql("insert into people(person,name,login,owner) values('Pdonoinstancia','Marta Reis','marta',true)"),'Pdonoinstancia')
// Fábrica só com o dono, sem função, e uma pessoa que consulta. Todos os lugares inativos: falta tudo ao mesmo tempo.
const [F,login,quem]=JSON.parse(docker('exec','-e','O='+dono,box+'-api-1','python','-B','-c',`
import json,os,uuid,conta,people,senha
from catalog import connect,dict_row
s=uuid.uuid4().hex[:5];O=os.environ['O']
with connect() as db:
    c=db.cursor(row_factory=dict_row);F=people.create_factory(c,O,'Fábrica Sem Nada '+s,'Pedidos',None);people.enter(c,F,O)
    A=people.add_person(c,F,'Zeca Rio '+s,'zeca'+s);people.link(c,F,A,None,roles=['operador'])
    for w in (O,A):conta.store(c,w,senha.make('Vento leve na varanda'))
    print(json.dumps([F,c.execute('SELECT login FROM people WHERE person=%s',(O,)).fetchone()['login'],'zeca'+s]))
`))
const lugares=on=>sql(`update nodes set archived=${!on} where org=(select org_id from lab_orgs where project='${F}')`)
lugares(false)
const bridge=spawn('sh',['instancia','portal',name],{stdio:'ignore',detached:true}),browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'}),errors=[]
async function entra(quem){
 const page=await (await browser.newContext({ignoreHTTPSErrors:true,viewport:{width:1280,height:850}})).newPage();page.setDefaultTimeout(12000);page.on('pageerror',e=>errors.push(e.message))
 for(let i=0;;i++)try{await page.goto(origin+'/entrar');break}catch(e){if(i>30)throw e;await page.waitForTimeout(400)}
 await page.getByLabel('Login ou e-mail').fill(quem);await page.getByLabel('Senha',{exact:true}).fill('Vento leve na varanda');await page.getByLabel('Senha',{exact:true}).press('Enter');await page.getByRole('navigation',{name:'Menu principal'}).waitFor()
 const troca=page.getByLabel('Fábrica',{exact:true}).filter({has:page.locator(`option[value="${F}"]`)});if(await troca.count()&&await troca.first().inputValue()!==F)await troca.first().selectOption(F)
 const api=(rota,corpo)=>page.evaluate(async([r,b])=>{const h={'content-type':'application/json','x-lab':'1'},e=await fetch('/api/account/eu',{method:'POST',headers:h,body:'{}'}).then(x=>x.json()),x=await fetch('/api/'+r,{method:'POST',headers:{...h,'x-csrf':e.session.csrf},body:JSON.stringify(b)});return [x.status,await x.json()]},[rota,corpo])
 return {page,api}
}
const adm=(area,op,args={})=>[(area==='Conhecimento · RAG'?'rag/':'admin/')+F,{area,op,args,expected:0}]
const CASOS={
 setor:['/cadastros/estrutura/novo?tipo=Setor',['escritorio'],adm('Estrutura','create',{kind:'Setor',name:'X',owner:dono,parent:''})],
 orquestrador:['/cadastros/agentes/novo?nivel=Orquestrador',['setor','responsavel'],adm('Pessoas e agentes','create',{level:'Orquestrador'})],
 agente:['/cadastros/agentes/novo',['setor','orquestrador','responsavel'],adm('Pessoas e agentes','create',{level:'Executor'})],
 processo:['/processos/modelos/novo',['agente','responsavel'],adm('Designer','draft',{})],
 base:['/conhecimento/bases/novo',['responsavel'],adm('Conhecimento · RAG','wizard',{})],
 ferramenta:['/cadastros/ferramentas/novo',['responsavel'],adm('Biblioteca','draft',{})],
 demanda:['/trabalho/demandas/novo',['processo'],['backlog/'+F,{action:'Cadastrar',code:'D01',expected:0,key:'k',reason:'m',evidence:'e',content:{problema:'a',objetivo:'a',perfis:'a',fluxo:'a',regras:'a',referencias:'a',prioridade:'Alta',responsavel:'a',dependencias:[]}}]],
}
const REGRAS=['catalog/'+F,{op:'start',first:'global',lines:'x'}]
// Dá uma função ao dono: a tela de regras só abre para quem escreve ou aprova.
const funcao=f=>docker('exec','-e','O='+dono,'-e','F='+F,'-e','J='+f,box+'-api-1','python','-B','-c',`
import os,people
from catalog import connect,dict_row
with connect() as db:
    c=db.cursor(row_factory=dict_row);F,O=os.environ['F'],os.environ['O'];people.enter(c,F,O);people.link(c,F,O,os.environ['J'],lead=True,keep=True)
`)
try{
 const {page,api}=await entra(login);await page.waitForFunction(f=>document.body.innerText.includes(f),'Fábrica Sem Nada')
 const confere=async(k,url,itens,pedido)=>{
  await vai(page,url);const caixa=page.locator('.falta');await caixa.waitFor({state:'attached'}).catch(()=>{});await page.locator('details.operacao').evaluateAll(l=>l.forEach(d=>{d.open=true}));await caixa.waitFor().catch(e=>{throw Error(k+': '+e.message)})
  assert.deepEqual(await caixa.locator('li').evaluateAll(l=>l.map(x=>x.dataset.item)),itens,k)
  const textos=await caixa.locator('li > p:first-child').allInnerTexts(),[status,corpo]=await api(...pedido);assert.equal(status,409,k+' '+JSON.stringify(corpo));assert.equal(corpo.detail,textos.join(' '),k)
  assert.equal(await caixa.getByRole('button',{name:/^(Criar|Montar)/}).count(),itens.length,k+': atalho para cada falta')
  for(const [width,height] of [[390,850],[1280,850]]){await page.setViewportSize({width,height});assert.ok(await sobra(page)<=0,k+' '+width)}
  assert.deepEqual(await acessivel(page),[],k);await page.screenshot({path:`.local/tmp/faltas130-${k}.png`})
 }
 for(const [k,c] of Object.entries(CASOS))await confere(k,...c)
 for(const [f,falta] of [['Engenharia','autor'],['Produto','revisor']]){funcao(f);await page.goto(origin+'/');await page.getByRole('navigation',{name:'Menu principal'}).waitFor();await confere('regras-'+falta,'/conhecimento/regras/nova',[falta],REGRAS)}
 console.log(Object.keys(CASOS).length+1,'cadastros, mesma frase na tela e na API')
 // Quem só consulta vê quem pode e avisa. A outra pessoa recebe no início, abre o cadastro e marca como lido.
 lugares(true);const Z=await entra(quem);await vai(Z.page,'/cadastros/agentes/novo');const li=Z.page.locator('.falta [data-item=orquestrador]');await li.getByText('Você não pode criar. Quem pode: ',{exact:false}).waitFor();assert.equal(await li.getByRole('button',{name:/^Criar/}).count(),0)
 await li.getByRole('button',{name:/^Avisar /}).first().click();await li.getByRole('button',{name:/^Aviso enviado a /}).waitFor();await Z.page.screenshot({path:'.local/tmp/faltas130-aviso.png'})
 await vai(page,'/');const av=page.locator('.atencao',{hasText:'Pediram um cadastro a você'});await av.getByText(/precisa de um orquestrador ativo para cadastrar um agente/).waitFor();assert.deepEqual(await acessivel(page),[]);await page.screenshot({path:'.local/tmp/faltas130-recebido.png'})
 await av.getByRole('button',{name:'Marcar como lido'}).click();await av.waitFor({state:'detached'});await page.reload();await page.getByRole('heading',{name:'Implantar a fábrica'}).waitFor();assert.equal(await page.getByText('Pediram um cadastro a você').count(),0)
 assert.deepEqual(errors,[]);console.log('faltas130 OK')
}catch(e){console.log(errors);let n=0;for(const x of browser.contexts())for(const p of x.pages())await p.screenshot({path:`.local/tmp/faltas130-erro${n++}.png`,fullPage:true}).catch(()=>{});throw e}finally{await browser.close();try{process.kill(-bridge.pid)}catch{}}
