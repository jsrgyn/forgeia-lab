// Etapa 114 · pedir, anexar, responder, confirmar, avaliar e reabrir pela tela.
import {start} from './ui.mjs'
const {browser,page,open,sizes,box,use,done,assert}=await start()
const A='Portal do solicitante',n='Pedido '+Date.now().toString(36).slice(-6),card=()=>page.locator('section.evo article').filter({has:page.locator('h4',{hasText:n})}).last()
const mine=()=>box('Minhas solicitações')
try{
 await open('Lia',A);await use('Pedir','Nova solicitação',[['Assunto',n],['Detalhes','Preciso de acesso ao painel de pedidos']]);await mine();await card().waitFor()
 await use(card(),'Anexar evidência',[['Arquivo',{name:'tela.txt',mimeType:'text/plain',buffer:Buffer.from('mensagem exibida')}]]);await card().getByRole('button',{name:/^Baixar tela.txt/}).waitFor()
 await open('Davi',A);await box('Para a equipe');await use(card(),'Perguntar',[['Pergunta','Qual perfil você usa?']])
 await open('Lia',A);await box('Novidades');await page.getByText('Qual perfil você usa?').first().waitFor();await mine();await use(card(),'Responder dúvida',[['Resposta','Autoria']])
 await open('Davi','Central de atendimento');await box('Chamados');await use(card(),'Resolver',[['Solução','Acesso liberado no menu']])
 await open('Lia',A);await mine();await card().getByRole('button',{name:/^Confirmar atendimento/}).click();await card().getByText('Avaliar').first().waitFor();await use(card(),'Avaliar',[['Nota',5],['Autorizo',true]]);assert.equal(await card().locator('summary',{hasText:'Avaliar'}).count(),0)
 await use(card(),'Reabrir',[['O que ainda falta','Falta o filtro por data']]);await card().getByText('Em atendimento').waitFor();await page.getByRole('button',{name:'Fechar resultado'}).click().catch(()=>{});await card().scrollIntoViewIfNeeded();await page.screenshot({path:'.local/tmp/tela114a.png'});await sizes('tela114')
 await open('Carla',A);await mine();assert.equal(await card().count(),0);await done('tela114')
}catch(e){console.log(await page.getByRole('alert').allTextContents());await page.screenshot({path:'.local/tmp/tela114-erro.png'});throw e}finally{await browser.close()}
