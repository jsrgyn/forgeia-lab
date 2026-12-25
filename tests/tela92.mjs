// Etapa 92 · quadro por teclado e mouse, limite visível, cronograma e fluxograma editado e salvo.
import {start} from './ui.mjs'
import {readFileSync} from 'node:fs'
const {browser,page,open,sizes,done,assert}=await start(),A='Produto e planejamento',tag=Date.now().toString(36)
const box=async t=>{const s=page.locator('section.evo > details').filter({has:page.locator(':scope > summary',{hasText:t})});if(!await s.evaluate(e=>e.open))await s.locator(':scope > summary').click();return s}
const use=async(where,name,fields)=>{const s=await box(where),f=s.getByRole('form',{name,exact:true});if(!await f.isVisible())await s.locator('summary').filter({hasText:new RegExp('^'+name+'$')}).first().click()
 for(const [l,v] of fields){const e=f.getByLabel(new RegExp('^'+l)).first();await e.evaluate(n=>n.tagName)==='SELECT'?await e.selectOption(v):await e.fill(v)}
 await f.locator('button').click();await page.locator('fieldset[disabled]').waitFor({state:'detached'})}
try{
 await open('Lia',A)
 await use('Novo plano','Criar plano',[['Nome','Plano tela '+tag],['Início','2027-02-01'],['Limite em andamento','1']])
 await page.getByText(new RegExp('^Plano tela '+tag+' · mova')).waitFor()
 await use('Backlog e roadmap','Salvar item',[['Número','0'],['Tipo','Requisito'],['Título','Avisar entrega'],['Critérios','Aviso em até um minuto']])
 await use('Backlog e roadmap','Dividir requisito em tarefas',[['Número do requisito','1'],['Uma tarefa','Criar aviso | 3 | Rui\nTestar aviso | 2 | Carla | 1\nPublicar guia | 1 | Lia | 1']])
 const kb=page.getByRole('region',{name:'Quadro Kanban'}),alert=page.getByRole('alert')
 const btn=kb.getByRole('button',{name:'Mover 2 · Criar aviso para Em andamento'});await btn.focus();await page.keyboard.press('Enter')
 await kb.getByRole('button',{name:'Mover 2 · Criar aviso para Em revisão'}).waitFor()
 await page.waitForFunction(()=>document.activeElement?.closest('.kb-card')?.textContent.includes('Criar aviso'))
 await kb.getByText('1 de 1 · no limite').waitFor()
 const cell=(l,n)=>kb.getByRole('row').filter({has:page.getByRole('rowheader',{name:l})}).getByRole('cell').nth(n)
 await kb.locator('.kb-card',{hasText:'Testar aviso'}).dragTo(cell('Desenvolvimento',1));await alert.getByText(/Limite de 1/).waitFor()
 await kb.locator('.kb-card',{hasText:'Criar aviso'}).dragTo(cell('Desenvolvimento',2));await kb.getByRole('button',{name:'Mover 2 · Criar aviso para Concluído'}).waitFor()
 await kb.scrollIntoViewIfNeeded();await sizes('kanban92')
 await page.locator('.gantt').scrollIntoViewIfNeeded();assert.equal(await page.locator('.gantt rect.crit').count(),3);await sizes('gantt92')
 const s=await box('Linha de base'),wait=page.waitForEvent('download');await use('Linha de base','Exportar plano',[['Formato','XML']]);assert.ok(readFileSync(await (await wait).path(),'utf8').includes('schemas.microsoft.com/project'))
 const F=await box('Fluxogramas'),fx=F.locator('.fluxo').first(),node=fx.getByRole('button',{name:'Tarefa: Analisar'})
 await node.focus();for(let i=0;i<4;i++)await page.keyboard.press('ArrowDown');await page.keyboard.press('Enter');await fx.getByLabel('Responsável').fill('Atendimento')
 await fx.getByText('Alterações não salvas').waitFor();await fx.getByLabel('Identificador').fill('tela-'+tag);await fx.getByRole('button',{name:'Publicar',exact:true}).click()
 const card=page.getByRole('article',{name:'tela-'+tag});await card.getByText('Publicado').waitFor();await card.getByRole('button',{name:'Tarefa: Analisar'}).click();assert.equal(await card.getByLabel('Responsável').inputValue(),'Atendimento')
 await card.scrollIntoViewIfNeeded();await sizes('fluxo92')
 await done('tela92')
}finally{await browser.close()}
