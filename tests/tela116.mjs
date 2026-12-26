// Etapa 116 · ver alcance, parar um setor, ver o bloqueio em outro módulo, conferir efeitos, retomar por outra pessoa e simular política.
import {start} from './ui.mjs'
const {browser,page,open,sizes,box,use,done,assert}=await start()
const A='Governança e emergência',why='Ensaio 116 tela '+Date.now().toString(36).slice(-5)
const stopCard=()=>page.locator('section.evo article').filter({hasText:why}).first(),shut=()=>page.getByRole('button',{name:'Fechar resultado'}).click().catch(()=>{})
let live=false
async function resume(){
 await open('Ana',A);await box('Emergência')
 for(let i=0;i<20&&await stopCard().locator('summary',{hasText:'Conferir efeito'}).count();i++){await use(stopCard(),'Conferir efeito',[['O que foi conferido','Sem efeito externo no ensaio']]);await shut()}
 await use(stopCard(),'Retomar',[['Motivo da retomada','Ensaio concluído']]);await stopCard().getByText('Encerrada').waitFor();live=false
}
try{
 await open('Davi',A);await use('Emergência','Ver alcance',[['Escopo','Setor'],['Alvo','Engenharia']]);await page.getByText(/na fila/i).first().waitFor();await shut()
 await use('Emergência','Parar um escopo',[['Escopo','Setor'],['Alvo','Engenharia'],['Modo','drenar'],['Motivo',why]]);live=true;await shut();await stopCard().getByText('Ativa',{exact:true}).waitFor();await page.getByText(/ATENÇÃO/).first().waitFor()
 assert.equal(await stopCard().locator('summary',{hasText:'Retomar'}).count(),0);await page.evaluate(()=>document.getElementById('rolagem').scrollTo(0,0));await sizes('tela116')
 await open('Rui','Conversas');await page.getByText(/Suspenso por emergência \(Setor: Engenharia\)/).first().waitFor();await page.screenshot({path:'.local/tmp/tela116-bloqueio.png'})
 await open('Lia','Conversas');assert.equal(await page.getByText(/Suspenso por emergência/).count(),0)
 await resume();await open('Rui','Conversas');assert.equal(await page.getByText(/Suspenso por emergência/).count(),0)
 await open('Rui',A);await use('Políticas de autonomia','Simular política',[['Ação','responder pergunta'],['Nível','sugerir']]);await page.getByText(/20/).first().waitFor();await done('tela116')
}catch(e){console.log(await page.getByRole('alert').allTextContents());await page.screenshot({path:'.local/tmp/tela116-erro.png'});throw e}finally{if(live)await resume().catch(e=>console.log('retomada pendente: '+e.message));await browser.close()}
