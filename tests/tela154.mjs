// Etapa 154 na tela: parcial e motivo, passos, equipe, modelo reserva, conteúdo verboso e vagas. Usa a fábrica que tests/motor154.py deixou.
// Uso: . ./engine.sh; node tests/tela154.mjs <instância> <fábrica>
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {execFileSync,spawn} from 'node:child_process'
import {readFileSync} from 'node:fs'
import {abrir,acessivel,escolhe,sobra} from './ui.mjs'
const [name,F]=process.argv.slice(2),box='forgeia121-'+name,origin='https://127.0.0.1:'+readFileSync(`.local/share/33/instancias/${name}/porta`,'utf8').trim()
const docker=(...a)=>execFileSync('docker',a,{encoding:'utf8',timeout:60000}).trim();assert.equal(docker('inspect',box+'-api-1','--format','{{index .Config.Labels "forgeia.instancia"}}'),name,'não é instância descartável')
// Cada pessoa entra direto na fábrica do ensaio.
const cracha=quem=>JSON.parse(docker('exec','-e','F='+F,'-e','Q='+quem,box+'-api-1','python','-B','-c',`
import json,os,urllib.request
import conta,people,senha
from catalog import connect,dict_row
F=os.environ['F']
with connect() as db:
    c=db.cursor(row_factory=dict_row);people.enter(c,F,'Pdonoinstancia');p='Pdonoinstancia' if os.environ['Q']=='dono' else people.holder(F,os.environ['Q']);conta.store(c,p,senha.make('Vento leve na varanda'));l=c.execute('SELECT login FROM people WHERE person=%s',(p,)).fetchone()['login']
q=urllib.request.Request('http://127.0.0.1:8000/api/account/entrar',json.dumps(dict(quem=l,senha='Vento leve na varanda',fabrica=F)).encode(),{'Content-Type':'application/json','Origin':'https://127.0.0.1:'+os.environ['FORGEIA_PORT'],'X-Lab':'1'})
print(json.dumps(urllib.request.urlopen(q).headers.get('set-cookie')))`)).split(';')[0]
const bridge=spawn('sh',['instancia','portal',name],{stdio:'ignore',detached:true}),browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'}),errors=[];let page
async function entra(quem){
 const [k,...v]=cracha(quem).split('='),x=await browser.newContext({ignoreHTTPSErrors:true,viewport:{width:1280,height:850}});await x.addCookies([{name:k,value:v.join('='),url:origin,secure:true,httpOnly:true}])
 page=await x.newPage();await page.addInitScript(()=>localStorage.setItem('forgeia.formulario.inteiro','sim'));page.setDefaultTimeout(12000);page.on('pageerror',e=>errors.push(e.message));page.on('response',r=>{if(r.status()>=500)errors.push(r.status()+' '+r.url())})
 for(let i=0;;i++)try{await page.goto(origin);break}catch(e){if(i>30)throw e;await page.waitForTimeout(400)}
}
async function sizes(tag){for(const [width,height] of [[390,850],[800,850],[1280,850]]){await page.setViewportSize({width,height});await page.waitForTimeout(60);if(await sobra(page)>0)assert.fail(`${tag}: rolagem em ${width}: `+(await page.evaluate(()=>{const r=document.getElementById('rolagem');return [document.documentElement.scrollWidth,innerWidth,r.scrollWidth,r.clientWidth]+' '+[...document.querySelectorAll('*')].filter(e=>e.scrollWidth>e.clientWidth+1&&e.clientWidth>0).map(e=>e.tagName+'.'+String(e.className).slice(0,40)+' '+e.scrollWidth+'>'+e.clientWidth+' '+getComputedStyle(e).overflowX).slice(0,14).join(' | ')})));await page.screenshot({path:`.local/tmp/tela154-${tag}-${width}.png`,fullPage:true})}assert.deepEqual(await acessivel(page),[],tag)}
const jobs=()=>page.getByRole('tabpanel'),ve=t=>jobs().getByText(t).first().waitFor(),abre=async n=>{await abrir(page,'Demandas');await page.locator(`tr[data-id="${n}"]`).getByRole('link').click();await page.getByRole('heading',{level:2,name:new RegExp(n)}).waitFor();await page.getByRole('tab',{name:'Trabalhos dos agentes'}).click()}
try{
 await entra('dono');await abre('D01');await ve('Quem trabalhou nesta versão');await ve(/Arquiteto · /);for(const p of ['OpenAI','Anthropic','Gemini'])await ve(new RegExp('contrato-1 · '+p));await ve(/Há 6 vagas comuns e 1 de emergência/);await sizes('equipe')
 await abre('D02');await ve('O que já foi produzido');await ve(/Motivo:/);await ve(/limite de 1 volta/);await ve('Não é uma entrega. O trabalho parou antes de terminar.');await jobs().locator('summary',{hasText:'Passos do agente'}).click();await ve(/Ferramenta: Deixar uma nota/);await sizes('parcial')
 await abre('D17');await ve(/Modelo trocado: de /);await sizes('reserva')
 await abre('D20');await jobs().locator('summary',{hasText:'Passos do agente'}).click();await jobs().getByRole('button',{name:'Ver o que foi enviado e recebido'}).click();await ve('1. Enviado ao modelo');await ve('Resumo do raciocínio');await ve('O provedor não informou');await sizes('verboso')
 await abre('D11');await ve(/Aguardando provedor/);await jobs().getByRole('button',{name:'Conectar um modelo'}).first().click();await page.getByRole('heading',{name:'Conexões e modelos'}).waitFor()
 await page.goto(origin+'/minha-conta');await page.getByRole('heading',{name:'Vagas dos agentes'}).waitFor();const f=page.locator('form').filter({has:page.locator('[name=fabrica]')});await f.locator('[name=comuns]').fill('99');await f.getByRole('button',{name:'Salvar vagas'}).click();await page.getByText('Use um número de 1 a 30').waitFor();await f.locator('[name=comuns]').fill('8');await f.getByRole('button',{name:'Salvar vagas'}).click();await page.getByText('Vagas salvas.').waitFor();await sizes('vagas')
 // Política criada na tela com modelo de provedor externo: os agentes passam a segui-la.
 const py=code=>docker('exec','-e','F='+F,box+'-api-1','python','-B','-c',`import os,json\nimport evo,escolha,connections,model_profiles,routing\nF=os.environ['F']\n`+code)
 const modelo=JSON.parse(py(`def f(x):\n    R=connections.records(x.c);return next([m['name'],m['profile']] for m in model_profiles.records(x.c).values() if m['connection'] in R and R[m['connection']]['provider']=='OpenAI' and connections.situation(R[m['connection']])=='Verificada')\nprint(json.dumps(evo.within(F,'Pdonoinstancia',connections.AREA,f)))`))
 await page.goto(origin);await abrir(page,'IA · Políticas de seleção');const p=page.locator('form').filter({has:page.locator('[name=budget]')});await p.locator('[name=name]').fill('Só OpenAI');await escolhe(p,'Primeiro modelo',modelo[0]);await sizes('politica');await p.getByRole('button',{name:'Salvar política'}).click();await page.getByText('Aceita modelo de provedor externo').first().waitFor()
 const motivo=py(`print(evo.within(F,'Pdonoinstancia',connections.AREA,lambda x:escolha.eleger(x,${JSON.stringify(modelo[1])},'Interna'))['motivo'])`);assert.equal(motivo,'Política da fábrica: Só OpenAI')
 await entra('Autoria');await abre('D20');await jobs().locator('summary',{hasText:'Passos do agente'}).click();await ve(/Contexto montado/);assert.equal(await jobs().getByRole('button',{name:'Ver o que foi enviado e recebido'}).count(),0,'conteúdo oferecido a quem não gerencia modelo')
 assert.deepEqual(errors,[]);console.log('tela154 OK')
}catch(e){await page?.screenshot({path:'.local/tmp/tela154-falha.png',fullPage:true}).catch(()=>{});console.log(page?.url(),errors,await page?.locator('.erro,[role=alert],[role=status]').allInnerTexts());throw e}finally{docker('exec',box+'-db-1','psql','-XAtq','-U','postgres','-d','lab','-c',"delete from instance_settings where key='vagas'");await browser.close();try{process.kill(-bridge.pid)}catch{}}
