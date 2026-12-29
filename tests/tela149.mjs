// Formulário longo em passos: erro prende no passo, voltar guarda o texto, resumo antes de enviar, rascunho recuperável e sem segredo.
// Vale para o formulário dos módulos e para o das telas próprias. Uso: . ./engine.sh; node tests/tela149.mjs
import assert from 'node:assert/strict'
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import {acessivel,origin,sobra,vai} from './ui.mjs'
import {mede} from './leitura148.mjs'
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'}),erros=[]
const ctx=await browser.newContext({viewport:{width:1280,height:850}}),page=await ctx.newPage();page.setDefaultTimeout(12000);page.on('pageerror',e=>erros.push(e.message))
const entra=async quem=>{await page.goto(origin);await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption(quem);await page.waitForSelector('#rolagem');await page.waitForTimeout(600)}
const rascunhos=()=>page.evaluate(()=>Object.entries(localStorage).filter(([k])=>k.includes(':form:')).map(([k,v])=>k+v))
const larguras=async nome=>{for(const [width,height] of [[200,240],[390,850],[800,1100],[1280,850]]){await page.setViewportSize({width,height});assert.ok(await sobra(page)<=0,nome+' '+width);assert.deepEqual(await mede(page),[],nome+' '+width);if(width>300)assert.deepEqual(await acessivel(page),[],nome+' '+width)}await page.screenshot({path:`.local/tmp/tela149-${nome}.png`})}
// Preenche o obrigatório que está à vista e ainda vazio, com um valor aceito pelo próprio controle.
const preenche=f=>f.evaluate(form=>{for(const e of form.querySelectorAll('input,select,textarea')){if(!e.getClientRects().length||!(e.required||e.getAttribute('aria-required')==='true')||e.value&&e.type!=='checkbox'||/checkbox|file/.test(e.type))continue;const v=e.tagName==='SELECT'?[...e.options].find(o=>o.value)?.value:e.type==='number'?String(Math.max(1,+e.min||1)):e.type==='date'?'2027-03-10':'Texto do roteiro';Object.getOwnPropertyDescriptor(Object.getPrototypeOf(e),'value').set.call(e,v??'');e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))}})
try{
 // 1 · Módulo descrito pelo servidor: Definir limite, dez campos.
 await entra('Ana');await page.addInitScript(()=>sessionStorage.setItem('forgeia.inteira','sim'));await page.evaluate(()=>sessionStorage.setItem('forgeia.inteira','sim'));await entra('Ana')
 const alvo=JSON.parse((await import('node:fs')).readFileSync('apps/web/telas.json','utf8')).telas.flatMap(t=>t.partes.map((p,i)=>({m:p.modulo,u:`/${t.categoria}/${t.chave}`+(i?'?aba='+p.chave:'')}))).find(x=>x.m==='Custos e orçamento').u
 const abre=async()=>{await vai(page,alvo);const d=page.locator('details.operacao').filter({has:page.getByText('Definir limite',{exact:true})}).first();await d.waitFor({state:'attached'});await d.evaluate(e=>{for(let x=e;x;x=x.parentElement)if(x.tagName==='DETAILS')x.open=true});return page.getByRole('form',{name:'Definir limite',exact:true})}
 let f=await abre();const b=n=>f.getByRole('button',{name:n,exact:true}),passo=()=>f.locator('.passo-nome').innerText()
 assert.match(await passo(),/^Passo 1 de \d/);const total=await f.evaluate(e=>[...e.elements].filter(x=>x.name).length)
 const vazio=await f.evaluate(e=>[...e.querySelectorAll('input,select,textarea')].find(x=>x.getClientRects().length&&x.required&&!x.value)?.name)
 if(vazio){await b('Continuar').click();assert.match(await passo(),/^Passo 1 /,'erro prende no passo');assert.ok(await f.locator('[aria-invalid=true]').count())}
 await larguras('modulo');await preenche(f);await f.locator('[name=tokens]').evaluate((e,v)=>{Object.getOwnPropertyDescriptor(Object.getPrototypeOf(e),'value').set.call(e,v);e.dispatchEvent(new Event('input',{bubbles:true}))},'4321');assert.equal(await f.locator('details.mais [name=tokens]').count(),0,'o que o servidor exige fica à vista');const antes=await f.evaluate(e=>[...new FormData(e)].join())
 // Senha posta no formulário não pode ir para o rascunho.
 await f.evaluate(e=>{const i=document.createElement('input');i.type='password';i.name='teste';i.id='segredo149';e.querySelector('.peca').append(i);i.value='SEGREDO-149';i.dispatchEvent(new Event('input',{bubbles:true}))});await page.waitForTimeout(700)
 const l=await rascunhos();assert.equal(l.length,1,'um rascunho');assert.ok(!l[0].includes('SEGREDO-149'),'segredo no rascunho');await f.evaluate(e=>e.querySelector('#segredo149').remove())
 await b('Continuar').click();assert.match(await passo(),/^Passo 2 /);assert.ok(await page.evaluate(()=>document.activeElement.classList.contains('passo-nome')),'foco no passo');await b('Voltar um passo').click();assert.match(await passo(),/^Passo 1 /);assert.equal(await f.evaluate(e=>[...new FormData(e)].join()),antes,'voltar guarda tudo')
 // Recarregar: o rascunho volta quando a pessoa pede.
 await entra('Ana');f=await abre();await f.getByText('Há um rascunho deste formulário').waitFor();await b('Recuperar').click();const fiel=await f.evaluate(e=>[...e.elements].filter(x=>x.value==='Texto do roteiro').length);assert.equal(fiel,(antes.match(/Texto do roteiro/g)||[]).length,'rascunho recuperado');assert.equal(await f.locator('[name=tokens]').inputValue(),'4321','quantidade de tokens não é segredo')
 for(let i=0;i<8&&!/Confira/.test(await passo());i++){await preenche(f);await b('Continuar').click()}
 assert.match(await passo(),/Confira antes de enviar/);assert.ok(await f.locator('.resumo-envio dt').count()>=5);assert.equal(await b('Continuar').count(),0);assert.match(await f.locator('.resumo-envio').innerText(),/Tokens\s+4321/);await b('Definir limite').waitFor();await larguras('resumo')
 await b('Ver tudo de uma vez').click();assert.equal(await f.locator('.passo-nome').count(),0);assert.equal(await f.evaluate(e=>[...e.elements].filter(x=>x.name).length),total,'nenhum campo a menos');await b('Preencher em passos').click()
 console.log('· módulo: passos, erro, rascunho, resumo e página inteira')
 // 2 · Tela própria: nova demanda, do primeiro passo à gravação.
 await entra('Lia');await vai(page,'/trabalho/demandas');await page.getByRole('button',{name:'Nova demanda',exact:true}).click();const g=page.locator('.registro form'),c=n=>g.getByRole('button',{name:n,exact:true});await g.locator('.passo-nome').waitFor()
 const nome='Pedido em passos '+Date.now().toString(36);await c('Continuar').click();assert.ok(await g.locator('[aria-invalid=true]').count(),'erro no passo');const problema=g.getByLabel('Problema',{exact:true});await problema.click();await problema.pressSequentially(nome);assert.equal(await problema.inputValue(),nome,'o foco fica em quem digita');await page.waitForTimeout(700);assert.ok((await rascunhos()).some(x=>x.includes(nome)))
 for(let i=0;i<8&&!/Confira/.test(await g.locator('.passo-nome').innerText());i++){for(const r of await g.locator('[role=combobox]').all())if(await r.isVisible()&&!await r.inputValue()){await r.click();await g.locator('[role=option]').first().click()}await preenche(g);const era=+(await g.locator('.passo-nome').innerText()).match(/\d+/)[0];await c('Continuar').dblclick();assert.equal(+(await g.locator('.passo-nome').innerText()).match(/\d+/)[0],era+1,'clique duplo anda um passo só')}
 assert.equal(await g.count(),1);await larguras('demanda');assert.ok((await g.locator('.resumo-envio').innerText()).includes(nome));await g.locator('.barra-fixa button.principal').click();await page.locator('.registro h2').filter({hasText:nome}).waitFor();assert.ok(!(await rascunhos()).some(x=>x.includes(nome)),'rascunho sai depois de gravar')
 console.log('· tela própria: demanda criada em passos')
 assert.deepEqual(erros,[]);console.log('tela149 OK')
}catch(e){await page.screenshot({path:'.local/tmp/tela149-erro.png'}).catch(()=>{});throw e}finally{await browser.close()}
