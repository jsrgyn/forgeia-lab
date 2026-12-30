// Parte de tests/ensaio162.py: a fase 4 pela tela, com o servidor de contrato no lugar dos provedores.
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {execFileSync,spawn} from 'node:child_process'
import {readFileSync} from 'node:fs'
import {abrir,acessivel,escolhe,sobra} from './ui.mjs'
const name=process.argv[2],D=JSON.parse(process.argv[3]),F=D.F,box='forgeia121-'+name,origin='https://127.0.0.1:'+readFileSync(`.local/share/33/instancias/${name}/porta`,'utf8').trim()
const docker=(...a)=>execFileSync('docker',a,{encoding:'utf8',timeout:60000}).trim();assert.equal(docker('inspect',box+'-api-1','--format','{{index .Config.Labels "forgeia.instancia"}}'),name,'não é instância descartável')
// Cada pessoa entra direto na fábrica do ensaio.
const cracha=quem=>JSON.parse(docker('exec','-e','F='+F,'-e','Q='+quem,box+'-api-1','python','-B','-c',`
import json,os,urllib.request
import conta,people,senha
from catalog import connect,dict_row
F=os.environ['F']
with connect() as db:
    c=db.cursor(row_factory=dict_row);people.enter(c,F,'Pdonoinstancia');p='Pdonoinstancia' if os.environ['Q']=='dono' else people.holder(F,os.environ['Q']);c.execute('UPDATE people SET login=lower(person) WHERE person=%s AND login IS NULL',(p,));conta.store(c,p,senha.make('Vento leve na varanda'));l=c.execute('SELECT login FROM people WHERE person=%s',(p,)).fetchone()['login']
q=urllib.request.Request('http://127.0.0.1:8000/api/account/entrar',json.dumps(dict(quem=l,senha='Vento leve na varanda',fabrica=F)).encode(),{'Content-Type':'application/json','Origin':'https://127.0.0.1:'+os.environ['FORGEIA_PORT'],'X-Lab':'1'})
print(json.dumps(urllib.request.urlopen(q).headers.get('set-cookie')))`)).split(';')[0]
const bridge=spawn('sh',['instancia','portal',name],{stdio:'ignore',detached:true}),browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'}),errors=[];let page
async function entra(quem){
 const [k,...v]=cracha(quem).split('='),x=await browser.newContext({ignoreHTTPSErrors:true,viewport:{width:1280,height:850}});await x.addCookies([{name:k,value:v.join('='),url:origin,secure:true,httpOnly:true}])
 page=await x.newPage();await page.addInitScript(()=>localStorage.setItem('forgeia.formulario.inteiro','sim'));page.setDefaultTimeout(12000);page.on('pageerror',e=>errors.push(e.message));page.on('response',r=>{if(r.status()>=500)errors.push(r.status()+' '+r.url())})
 for(let i=0;;i++)try{await page.goto(origin);break}catch(e){if(i>30)throw e;await page.waitForTimeout(400)}
}
const ve=(t,w=page)=>w.getByText(t).first().waitFor(),press=(n,w=page)=>w.getByRole('button',{name:n,exact:true}).click(),confirma=async(n,w)=>{await press(n,w);await press(n,page.getByRole('dialog'))}
const secao=n=>page.locator('details.bloco').filter({has:page.locator(':scope > summary',{hasText:n})}),posto=n=>secao(/^Instalados/).getByRole('article',{name:n,exact:true}),pronto=n=>secao(/^Prontos/).getByRole('article',{name:n,exact:true})
const age=async(t,n)=>{await posto(n).getByRole('button',{name:t+' · '+n,exact:true}).click();await press(t,page.getByRole('dialog'))},forma=async(onde,titulo)=>{const d=onde.locator('details.operacao').filter({has:page.locator(':scope > summary',{hasText:titulo})}).first();if(!await d.evaluate(e=>e.open))await d.locator(':scope > summary').click();return d}
const foto=n=>page.screenshot({path:`.local/tmp/ensaio162-${n}.png`,fullPage:true}),kits=async quem=>{await entra(quem);await abrir(page,'Kits de trabalho')},passo=(t,n)=>posto(n).getByText('Próximo passo: '+t,{exact:false}).waitFor({timeout:60000})
const larguras=async n=>{for(const [width,height] of [[200,240],[390,850],[1920,1080],[1280,850]]){await page.setViewportSize({width,height});await page.waitForTimeout(80);assert.ok(await sobra(page)<=0,`${n}: rolagem em ${width}`)}assert.deepEqual(await acessivel(page),[],n)}
// Quem não pediu abre a tarefa que espera uma pessoa e aprova.
const decide=async()=>{await entra(D.ap);await page.goto(origin+'/trabalho/atividades');const l=page.locator('.tabela tbody tr a').first();for(let i=0;i<60&&!await l.count();i++){await page.waitForTimeout(1500);await page.reload();await page.locator('.contagem').first().waitFor()}await l.click();await page.getByText('O que decidir').first().waitFor();await foto('decidir');await press('Aprovar');await press('Confirmar · Aprovar');await page.getByRole('button',{name:'Confirmar · Aprovar'}).waitFor({state:'detached'})}
try{
 // 1 · O dono vê o que falta e instala.
 await kits('dono');await ve(/Prontos para instalar · 10/);assert.match(await pronto('Social & Conteúdo').innerText(),/Lucas \(opcional\)[\s\S]*Falta[\s\S]*imagem/);assert.match(await pronto('Social & Conteúdo').innerText(),/O kit entrega só texto/);assert.match(await pronto('Dados').innerText(),/USD/);await foto('lista');await larguras('lista')
 let f=await forma(pronto('Dados'),'Instalar');await f.getByLabel('Setor',{exact:true}).selectOption({index:1});await press('Instalar',f);await press('Instalar',page.getByRole('dialog'));await passo('Outra pessoa','Dados');console.log('· A tela diz o que falta e instala o kit como rascunho')
 // 2 · Engenharia aprova; o dono prepara e avalia; outra pessoa decide a entrega final.
 await kits('Engenharia');await age('Aprovar habilidades','Dados');await passo('Preparar','Dados')
 await kits('dono');f=await forma(posto('Dados'),'Preparar agentes');for(const c of await f.getByRole('checkbox').all())await c.check();await press('Preparar agentes',f);await passo('Avaliar os casos','Dados');await age('Avaliar','Dados');await passo('Esperar','Dados');await decide()
 await kits('dono');for(let i=0;i<30&&!await posto('Dados').getByRole('button',{name:'Ativar · Dados'}).count();i++){await page.waitForTimeout(1000);await press('Atualizar módulo')}assert.match(await posto('Dados').innerText(),/Avaliação com contrato-1.*3 de 3 tarefa\(s\) sem correção, 2 de 2 conferência.*Custo: USD/);await foto('avaliado');await larguras('avaliado');await age('Ativar','Dados');await passo('Nenhum','Dados');console.log('· Aprovado, preparado, avaliado com nota e custo, e ativado, cada passo pela pessoa certa')
 // 3 · Uma partida de verdade: estimativa, trabalho dos agentes, decisão e entrega.
 await abrir(page,'Equipes de agentes');const e=page.getByRole('article',{name:'Pergunta com dados',exact:true}).first();await e.waitFor();f=await forma(e,/^Começar/);await f.locator('[name^=e_pergunta]').fill('Qual mês vendeu mais?');await f.locator('[name^=e_dados]').fill('mes,vendas\nmaio,30\njunho,45');await press('Ver custo e prazo',f);await ve(/Custo estimado/);await foto('estimativa');await f.locator('.estimativa button.principal').click();await ve(/EQ-\d+/);await decide()
 await entra('dono');await abrir(page,'Equipes de agentes');for(let i=0;i<30&&!/Concluída/.test(await page.locator('#rolagem').innerText());i++){await page.waitForTimeout(1000);await press('Atualizar módulo')}await ve(/Concluída/);await foto('partida');await larguras('equipes');console.log('· Partida da equipe do kit, com estimativa antes, decisão de outra pessoa e entrega concluída')
 assert.deepEqual(errors,[])
}catch(e){await page?.screenshot({path:'.local/tmp/ensaio162-falha.png',fullPage:true}).catch(()=>{});console.log(page?.url(),errors,await page?.locator('.erro,[role=alert],[role=status]').allInnerTexts());throw e}finally{await browser.close();try{process.kill(-bridge.pid)}catch{}}
