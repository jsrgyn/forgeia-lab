// Etapa 164 na tela, na simulação: tabela de padrões, equipe de votação criada pelo padrão, testada, começada com prazo e prioridade, e o que cada agente acrescentou.
// Uso: node tests/tela164.mjs
import assert from 'node:assert/strict'
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import {abrir,acessivel,aceita,origin,sobra,vai} from './ui.mjs'
const tag=Date.now().toString(36).slice(-5),erros=[],browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'}),page=await (await browser.newContext({viewport:{width:1280,height:850}})).newPage()
await aceita(page);page.setDefaultTimeout(9000);page.on('pageerror',e=>erros.push(e.message));page.on('response',r=>{if(r.status()>=500)erros.push(r.status()+' '+r.url())})
const ve=(t,w=page)=>w.getByText(t).first().waitFor(),cartao=t=>page.locator('article.evo-card').filter({has:page.getByRole('heading',{name:t})}).last()
const op=async(c,t)=>{const d=c.locator('details.operacao').filter({has:page.locator('summary').getByText(t,{exact:true})}).first();await d.evaluate(e=>{e.open=true});return d}
async function sizes(tag){for(const [width,height] of [[200,240],[390,850],[850,390],[800,1100],[1920,1080],[3840,2160],[1280,850]]){await page.setViewportSize({width,height});await page.waitForTimeout(80);const x=await sobra(page);await page.screenshot({path:`.local/tmp/tela164-${tag}-${width}.png`});assert.ok(x<=0,`${tag}: rolagem de ${x} em ${width}`)}assert.deepEqual(await acessivel(page),[],tag)}
const pessoa=async(p,tela)=>{await page.goto(origin);await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption(p);await page.locator('#rolagem').waitFor();await abrir(page,tela)}
const nome='Voto '+tag,equipe=new RegExp('^'+nome),espera=async(titulo,rx,n=60)=>{for(let i=0;i<n;i++){if(rx.test(await cartao(titulo).innerText()))return;await page.waitForTimeout(1000);await vai(page,'/trabalho/atividades');await page.waitForTimeout(250);await abrir(page,'Equipes de agentes')}throw Error('não chegou a '+rx)}
const secao=t=>page.locator('details.bloco').filter({has:page.locator('summary strong').getByText(t,{exact:true})}),abre=async d=>{await d.evaluate(e=>{e.open=true})}
const partida=async()=>{const h=page.getByRole('heading',{name:new RegExp(`^EQ-\\d+ · ${nome}`)}).first();await h.waitFor();return new RegExp(`^${(await h.innerText()).match(/EQ-\d+/)[0]} · `)}
try{
 await pessoa('Ana','Equipes de agentes');let s=secao('Jeitos de trabalhar junto');await abre(s);assert.equal(await s.locator('tbody tr').count(),7);await ve('Quando não usar',s);await sizes('padroes')
 let d=await op(s,'Usar padrão');await d.locator('[name=modelo]').selectOption({label:'Votação'});await d.locator('[name=titulo]').fill(nome);await d.getByRole('button',{name:'Usar padrão'}).click()
 await ve('Rascunho',cartao(equipe));const preparar=cartao(equipe).getByRole('button',{name:/^Preparar agentes/});if(await preparar.count()){await preparar.click();await preparar.waitFor({state:'detached'})}
 d=await op(cartao(equipe),'Mudar tarefa: Votar');await sizes('tarefa')
 d=await op(cartao(equipe),'Testar');await d.locator('input,textarea').first().fill('Abrir no sábado?');await d.getByRole('button',{name:'Ver custo e prazo'}).click();await d.getByRole('button',{name:'Começar o teste'}).click();let r=await partida()
 const n=r.source.match(/EQ-\d+/)[0];await espera(r,/^EQ.*(Concluída|Espera uma pessoa)/)
 if(/^EQ.*Espera uma pessoa/.test(await cartao(r).innerText())){await pessoa('Davi','Equipes de agentes');await vai(page,'/trabalho/atividades?busca='+n);await page.locator('.lista-padrao [data-id] a').filter({hasText:n}).first().click();await page.getByRole('button',{name:/^Aprovar/}).first().click();await page.getByRole('button',{name:'Confirmar · Aprovar'}).click();await page.waitForTimeout(2500);await pessoa('Ana','Equipes de agentes');await espera(r,/^EQ.*Concluída/)}
 await cartao(r).getByRole('button',{name:'Ver o que cada agente acrescentou'}).click();await page.getByText(/entrega\(s\); \d+% do resultado/).nth(2).waitFor();await sizes('contribuicao')
 await cartao(equipe).getByRole('button',{name:/^Ativar/}).click();await ve('Ativa',cartao(equipe));d=await op(cartao(equipe),'Começar');await d.locator('textarea').first().fill('Abrir no domingo?');await d.getByLabel(/^Precisa até/).fill('2099-01-02');await d.getByLabel(/^Prioridade/).selectOption({label:'Alta'});await d.locator('[name=demora]').first().check();await sizes('comecar')
 await d.getByRole('button',{name:'Ver custo e prazo'}).click();await d.getByRole('button',{name:'Começar agora'}).click();await page.waitForTimeout(1500);r=await partida();assert.notEqual(r.source.match(/EQ-\d+/)[0],n);await cartao(r).getByRole('button',{name:/^Cancelar/}).click();await ve('Cancelada',cartao(r))
 assert.deepEqual(erros,[]);console.log('tela164 OK')
}catch(e){await page.screenshot({path:'.local/tmp/tela164-falha.png',fullPage:true}).catch(()=>{});console.log(page.url(),erros,await page.locator('.erro,[role=alert],[role=status]').allInnerTexts());throw e}finally{await browser.close()}
