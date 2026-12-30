// Etapa 157 na tela, na simulação: papel e ajustes no cadastro, instrução visível, equipe criada pela tela, editada como arquivo e trazida de um projeto CrewAI.
// Uso: node tests/tela157.mjs
import assert from 'node:assert/strict'
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import {abrir,acessivel,origin,sobra} from './ui.mjs'
const tag=Date.now().toString(36).slice(-5),erros=[],browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'}),page=await (await browser.newContext({viewport:{width:1280,height:850}})).newPage()
await page.addInitScript(()=>localStorage.setItem('forgeia.formulario.inteiro','sim'));page.setDefaultTimeout(7000);page.on('pageerror',e=>erros.push(e.message));page.on('response',r=>{if(r.status()>=500)erros.push(r.status()+' '+r.url())})
const press=(n,w=page)=>w.getByRole('button',{name:n,exact:true}).first().click(),ve=(t,w=page)=>w.getByText(t).first().waitFor(),aba=t=>page.getByRole('tab',{name:t,exact:true}).click()
async function sizes(tag){for(const [width,height] of [[200,240],[390,850],[850,390],[800,1100],[1920,1080],[3840,2160],[1280,850]]){await page.setViewportSize({width,height});await page.waitForTimeout(80);const x=await sobra(page);await page.screenshot({path:`.local/tmp/tela157-${tag}-${width}.png`});assert.ok(x<=0,`${tag}: rolagem de ${x} em ${width}`)}assert.deepEqual(await acessivel(page),[],tag)}
const bloco=t=>page.locator('details.operacao').filter({has:page.locator('summary').getByText(t,{exact:true})}).last(),cartao=t=>page.locator('article.evo-card').filter({has:page.getByRole('heading',{name:t})}).last()
try{
 await page.goto(origin);await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption('Ana');await page.locator('#rolagem').waitFor()
 // 1 · Equipe pela tela, com um agente que já existe.
 await abrir(page,'Equipes de agentes');await ve('Montar uma equipe');await sizes('inicio')
 let f=page.locator('form').filter({has:page.getByRole('button',{name:'Criar equipe',exact:true})}).last();await f.locator('[name=titulo]').fill('Equipe '+tag);await f.locator('[name=objetivo]').fill('Ensaiar a tela')
 await f.locator('[name=agentes]').evaluate(e=>{const s=e.matches('select')?e:null;if(!s)throw Error('campo de agentes: '+e.outerHTML.slice(0,200));s.options[0].selected=true;s.dispatchEvent(new Event('change',{bubbles:true}))}).catch(async()=>{await f.locator('input[type=checkbox]').first().check()})
 await press('Criar equipe',f);await ve('Rascunho',cartao('Equipe '+tag))
 // 2 · O arquivo é a mesma equipe: mudar nele muda o cartão; nada é gravado antes da diferença.
 let c=cartao('Equipe '+tag),e=c.locator('details.operacao').filter({hasText:'Editar como arquivo'}).last();await e.evaluate(x=>{x.open=true});let t=e.locator('textarea');const antes=await t.inputValue();assert.match(antes,/^versao: 1\n/)
 await t.fill(antes.replace('Ensaiar a tela','Ensaiar o arquivo'));await press('Ver o que muda',e);await ve('O que muda',e);await e.getByText('Ensaiar o arquivo').last().waitFor();await sizes('diferenca');await press('Gravar como rascunho',e);await cartao('Equipe '+tag).getByText('Ensaiar o arquivo').first().waitFor()
 // 3 · Arquivo recusado: diz a linha e o motivo.
 e=bloco('Conferir arquivo de equipe');await e.evaluate(x=>{x.open=true});await e.locator('textarea').fill('versao: 1\nnome: x\ninventado: sim\n');await press('Ver o que muda',e);await page.locator('.erro,[role=alert],[role=status]').filter({hasText:/linha 3/i}).first().waitFor()
 // 4 · Projeto CrewAI: traduz e lista o que ficou de fora.
 e=bloco('Conferir projeto CrewAI');await e.evaluate(x=>{x.open=true});await e.locator('textarea').nth(0).fill(`analista_${tag}:\n  role: Analista\n  goal: Entender {tema}\n  backstory: Trabalha com cadastro.\n  allow_code_execution: true\n`)
 await e.locator('textarea').nth(1).fill(`levantar_${tag}:\n  description: Levante as regras de {tema}\n  expected_output: Lista com cinco regras\n  agent: analista_${tag}\n`);await press('Traduzir',e);await e.getByText(/allow_code_execution/).first().waitFor();await sizes('crewai')
 // 5 · Agente: a instrução final, por parte e origem.
 await abrir(page,'Pessoas e agentes');await page.locator('main').getByRole('link').filter({hasText:/\w/}).first().waitFor();await page.locator('main table a, main .cartoes a').first().click();await page.locator('.registro').waitFor()
 await aba('O que o modelo recebe');await ve('Regras da plataforma');await ve('Ajustes que valem');await sizes('instrucao');await aba('Comparar versões');await ve(/mesmas perguntas/);await sizes('versoes')
 await press('Mudar dados');await page.getByRole('navigation',{name:'Passos do cadastro'}).getByRole('button',{name:/Como age/}).click()
 for(const l of ['Papel','Objetivo','História'])await page.getByLabel(l,{exact:true}).waitFor()
 await page.getByLabel(/Pode delegar/).first().waitFor();await sizes('como-age')
 assert.deepEqual(erros,[]);console.log('tela157 OK')
}catch(e){await page.screenshot({path:'.local/tmp/tela157-falha.png',fullPage:true}).catch(()=>{});console.log(page.url(),erros,await page.locator('.erro,[role=alert],[role=status]').allInnerTexts());throw e}finally{await browser.close()}
