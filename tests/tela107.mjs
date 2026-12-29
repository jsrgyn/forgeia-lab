// Etapa 107, refeita na 134 · propor, conferir, contestar e esquecer memória; resposta com prova e reabertura pela tela.
import {start,abrir,acaoDaTela} from './ui.mjs'
const {browser,page,open,sizes,box,use,done,assert}=await start()
const n=Date.now().toString(36).slice(-6),card=t=>page.locator('section.evo article').filter({hasText:t}).first()
const como=async(p,area='Memória')=>{await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption(p);await page.waitForTimeout(500);await abrir(page,area)},click=(t,o=page)=>o.getByRole('button',{name:t,exact:true}).click(),janela=page.getByRole('dialog'),acha=async()=>{await page.getByLabel('Buscar por assunto, texto ou origem').fill('Troca '+n);await page.getByRole('link',{name:'Troca '+n}).click();await page.getByRole('heading',{level:2,name:'Troca '+n}).waitFor()},selo=t=>page.locator('.registro-topo .selo').getByText(t,{exact:true}).waitFor()
try{
 await page.goto('http://127.0.0.1:4232');await como('Lia');await click('Propor memória');await click('Enviar para conferência');await page.getByText('Preencha este campo').first().waitFor()
 await page.getByLabel('Assunto',{exact:true}).fill('Troca '+n);await page.getByRole('textbox',{name:'O que se aprendeu'}).fill('O item '+n+' é trocado em 20 dias.');await page.getByLabel('De onde veio').fill('Reunião fictícia');await page.getByLabel('Quem confere').selectOption('Rui');await sizes('memoria-nova');await click('Enviar para conferência');await selo('Proposta')
 assert.equal(await page.getByRole('button',{name:'Decidir'}).count(),0,'quem propôs não decide')
 await como('Rui');await acha();await click('Começar revisão');await click('Começar revisão',janela);await selo('Em revisão');await click('Decidir');await janela.getByLabel('Decisão').selectOption('aprovar');await janela.getByLabel('Motivo').fill('Conferido');await click('Registrar decisão',janela);await selo('Vigente');await page.locator('.autoria').getByText('Responsável').waitFor();await sizes('memoria-ficha')
 await acaoDaTela(page,'O que seria lembrado');await janela.getByLabel('Assunto').fill('troca item '+n);await click('Buscar',janela);await janela.getByText('é trocado em 20 dias',{exact:false}).first().waitFor();await click('Fechar',janela)
 await como('Lia');await acha();await click('Contestar');await janela.getByLabel('Motivo').fill('O prazo mudou.');await click('Contestar',janela);await selo('Contestada');await page.getByText('O prazo mudou.').first().waitFor();await click('Esquecer');await janela.getByLabel('Motivo').fill('Fim do ensaio');await click('Esquecer',janela);await selo('Esquecida');await sizes('memoria-lista')
 await open('Ana','Memória e provas');await use('Resposta com prova','Definir regime',[['Assunto regulado','Ensaio '+n],['Guardar o trecho',true]])
 await use('Manuais e revisões','Nova revisão',[['Código','guia-'+n],['Título','Guia '+n],['Texto','# Uso\nO equipamento '+n+' opera a 12 volts.']])
 await open('Carla','Memória e provas');await box('Manuais e revisões');await use(card('Guia '+n),'Revisar',[['Decisão','aprovar']])
 await use('Resposta com prova','Perguntar',[['Assunto regulado','ensaio '+n],['Pergunta','A quantos volts opera o equipamento '+n+'?']]);await page.getByRole('status').getByText('Respondida').waitFor()
 await use(card('guia-'+n+'@1'),'Reabrir prova');await page.getByRole('status').getByText('confere').waitFor();await page.getByRole('status',{name:'Resultado'}).scrollIntoViewIfNeeded()
 await sizes('tela107');await done('tela107')
}catch(e){await page.screenshot({path:'.local/tmp/falha107.png'});throw e}finally{await browser.close()}
