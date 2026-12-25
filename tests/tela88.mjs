// Etapa 88 · Lia registra mudança pela tela, Carla junta evidências e aprova; exercício mostra nota e saída estruturada.
import {start} from './ui.mjs'
const {browser,page,open,sizes,done,assert}=await start()
const A='Biblioteca de personas',title='Tela '+Date.now().toString(36)
const form=n=>page.getByRole('form',{name:n,exact:true})
const show=async n=>{if(!await form(n).first().isVisible())await page.locator('summary').filter({hasText:new RegExp('^'+n+'$')}).first().click()}
const result=page.getByRole('status',{name:'Resultado'})
try{
 await open('Ana',A)
 const s=page.locator('details').filter({has:page.locator(':scope > summary',{hasText:/^Qualidade · 20 personas/})}).first()
 if(!await s.evaluate(e=>e.open))await s.locator(':scope > summary').click()
 await page.getByRole('button',{name:'Executar exercício · QA Manual',exact:true}).click()
 await result.getByText('100',{exact:true}).waitFor()
 await open('Lia',A)
 await show('Registrar mudança')
 await form('Registrar mudança').getByLabel('Título').fill(title)
 await form('Registrar mudança').getByLabel('Descrição').fill('Rota com campo removido e coluna que muda de tipo')
 for(const i of ['api','banco'])await form('Registrar mudança').getByRole('checkbox',{name:i,exact:true}).check()
 await form('Registrar mudança').locator('button').click()
 await result.getByText(/QA Banco de Dados: impacto em banco/).waitFor()
 await open('Carla',A)
 const card=page.getByRole('article',{name:title,exact:true})
 for(const p of ['qa-api','qa-banco','qa-lead']){
  const f=card.getByRole('form',{name:'Registrar evidência'})
  if(!await f.isVisible())await card.locator('summary').click()
  await f.getByLabel('Especialista').selectOption(p);await f.getByLabel('Resultado').selectOption('passou');await f.getByLabel('Evidência').fill('Execução local')
  await f.locator('button').click();await result.getByText('registradas').waitFor()
  await page.getByRole('button',{name:'Fechar resultado'}).click()
 }
 await card.getByRole('button',{name:'Aprovar mudança · '+title}).click()
 await card.getByText('Aprovada').waitFor()
 await sizes('personas88');await done('tela88')
}finally{await browser.close()}
