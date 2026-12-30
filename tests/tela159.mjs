// Etapa 159 na tela, na simulação: escrever tarefas com critério, começar uma equipe, responder em Minhas atividades e ver a entrega conferida.
// Uso: node tests/tela159.mjs
import assert from 'node:assert/strict'
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import {abrir,acessivel,aceita,origin,sobra,vai} from './ui.mjs'
const tag=Date.now().toString(36).slice(-5),erros=[],browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'}),page=await (await browser.newContext({viewport:{width:1280,height:850}})).newPage()
await aceita(page);page.setDefaultTimeout(9000);page.on('pageerror',e=>erros.push(e.message));page.on('response',r=>{if(r.status()>=500)erros.push(r.status()+' '+r.url())})
const ve=(t,w=page)=>w.getByText(t).first().waitFor(),cartao=t=>page.locator('article.evo-card').filter({has:page.getByRole('heading',{name:t})}).last()
const op=async(c,t)=>{const d=c.locator('details.operacao').filter({has:page.locator('summary').getByText(t,{exact:true})}).first();await d.evaluate(e=>{e.open=true});return d}
async function sizes(tag){for(const [width,height] of [[200,240],[390,850],[850,390],[800,1100],[1920,1080],[3840,2160],[1280,850]]){await page.setViewportSize({width,height});await page.waitForTimeout(80);const x=await sobra(page);await page.screenshot({path:`.local/tmp/tela159-${tag}-${width}.png`});assert.ok(x<=0,`${tag}: rolagem de ${x} em ${width}`)}assert.deepEqual(await acessivel(page),[],tag)}
const pessoa=async(p,tela)=>{await page.goto(origin);await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption(p);await page.locator('#rolagem').waitFor();await abrir(page,tela)}
const nome='Equipe '+tag
try{
 await pessoa('Ana','Equipes de agentes');await ve('Montar uma equipe')
 let f=page.locator('form').filter({has:page.getByRole('button',{name:'Criar equipe',exact:true})}).last();await f.locator('[name=titulo]').fill(nome)
 await f.locator('[name=agentes]').first().evaluate(e=>{if(e.matches('select')){const o=[...e.options].find(o=>/João/.test(o.text))||e.options[0];o.selected=true;e.dispatchEvent(new Event('change',{bubbles:true}))}else throw Error('campo')}).catch(async()=>{await f.locator('input[type=checkbox]').first().check()})
 await f.getByRole('button',{name:'Criar equipe',exact:true}).click();await ve('Rascunho',cartao(nome))
 // 1 · Critério vago é recusado com o que fazer; o certo é gravado.
 let d=await op(cartao(nome),'Nova tarefa');await d.locator('[name=nome]').fill('Levantar');await d.locator('[name=descricao]').fill('Levante as regras do cadastro');await d.locator('[name=itens]').fill('um bom relatório')
 await d.locator('[name=agente]').evaluate(e=>{const o=[...e.options].find(o=>o.value);e.value=o.value;e.dispatchEvent(new Event('change',{bubbles:true}))})
 await d.locator('[name=quando]').selectOption({label:'Depois da entrega'});await d.locator('[name=faz]').selectOption({label:'Escolher uma opção'});await d.locator('[name=pergunta]').fill('Qual versão vale?');await d.locator('[name=opcoes]').fill('Curta\nLonga')
 await sizes('tarefa');await d.getByRole('button',{name:/Nova tarefa|Salvar|Gravar/}).last().click();await page.locator('.erro,[role=alert],[role=status]').filter({hasText:/não dá para conferir/}).first().waitFor();assert.equal(await d.locator('[name=descricao]').inputValue(),'Levante as regras do cadastro','a recusa não apaga o que foi escrito')
 await d.locator('[name=itens]').fill('contém: prazo\nmínimo de itens: 2');await d.getByRole('button',{name:/Nova tarefa|Salvar|Gravar/}).last().click();await ve('1 tarefa(s)',cartao(nome))
 // 2 · Começar e responder em Minhas atividades.
 d=await op(cartao(nome),'Testar');await d.getByRole('button',{name:'Ver custo e prazo'}).click();await d.getByRole('button',{name:'Começar o teste'}).click();await ve(/Executando/,cartao(new RegExp(`^EQ-\\d+ · ${nome}`)))
 const run=(await cartao(new RegExp(`^EQ-\\d+ · ${nome}`)).getByRole('heading').first().innerText()).match(/EQ-(\d+)/)[1],titulo=new RegExp(`^EQ-${run} · `)
 for(let i=0;i<30;i++){if(/Espera uma pessoa/.test(await cartao(titulo).innerText()))break;await page.waitForTimeout(1000);await vai(page,'/trabalho/atividades');await page.waitForTimeout(300);await abrir(page,'Equipes de agentes')}
 await ve(/Espera uma pessoa/,cartao(titulo));await sizes('partida')
 await vai(page,'/trabalho/atividades?busca=EQ-'+run);await page.locator('.lista-padrao [data-id] a').filter({hasText:'EQ-'+run}).first().click()
 await ve('Qual versão vale?');await sizes('atividade');const s=page.locator('main select').filter({has:page.locator('option',{hasText:'Curta'})}).first()
 if(await s.count())await s.selectOption({label:'Curta'});else{await page.getByRole('button',{name:/Responder/}).first().click();await page.locator('select').filter({has:page.locator('option',{hasText:'Curta'})}).first().selectOption({label:'Curta'})}
 await page.getByRole('button',{name:/^(Responder|Enviar|Confirmar)/}).last().click();await page.waitForTimeout(3500)
 // 3 · A entrega aparece com itens, versão, modelo e o selo Simulado.
 await abrir(page,'Equipes de agentes');for(let i=0;i<15&&!/Concluída/.test(await cartao(titulo).innerText());i++){await vai(page,'/trabalho/atividades');await page.waitForTimeout(300);await abrir(page,'Equipes de agentes');await page.waitForTimeout(700)}
 await ve('Concluída',cartao(titulo));await ve('2 de 2',cartao(titulo));await ve(/Simulado/,cartao(titulo));await cartao(titulo).getByRole('button',{name:'Ver entregas'}).click();await ve(/contém: prazo: cumprido/);await sizes('entrega')
 assert.deepEqual(erros,[]);console.log('tela159 OK',run)
}catch(e){await page.screenshot({path:'.local/tmp/tela159-falha.png',fullPage:true}).catch(()=>{});console.log(page.url(),erros,await page.locator('.erro,[role=alert],[role=status]').allInnerTexts());throw e}finally{await browser.close()}
