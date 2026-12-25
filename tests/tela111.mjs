// Etapa 111 · cadastrar, ler cartão, aprovar por outra pessoa, delegar, responder e liberar entrada.
import {start} from './ui.mjs'
const {browser,page,open,sizes,box,use,done,assert}=await start()
const n='Agente '+Date.now().toString(36).slice(-6),A='Agentes externos (A2A)',card=t=>page.locator('section.evo article').filter({has:page.locator('h4',{hasText:t||n})}).first()
const close=()=>page.getByRole('button',{name:'Fechar resultado'}).click().catch(()=>{})
try{
 await open('Rui',A);let s=await box('Agentes externos');await use(s,'Cadastrar agente',[['Nome, igual ao do fornecedor aprovado',n],['Endereço https ou contrato local:tradutor','contrato local:tradutor']]);await card().getByRole('button',{name:/^Ler cartão/}).click();await card().getByText('Em revisão').waitFor()
 await open('Davi',A);await box('Agentes externos');const f=card().getByRole('form',{name:'Revisar'});await card().locator('summary').getByText('Revisar',{exact:true}).click();await f.getByLabel('Decisão').selectOption('habilitar');await f.getByLabel('resumir').check();await f.getByRole('button',{name:'Revisar'}).click();await card().getByText('Habilitado').waitFor();await card().scrollIntoViewIfNeeded();await page.screenshot({path:'.local/tmp/tela111a.png'})
 s=await box('Pedidos recebidos');await use(s,'Liberar entrada',[['Agente','Consulta '+n],['Responsável','Lia']]);await page.getByText('Guarde agora').first().waitFor();await close();await sizes('tela111')
 await open('Lia',A);s=await box('Delegar');await use(s,'Delegar tarefa',[['Agente',n],['Competência','resumir'],['Pedido','Resuma este texto público']]);await page.getByText('Bloqueada na saída').first().waitFor();await done('tela111')
}catch(e){await page.screenshot({path:'.local/tmp/tela111-erro.png'});throw e}finally{await browser.close()}
