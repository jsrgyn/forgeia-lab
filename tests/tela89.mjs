// Etapa 89 · Lia abre chamado e vê só o público; Davi diagnostica e transfere pela tela.
import {start} from './ui.mjs'
const {browser,page,open,sizes,done,assert}=await start()
const A='Central de atendimento',title='Tela lenta '+Date.now().toString(36)
const result=page.getByRole('status',{name:'Resultado'}),card=page.getByRole('article',{name:new RegExp(title)})
const use=async(name,fields)=>{const f=card.getByRole('form',{name,exact:true});if(!await f.isVisible())await card.locator('summary').filter({hasText:new RegExp('^'+name+'$')}).click()
 for(const [l,v] of fields){const e=f.getByLabel(new RegExp('^'+l));await e.evaluate(n=>n.tagName)==='SELECT'?await e.selectOption(v):await e.fill(v)}
 await f.locator('button').click()}
try{
 await open('Lia',A)
 const f=page.getByRole('form',{name:'Abrir chamado'});if(!await f.isVisible())await page.locator('summary').filter({hasText:/^Abrir chamado$/}).click()
 await f.getByLabel('Assunto').fill(title);await f.getByLabel('O que aconteceu').fill('Relatório lento desde ontem')
 await f.getByLabel('Impacto').selectOption('Média');await f.getByLabel('Urgência').selectOption('Alta');await f.locator('button').click()
 await result.getByText('Alta',{exact:true}).waitFor()
 assert.equal(await card.getByRole('form',{name:'Transferir'}).count(),0)
 await open('Davi',A)
 await use('Adicionar nota',[['Visibilidade','Interna'],['Texto','Nota só da equipe']]);await card.getByText('Nota só da equipe').waitFor()
 await use('Registrar diagnóstico',[['O que foi conferido','Tempo medido: relatório lento']]);await card.getByText(/Tempo medido/).waitFor()
 await use('Transferir',[['Nível','N2'],['Motivo','Precisa de análise do banco']]);await card.getByText('N2 · Em atendimento').waitFor()
 await sizes('atendimento89')
 await open('Lia',A);await card.getByText('N2 · Em atendimento').waitFor();assert.equal(await page.getByText('Nota só da equipe').count(),0)
 await done('tela89')
}finally{await browser.close()}
