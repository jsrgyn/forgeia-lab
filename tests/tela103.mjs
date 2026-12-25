// Etapa 103 · pergunta de ensaio, cascata, avaliação e áreas de objetivo pela tela.
import {start} from './ui.mjs'
const {browser,page,open,sizes,box,use,done,assert}=await start()
try{
 await open('Rui','Observabilidade de IA')
 await use('Traces','Fazer pergunta de ensaio',[['Pergunta','Qual o prazo de troca?'],['Falha simulada','timeout']])
 const c=page.locator('section.evo article').filter({has:page.locator('.cascata')}).first();await c.waitFor()
 assert.ok((await c.locator('.cascata li').count())>=7);assert.equal(await c.locator('.cascata li[data-fail]').count(),1)
 await use(c,'Avaliar',[['Resultado','correta'],['Motivo','Conferida com a fonte']])
 await c.scrollIntoViewIfNeeded();await page.screenshot({path:'.local/tmp/tela103a.png'});await sizes('tela103')
 await box('Objetivos e alertas');await box('Engenharia');await sizes('tela103b');await done('tela103')
}finally{await browser.close()}
