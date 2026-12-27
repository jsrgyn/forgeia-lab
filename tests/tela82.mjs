// Etapa 82, refeita na 134 · a mesma ligação vista do agente e da base: pedir, aprovar por outra pessoa, testar e tirar o acesso.
// Uso: node tests/tela82.mjs <base ativa criada pela tela81>
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {abrir,acessivel,escolhe,sobra} from './ui.mjs'
const alias=process.argv[2];assert.ok(alias,'Informe a base impressa por tests/tela81.mjs')
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'}),origin='http://127.0.0.1:4232',errors=[]
try{
 const page=await browser.newPage({viewport:{width:1280,height:850}});page.setDefaultTimeout(12000)
 page.on('pageerror',e=>errors.push(e.message));page.on('response',r=>{if(r.status()>=400)errors.push(r.status()+' '+r.url())})
 await page.route('**/*',r=>new URL(r.request().url()).origin===origin?r.continue():r.abort());await page.goto(origin)
 const click=(name,o=page)=>o.getByRole('button',{name,exact:true}).click(),como=async p=>{await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption(p);await page.waitForTimeout(500)},janela=page.getByRole('dialog')
 const tela=async tag=>{for(const [width,height] of [[390,850],[850,390],[800,850],[1920,1080],[1280,850]]){await page.setViewportSize({width,height});await page.waitForTimeout(80);await page.screenshot({path:`.local/tmp/rag82-${tag}-${width}.png`});assert.ok(await sobra(page)<=0,tag+' rolagem em '+width)}assert.deepEqual(await acessivel(page),[],tag)}
 // Ana pede a ligação na ficha do agente.
 await como('Ana');await abrir(page,'Pessoas e agentes');await page.getByLabel('Buscar por nome, função ou setor').fill('Rui agente');await page.getByRole('link',{name:'Rui agente',exact:true}).click();await page.getByRole('tab',{name:'Conhecimento'}).click()
 await click('Ligar uma base');const form=page.getByRole('form',{name:'Ligar uma base a este agente'});await escolhe(form,'Base',new RegExp('^'+alias),alias);await click('Pedir ligação');await page.getByText('Preencha este campo').waitFor();await page.getByLabel('Motivo',{exact:true}).fill('Responder o prazo das mudas.')
 await form.locator('summary',{hasText:'Como usar os documentos'}).click();await form.getByRole('group',{name:'Documentos que entram sempre'}).getByLabel('Mudas').check();await tela('pedir');await click('Pedir ligação')
 const linha=page.locator('.soltos li').filter({hasText:alias});await linha.getByText('Espera aprovação').waitFor();await linha.getByText('Quem decide:',{exact:false}).waitFor();assert.equal(await linha.getByRole('button',{name:'Aprovar ligação'}).count(),0,'quem pede não aprova');await tela('agente')
 // Davi (Operações) aprova pela tela de ligações.
 await como('Davi');await abrir(page,'Conhecimento e RAG');await page.getByLabel('Buscar por quem usa, base ou motivo').fill(alias);await page.getByRole('row').filter({hasText:alias}).getByRole('link').click();await page.getByText('Responder o prazo das mudas.').last().waitFor();await click('Aprovar ligação');await click('Aprovar ligação',janela);await page.locator('.registro-topo .selo').getByText('Em vigor').waitFor();await tela('ligacao')
 // Ana vê o que o agente receberia.
 await como('Ana');await abrir(page,'Testar conhecimento');const prova=page.locator('.testar form');await escolhe(prova,'Agente',/^Rui agente/,'Rui agente');await page.getByLabel('Pergunta ou tarefa').fill('Qual o prazo de revisão das mudas?');await click('Ver o que o agente receberia');await page.locator('.trechos li').filter({hasText:alias}).filter({hasText:'quarenta dias'}).waitFor();await tela('testar')
 // Na base aparece o mesmo registro, com quem aprovou. Tirar o acesso vale na hora.
 await page.goto(origin+'/conhecimento/bases/'+alias+'?ver=usa');await page.locator('.soltos li').filter({hasText:'Rui agente'}).getByText('aprovada por Davi',{exact:false}).waitFor();await tela('base');await click('Tirar acesso');await janela.getByLabel('Motivo').fill('Fim do ensaio.');await click('Tirar acesso',janela);await page.locator('.soltos li').getByText('Encerrada').waitFor()
 await abrir(page,'Testar conhecimento');await escolhe(prova,'Agente',/^Rui agente/,'Rui agente');await page.getByLabel('Pergunta ou tarefa').fill('Qual o prazo de revisão das mudas?');await click('Ver o que o agente receberia');await page.getByRole('heading',{name:'O que o agente receberia'}).waitFor();assert.equal(await page.locator('.trechos li').filter({hasText:alias}).count(),0)
 // Endereço antigo da tela de vínculos, com o agente, vira filtro.
 await page.goto(origin+'/conhecimento/bases/abc?aba=ligar-a-agentes');await page.waitForFunction(()=>location.search==='?aba=quem-usa&agente=abc')
 await abrir(page,'Conteúdo das bases');await page.getByLabel('Buscar por documento, base ou autor').fill(alias);await page.getByRole('row').filter({hasText:alias}).waitFor();await tela('conteudo')
 assert.deepEqual(errors,[]);console.log(alias,'ligação pedida no agente, aprovada por outra pessoa, vista na base, testada e retirada')
}catch(e){console.log(errors,await browser.contexts()[0].pages()[0].getByRole('alert').allInnerTexts());await browser.contexts()[0].pages()[0].screenshot({path:'.local/tmp/falha82.png'});throw e}finally{await browser.close()}
