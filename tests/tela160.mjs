// Etapa 160 na tela, na simulação: pessoa leiga monta uma equipe de um modelo pronto, prepara, testa, aprova, ativa e começa um caso.
// Uso: node tests/tela160.mjs
import assert from 'node:assert/strict'
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import {abrir,acessivel,aceita,origin,sobra,vai} from './ui.mjs'
const tag=Date.now().toString(36).slice(-5),erros=[],browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'}),page=await (await browser.newContext({viewport:{width:1280,height:850}})).newPage()
await aceita(page);page.setDefaultTimeout(9000);page.on('pageerror',e=>erros.push(e.message));page.on('response',r=>{if(r.status()>=500)erros.push(r.status()+' '+r.url())})
const ve=(t,w=page)=>w.getByText(t).first().waitFor(),cartao=t=>page.locator('article.evo-card').filter({has:page.getByRole('heading',{name:t})}).last()
const op=async(c,t)=>{const d=c.locator('details.operacao').filter({has:page.locator('summary').getByText(t,{exact:true})}).first();await d.evaluate(e=>{e.open=true});return d}
async function sizes(tag){for(const [width,height] of [[200,240],[390,850],[850,390],[800,1100],[1920,1080],[3840,2160],[1280,850]]){await page.setViewportSize({width,height});await page.waitForTimeout(80);const x=await sobra(page);await page.screenshot({path:`.local/tmp/tela160-${tag}-${width}.png`});assert.ok(x<=0,`${tag}: rolagem de ${x} em ${width}`)}assert.deepEqual(await acessivel(page),[],tag)}
const pessoa=async(p,tela)=>{await page.goto(origin);await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption(p);await page.locator('#rolagem').waitFor();await abrir(page,tela)}
const nome='Documentos '+tag,equipe=new RegExp('^'+nome),espera=async(titulo,rx,n=60)=>{for(let i=0;i<n;i++){if(rx.test(await cartao(titulo).innerText()))return;await page.waitForTimeout(1000);await vai(page,'/trabalho/atividades');await page.waitForTimeout(250);await abrir(page,'Equipes de agentes')}throw Error('não chegou a '+rx)}
const secao=t=>page.locator('details.bloco').filter({has:page.locator('summary strong').getByText(t,{exact:true})}),abre=async d=>{await d.evaluate(e=>{e.open=true})}
const partida=async()=>{const h=page.getByRole('heading',{name:new RegExp(`^EQ-\\d+ · ${nome}`)}).first();await h.waitFor();return new RegExp(`^${(await h.innerText()).match(/EQ-\d+/)[0]} · `)}
const inicio=Date.now()
try{
 await pessoa('Ana','Equipes de agentes');let s=secao('Preciso de uma equipe?');await abre(s);await abre(s.locator('details.operacao').first());await s.getByRole('button',{name:'Ver recomendação'}).click();await ve('Um agente só');await sizes('ajuda')
 // 1 · Modelo pronto vira rascunho; preparar põe os agentes novos em uso.
 s=secao('Montagem rápida');await abre(s);let d=await op(s,'Usar modelo pronto');await d.locator('[name=modelo]').selectOption({label:'Escrever e revisar um documento'});await d.locator('[name=titulo]').evaluate(e=>{for(let p=e.closest('details');p;p=p.parentElement?.closest('details'))p.open=true});await d.locator('[name=titulo]').fill(nome);await d.getByRole('button',{name:'Usar modelo pronto'}).click()
 await ve('Rascunho',cartao(equipe));const preparar=cartao(equipe).getByRole('button',{name:/^Preparar agentes/});if(await preparar.count()){await preparar.click();await preparar.waitFor({state:'detached'})}
 assert.equal(await cartao(equipe).getByRole('button',{name:/^Ativar/}).count(),0,'sem teste não ativa')
 // 2 · Teste: vê custo, prazo e quem decide; mudar um campo derruba a estimativa.
 d=await op(cartao(equipe),'Testar');await d.getByRole('button',{name:'Ver custo e prazo'}).click();await ve('Quem decide',d);await ve(/Davi/,d);await sizes('estimativa');await d.locator('input,textarea').first().fill('Como trocar a senha');await d.getByRole('button',{name:'Começar o teste'}).waitFor({state:'detached'})
 await d.getByRole('button',{name:'Ver custo e prazo'}).click();await d.getByRole('button',{name:'Começar o teste'}).click();let r=await partida();await espera(r,/Espera uma pessoa/);const n=r.source.match(/EQ-\d+/)[0]
 // 3 · Quem pediu não aprova; outra pessoa aprova em Minhas atividades.
 const aprova=async n=>{await pessoa('Davi','Equipes de agentes');await vai(page,'/trabalho/atividades?busca='+n);await page.locator('.lista-padrao [data-id] a').filter({hasText:n}).first().click();await page.getByRole('button',{name:/^Aprovar/}).first().click();await page.getByRole('button',{name:'Confirmar · Aprovar'}).click();await page.waitForTimeout(2500);await pessoa('Ana','Equipes de agentes')}
 await aprova(n);await espera(r,/^EQ.*Concluída/);await cartao(equipe).getByRole('button',{name:/^Ativar/}).click();await ve('Ativa',cartao(equipe))
 // 4 · Caso de verdade.
 d=await op(cartao(equipe),'Começar');await d.locator('[name=e_assunto]').fill('Como pedir férias');await d.getByRole('button',{name:'Ver custo e prazo'}).click();await d.getByRole('button',{name:'Começar agora'}).click();for(let i=0;i<40;i++){await page.waitForTimeout(500);r=await partida();if(r.source.match(/EQ-\d+/)[0]!==n)break}assert.notEqual(r.source.match(/EQ-\d+/)[0],n);const min=(Date.now()-inicio)/60000
 await cartao(r).getByRole('button',{name:/^Cancelar/}).click();await ve('Cancelada',cartao(r));await op(cartao(r),'Repetir a partir de uma tarefa');await sizes('partida');await op(cartao(equipe),'Ajustar equipe');await sizes('ajustar')
 assert.deepEqual(erros,[]);console.log('tela160 OK · do modelo ao primeiro caso em',min.toFixed(1),'min, pelo robô')
}catch(e){await page.screenshot({path:'.local/tmp/tela160-falha.png',fullPage:true}).catch(()=>{});console.log(page.url(),erros,await page.locator('.erro,[role=alert],[role=status]').allInnerTexts());throw e}finally{await browser.close()}
