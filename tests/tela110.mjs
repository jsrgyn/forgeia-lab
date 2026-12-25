// Etapa 110 · abrir sala, convocar agente, conversar, decidir e ler como outra pessoa.
import {start} from './ui.mjs'
const {browser,page,open,sizes,box,use,done,assert}=await start()
const n='Sala '+Date.now().toString(36).slice(-6),card=()=>page.locator('section.evo article').filter({has:page.locator('h4',{hasText:n})}).last()
try{
 await open('Rui','Conversas')
 const s=await box('Salas'),f=s.getByRole('form',{name:'Abrir sala'});await s.locator('summary').getByText('Abrir sala',{exact:true}).click()
 await f.getByLabel('Nome').fill(n);await f.getByLabel('Tipo').selectOption('Reunião');await f.getByLabel('Ana').check();await f.getByLabel('Pauta, um item por linha').fill('Prazo de troca');await f.getByRole('button',{name:'Abrir sala'}).click();await card().waitFor()
 await use(card(),'Convocar especialista',[['Nome no chat','Consultor']])
 await use(card(),'Enviar mensagem',[['Mensagem','@Consultor qual o prazo de troca? @Ana acompanhe']]);await card().locator('.conversa li[data-kind=agente]').waitFor()
 await use(card(),'Decidir formalmente',[['Assunto','Prazo'],['Decisão','aprovar'],['Motivo','Conferido']]);await use(card(),'Gerar ata',[['Anotações','Sem ressalvas']])
 await page.getByRole('button',{name:'Fechar resultado'}).click().catch(()=>{});await card().scrollIntoViewIfNeeded();await page.screenshot({path:'.local/tmp/tela110a.png'})
 await open('Ana','Conversas');await box('Chamaram você');await card().getByRole('button',{name:/^Aprovar ata/}).click();await card().getByText('Ata aprovada').waitFor();await sizes('tela110')
 await open('Lia','Conversas');assert.equal(await card().count(),0);await done('tela110')
}finally{await browser.close()}
