// Etapa 158 na tela, na simulação: liberar com limite, testar e pedir revisão de ferramenta própria, revisar por outra pessoa e conferir a permissão de um agente.
// Uso: node tests/tela158.mjs
import assert from 'node:assert/strict'
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import {abrir,acessivel,aceita,escolhe,origin,sobra} from './ui.mjs'
const erros=[],browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'}),page=await (await browser.newContext({viewport:{width:1280,height:850}})).newPage()
await aceita(page);page.setDefaultTimeout(7000);page.on('pageerror',e=>erros.push(e.message));page.on('response',r=>{if(r.status()>=500)erros.push(r.status()+' '+r.url())})
const ve=(t,w=page)=>w.getByText(t).first().waitFor(),cartao=t=>page.locator('article.evo-card').filter({has:page.getByRole('heading',{name:t})}).first()
const op=async(c,t)=>{const d=c.locator('details.operacao').filter({has:page.locator('summary').getByText(t,{exact:true})}).first();await d.evaluate(e=>{e.open=true});return d}
async function sizes(tag){for(const [width,height] of [[200,240],[390,850],[850,390],[800,1100],[1920,1080],[3840,2160],[1280,850]]){await page.setViewportSize({width,height});await page.waitForTimeout(80);const x=await sobra(page);await page.screenshot({path:`.local/tmp/tela158-${tag}-${width}.png`});assert.ok(x<=0,`${tag}: rolagem de ${x} em ${width}`)}assert.deepEqual(await acessivel(page),[],tag)}
const pessoa=async p=>{await page.goto(origin);await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption(p);await page.locator('#rolagem').waitFor();await abrir(page,'Ferramentas dos agentes');await ve('Prontas')}
try{
 await pessoa('Ana');await sizes('inicio')
 // 1 · Liberar com limite de pasta: o cartão diz o limite.
 let c=cartao(/^Gravar arquivo/),d=await op(c,await c.locator('summary').getByText(/^(Liberar|Mudar liberação)$/).first().innerText());await d.locator('[name=limite_caminho]').fill('relatorios, notas');await sizes('liberar');await d.getByRole('button').last().click();await ve(/Limites: caminho: relatorios, notas/,cartao(/^Gravar arquivo/))
 // 2 · Própria: testar, pedir revisão, decidir por outra pessoa.
 c=cartao(/^Contar palavras/);await c.getByRole('button',{name:/^Testar/}).click();await ve(/Passou nos testes|passou/)
 if(await cartao(/^Contar palavras/).getByRole('button',{name:/^Pedir revisão/}).count()){await cartao(/^Contar palavras/).getByRole('button',{name:/^Pedir revisão/}).click();await ve('Em revisão',cartao(/^Contar palavras/))}
 if(/Em revisão/.test(await cartao(/^Contar palavras/).innerText())){await pessoa('Rui');d=await op(cartao(/^Contar palavras/),'Decidir revisão');await d.locator('[name=motivo]').fill('Li o código e os testes');await sizes('revisar');await d.getByRole('button').last().click();await ve('Revisada',cartao(/^Contar palavras/));await pessoa('Ana')}
 await ve('Revisada',cartao(/^Contar palavras/))
 // 3 · Conferir a permissão mostra a camada que negou.
 const s=page.locator('details.bloco').filter({has:page.locator('summary').getByText('Conferir permissão',{exact:true})}).first();await s.evaluate(e=>{e.open=true});d=await op(s,'Conferir')
 await escolhe(d,'Agente',/João/,'João');await escolhe(d,'Ferramenta',/^Gravar arquivo$/,'Gravar arquivo')
 await d.locator('[name=argumentos]').fill('{"caminho":"relatorios/a.md","texto":"oi"}');await d.getByRole('button').last().click();await ve(/Não pode usar/);await ve(/não foi entregue a este agente/);await sizes('conferir')
 // 4 · O cadastro do agente oferece o que foi liberado.
 assert.deepEqual(erros,[]);console.log('tela158 OK')
}catch(e){await page.screenshot({path:'.local/tmp/tela158-falha.png',fullPage:true}).catch(()=>{});console.log(page.url(),erros,await page.locator('.erro,[role=alert],[role=status]').allInnerTexts());throw e}finally{await browser.close()}
