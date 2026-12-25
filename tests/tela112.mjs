// Etapa 112 · preço, limite, reserva, recusa, conciliação e visão por dimensão.
import {start} from './ui.mjs'
const {browser,page,open,sizes,box,use,done}=await start()
const n='Fornecedor '+Date.now().toString(36).slice(-6),A='Custos e orçamento'
try{
 await open('Davi',A);await use('Preços','Cadastrar preço',[['Fornecedor',n],['Item','consulta'],['Valor',2],['Fonte','Tabela fictícia']]);await use('Limites','Definir limite',[['Alcance','Fornecedor'],['Nome',n],['Período','total'],['Valor',3]])
 const s=await box('Reservas'),f=[['Tipo','ferramenta'],['Fornecedor',n],['Modelo ou item','consulta']];await use(s,'Reservar saldo',f);await s.getByText('Estimado: BRL 2',{exact:true}).first().waitFor();await use(s,'Reservar saldo',f);await page.getByText('passaria do teto').first().waitFor();await page.screenshot({path:'.local/tmp/tela112a.png'})
 await use(s,'Conciliar',[['Tokens de entrada',0]]);await s.getByText('Conciliada').first().waitFor()
 await use('Consumo do mês','Ver por outra dimensão',[['Dimensão','fornecedor']]);await page.getByText('Não some visões').first().waitFor();await page.getByRole('button',{name:'Fechar resultado'}).click().catch(()=>{})
 const c=(await box('Limites')).locator('article').filter({hasText:n}).first();await c.getByRole('button',{name:/^Encerrar limite/}).click();await page.locator('fieldset[disabled]').waitFor({state:'detached'});await sizes('tela112');await done('tela112')
}catch(e){console.log(await page.getByRole('alert').allTextContents(),await page.getByRole('status').allTextContents());await page.screenshot({path:'.local/tmp/tela112-erro.png'});throw e}finally{await browser.close()}
