// Parte de tests/ensaio156.py: a fase inteira pela tela, com o servidor de contrato no lugar dos provedores.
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
    c=db.cursor(row_factory=dict_row);people.enter(c,F,'Pdonoinstancia');p='Pdonoinstancia' if os.environ['Q']=='dono' else people.holder(F,os.environ['Q']);conta.store(c,p,senha.make('Vento leve na varanda'));l=c.execute('SELECT login FROM people WHERE person=%s',(p,)).fetchone()['login']
q=urllib.request.Request('http://127.0.0.1:8000/api/account/entrar',json.dumps(dict(quem=l,senha='Vento leve na varanda',fabrica=F)).encode(),{'Content-Type':'application/json','Origin':'https://127.0.0.1:'+os.environ['FORGEIA_PORT'],'X-Lab':'1'})
print(json.dumps(urllib.request.urlopen(q).headers.get('set-cookie')))`)).split(';')[0]
const bridge=spawn('sh',['instancia','portal',name],{stdio:'ignore',detached:true}),browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'}),errors=[];let page
async function entra(quem){
 const [k,...v]=cracha(quem).split('='),x=await browser.newContext({ignoreHTTPSErrors:true,viewport:{width:1280,height:850}});await x.addCookies([{name:k,value:v.join('='),url:origin,secure:true,httpOnly:true}])
 page=await x.newPage();await page.addInitScript(()=>localStorage.setItem('forgeia.formulario.inteiro','sim'));page.setDefaultTimeout(12000);page.on('pageerror',e=>errors.push(e.message));page.on('response',r=>{if(r.status()>=500)errors.push(r.status()+' '+r.url())})
 for(let i=0;;i++)try{await page.goto(origin);break}catch(e){if(i>30)throw e;await page.waitForTimeout(400)}
}
const ve=(t,w=page)=>w.getByText(t).first().waitFor(),press=(n,w=page)=>w.getByRole('button',{name:n,exact:true}).click(),confirma=async(n,w)=>{await press(n,w);await press(n,page.getByRole('dialog'))}
const registros=async()=>{for(const s of await page.locator('details:not([open]) > summary').filter({hasText:/Ver registro/}).all())await s.click()},oper=async(rot,w)=>{const s=w.locator('details.operacao:not([open]) > summary').filter({hasText:rot});if(await s.count())await s.first().click()}
const cartao=t=>page.locator('article').filter({has:page.getByText(t,{exact:false})}).filter({has:page.getByRole('button',{name:'Conferir chave'})}).last(),foto=n=>page.screenshot({path:`.local/tmp/ensaio156-${n}.png`,fullPage:true})
const libera=async(conta,modelo,preencher)=>{await registros();let c=cartao(conta);await confirma('Conferir chave',c);await cartao(conta).getByText('Verificada em',{exact:false}).first().waitFor();await registros();c=cartao(conta);await oper('Liberar modelo',c);await c.getByLabel('Modelo',{exact:true}).first().fill(modelo);await page.locator('[role=option]').filter({hasText:modelo}).first().click();await preencher(c);await c.locator('[name=fonte]').fill('Página de preços de ensaio');await press('Liberar',c);await ve(new RegExp(modelo+' liberado para'))}
try{
 // 1 · O dono lê os termos, confere as chaves e libera os modelos.
 await entra('dono');await page.goto(origin+'/inteligencia/modelos?aba=conexoes');await ve(D.ok);await registros();const c=cartao(D.ok);await oper('Conferir termos do fornecedor',c);await c.locator('[name=result]').selectOption('aprovar');await c.locator('[name=note]').fill('Li os termos de uso de dados');await press('Registrar decisão',c);await ve('Decisão registrada')
 await libera(D.ok,'contrato-1',async c=>{await c.locator('[name=preco_entrada]').fill('1');await c.locator('[name=preco_saida]').fill('2')});await libera(D.midia,'gemini-3.1-flash-image',async c=>{await c.locator('[name=preco_peca]').fill('0.04')});await foto('conexoes');console.log('· Termos, chave conferida e modelos liberados pela tela')
 // 2 · Quem escreve a demanda pede o trabalho e lê a entrega com modelo e custo.
 await entra('Autoria');await abrir(page,'Demandas');await page.locator('tr[data-id="D01"]').getByRole('link').click();await page.getByRole('heading',{level:2,name:/D01/}).waitFor();await page.getByRole('tab',{name:'Trabalhos dos agentes'}).click();const j=page.getByRole('tabpanel');await ve(/quem responde: contrato-1 · OpenAI/,j);await press('Solicitar · Analista',j);await j.getByRole('heading',{name:'Analista · Concluído'}).waitFor({timeout:60000});await ve(/contrato-1 · OpenAI/,j);await ve(/USD 0[.,]/,j);await j.locator('summary',{hasText:'Passos do agente'}).click();await ve(/Contexto montado/,j);await foto('trabalho');console.log('· Trabalho pedido e entregue, com modelo, custo e passos')
 // 3 · Uma imagem, com custo antes e depois.
 await entra('dono');await abrir(page,'Produção de mídia');const f=page.locator('form').filter({has:page.getByRole('button',{name:'Gerar imagem',exact:true})}).last();await f.locator('[name=titulo]').fill('Barraca do ensaio');await f.locator('[name=texto]').fill('Barraca de frutas na praça');await press('Gerar imagem',f);const k=()=>page.locator('article').filter({has:page.getByRole('heading',{name:'Barraca do ensaio'})}).first();for(const t=Date.now();;){await page.reload();await page.locator('.modulo[data-pronto=true]').waitFor();const v=page.locator('details:not([open]) > summary').filter({hasText:'Peças encerradas'});if(await v.count())await v.first().click();if(await k().getByText('Pronta',{exact:true}).count())break;assert.ok(Date.now()-t<60000,'a imagem não ficou pronta');await page.waitForTimeout(1500)}
 await ve(/Custo lançado: USD 0.04/,k());await foto('imagem');console.log('· Imagem gerada, com custo lançado e arquivo para decidir')
 // 4 · O gasto aparece em Custos.
 await abrir(page,'Custos e orçamento');await ve(/Medido:/);await foto('custos');for(const [width,height] of [[390,850],[1280,850]]){await page.setViewportSize({width,height});await page.waitForTimeout(80);assert.ok(await sobra(page)<=0,'rolagem em '+width)}
 assert.deepEqual(errors,[])
}catch(e){await page?.screenshot({path:'.local/tmp/ensaio156-falha.png',fullPage:true}).catch(()=>{});console.log(page?.url(),errors,await page?.locator('.erro,[role=alert],[role=status]').allInnerTexts());throw e}finally{await browser.close();try{process.kill(-bridge.pid)}catch{}}
