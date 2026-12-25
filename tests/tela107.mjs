// Etapa 107 · propor e revisar memória, resposta com prova e reabertura pela tela.
import {start} from './ui.mjs'
const {browser,page,open,sizes,box,use,done,assert}=await start()
const n=Date.now().toString(36).slice(-6),card=t=>page.locator('section.evo article').filter({hasText:t}).first()
try{
 await open('Lia','Memória e provas')
 await use('Memórias','Propor memória',[['Tipo','longo prazo'],['Assunto','Troca '+n],['Texto','O item '+n+' é trocado em 20 dias.'],['Origem','Reunião fictícia'],['Quem revisa','Rui']])
 await card('Troca '+n).getByText('Proposta').first().waitFor()
 await open('Rui','Memória e provas');await use(card('Troca '+n),'Revisar',[['Decisão','aprovar'],['Motivo','Conferido']])
 await use('Consultar','Buscar memória',[['Busca','troca item '+n]]);await page.getByRole('status').getByText('é trocado em 20 dias').first().waitFor()
 await open('Ana','Memória e provas');await use('Resposta com prova','Definir regime',[['Assunto regulado','Ensaio '+n],['Guardar o trecho',true]])
 await use('Manuais e revisões','Nova revisão',[['Código','guia-'+n],['Título','Guia '+n],['Texto','# Uso\nO equipamento '+n+' opera a 12 volts.']])
 await open('Carla','Memória e provas');await box('Manuais e revisões');await use(card('Guia '+n),'Revisar',[['Decisão','aprovar']])
 await use('Resposta com prova','Perguntar',[['Assunto regulado','ensaio '+n],['Pergunta','A quantos volts opera o equipamento '+n+'?']]);await page.getByRole('status').getByText('Respondida').waitFor()
 await use(card('guia-'+n+'@1'),'Reabrir prova');await page.getByRole('status').getByText('confere').waitFor();await page.getByRole('status',{name:'Resultado'}).scrollIntoViewIfNeeded()
 await page.screenshot({path:'.local/tmp/tela107a.png'});await sizes('tela107');await done('tela107')
}finally{await browser.close()}
