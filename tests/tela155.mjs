// Etapa 155 na tela, na simulação: liberar modelo de mídia, pedir peça, confirmar custo, cadeia até a decisão e o selo em Arquivos produzidos.
// Uso: node tests/tela155.mjs (depois de sh tests/suite.sh midia155_sim, que deixa a conexão de mídia pronta)
import assert from 'node:assert/strict'
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import {abrir,acessivel,origin,sobra} from './ui.mjs'
const tag=Date.now().toString(36).slice(-5),erros=[],browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'}),page=await (await browser.newContext({viewport:{width:1280,height:850}})).newPage()
await page.addInitScript(()=>localStorage.setItem('forgeia.formulario.inteiro','sim'));page.setDefaultTimeout(15000);page.on('pageerror',e=>erros.push(e.message));page.on('response',r=>{if(r.status()>=500)erros.push(r.status()+' '+r.url())});page.on('console',m=>{if(m.type()==='error'&&/Content Security|Refused/.test(m.text()))erros.push(m.text().slice(0,300))})
const press=(n,w=page)=>w.getByRole('button',{name:n,exact:true}).first().click(),ve=(t,w=page,s=15000)=>w.getByText(t).first().waitFor({timeout:s})
async function sizes(tag){for(const [width,height] of [[390,850],[800,850],[1280,850]]){await page.setViewportSize({width,height});await page.waitForTimeout(80);const x=await sobra(page);await page.screenshot({path:`.local/tmp/tela155-${tag}-${width}.png`,fullPage:true});assert.ok(x<=0,`${tag}: rolagem de ${x} em ${width}`)}assert.deepEqual(await acessivel(page),[],tag)}
const form=t=>page.locator('form').filter({has:page.getByRole('button',{name:t,exact:true})}).last(),cartao=t=>page.locator('article.evo-card').filter({has:page.getByRole('heading',{name:t})}).last()
const confirma=(n,w)=>w.getByRole('button',{name:n+' · '}).click()
try{
 await page.goto(origin);await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption('Ana');await page.locator('#rolagem').waitFor()
 await abrir(page,'Produção de mídia');await ve('Vídeo completo');await sizes('pedir')
 await page.screenshot({path:'.local/tmp/tela155-inicio.png',fullPage:true})
 // Vídeo solto: espera a confirmação do custo.
 let f=form('Gerar vídeo');await f.locator('[name=titulo]').fill('Feira '+tag);await f.locator('[name=texto]').fill('Câmera passa pelas frutas');await press('Gerar vídeo',f);await ve('Feira '+tag);await ve('Aguardando confirmação',cartao('Feira '+tag));await sizes('confirmar');await confirma('Confirmar custo',cartao('Feira '+tag))
 // Menor de idade: recusa clara, texto preservado.
 f=form('Gerar imagem');await f.locator('[name=titulo]').fill('Praça '+tag);await f.locator('[name=texto]').fill('Uma criança brincando');await press('Gerar imagem',f);await ve(/menos de 18 anos/);assert.equal(await f.locator('[name=texto]').inputValue(),'Uma criança brincando')
 // Cadeia inteira.
 f=form('Produzir vídeo completo');await f.locator('[name=titulo]').fill('Horta '+tag);await f.locator('[name=objetivo]').fill('Convidar vizinhos para a horta');await f.locator('[name=cenas]').fill('2');await f.locator('[name=roteiro]').fill('Canteiros ao sol | A horta abre cedo\nMesa com verduras | Venha colher');await f.locator('[name=voz_propria]').check();await press('Produzir vídeo completo',f);await ve('Horta '+tag);await ve(/Produção iniciada/)
 for(const t=Date.now();;){await page.reload();await page.locator('.modulo[data-pronto=true]').waitFor();if(await cartao('Horta '+tag).getByText('Aguardando decisão').count())break;assert.ok(Date.now()-t<150000,'a cadeia não terminou');await page.waitForTimeout(4000)}
 const c=cartao('Horta '+tag);for(const t of ['Imagem 1','Fala','Montagem','Revisão de marca'])await ve(new RegExp(t),c);await ve(/Decida em Arquivos produzidos/,c);await sizes('cadeia')
 // Arquivos produzidos: selo e origem.
 await c.screenshot({path:'.local/tmp/tela155-cartao.png'});await page.goto(origin+'/trabalho/arquivos');await page.getByLabel(/^Buscar/).last().fill('Horta '+tag);await page.locator('tr').filter({hasText:'Horta '+tag}).filter({hasText:/mp4|Vídeo/}).first().getByRole('link').first().click();await ve('Peça simulada');await sizes('arquivo')
 // Conexões: a conexão de mídia mostra os tipos de trabalho e a unidade de cobrança.
 await abrir(page,'IA · Conexões');for(const s of await page.locator('details:not([open]) > summary').filter({hasText:/Ver registro/}).all())await s.click();const o=page.locator('article').filter({has:page.getByRole('heading',{name:/Simulador · midia/})}).filter({hasText:'Verificada em'}).first().locator('details.operacao').filter({hasText:'Liberar modelo'}).first();if(await o.getAttribute('open')===null)await o.locator('summary').first().click();await o.getByLabel('Modelo',{exact:true}).first().fill('ensaio-video');await page.locator('[role=option]').filter({hasText:'ensaio-video'}).first().click();await ve('Vídeo',o);assert.equal(await o.getByLabel('Análise',{exact:true}).count(),0,'trabalho de texto oferecido a modelo de vídeo');await sizes('conexao')
 assert.deepEqual(erros,[]);console.log('tela155 OK')
}catch(e){await page.screenshot({path:'.local/tmp/tela155-falha.png',fullPage:true}).catch(()=>{});console.log(page.url(),erros,await page.locator('.erro,[role=alert],[role=status]').allInnerTexts());throw e}finally{await browser.close()}
