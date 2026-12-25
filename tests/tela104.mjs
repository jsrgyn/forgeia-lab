// Etapas 104 a 106 · percurso de criação do prompt até o motivo do bloqueio, avaliação e roteamento.
import {start} from './ui.mjs'
const {browser,page,open,sizes,box,use,done,assert}=await start()
const n='Prompt '+Date.now().toString(36).slice(-6)
const card=t=>page.locator('section.evo article').filter({hasText:t}).first()
try{
 await open('Lia','Engenharia de prompts')
 const s=await page.locator('section.evo select[name=suite] option').last().getAttribute('value')
 await use('Prompts','Criar prompt',[['Nome',n],['Finalidade','Responder dúvidas'],['Suíte de avaliação',s]])
 await use(card(n),'Nova versão');await card(n).getByRole('cell',{name:'Em revisão'}).waitFor()
 await open('Rui','Engenharia de prompts');const c=card(n);await use(c,'Revisar versão',[['Versão',{index:1}],['Decisão','aprovar'],['Comentário','Texto claro']])
 await use(c,'Avaliar com a suíte',[['Versão',{index:1}]]);await page.getByRole('status').getByText(/^(aprovado|reprovado)$/).first().waitFor();await page.screenshot({path:'.local/tmp/tela104a.png'})
 await sizes('tela104');await open('Rui','Avaliações de IA');await page.screenshot({path:'.local/tmp/tela105a.png',fullPage:true});await sizes('tela105')
 await open('Lia','Comparação e roteamento');await use('Escolher e responder','Ver escolha sem executar',[['Pergunta','Qual o prazo de troca do lote?']]);await page.getByRole('status').getByText('Escolhido').waitFor();await page.screenshot({path:'.local/tmp/tela106a.png',fullPage:true});await sizes('tela106');await done('tela104')
}finally{await browser.close()}
