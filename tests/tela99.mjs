// Etapa 99 · planejar e autorizar pela tela, com separação de funções.
import {start} from './ui.mjs'
const {browser,page,open,sizes,box,use,done,assert}=await start()
const s='tela'+Date.now().toString(36).slice(-5)
try{
 await open('Rui','Infraestrutura')
 await use('Planos','Planejar Compose',[['Pilha',s]])
 const card=page.locator('section.evo .card, section.evo article').filter({hasText:s+' →'}).first();await card.waitFor()
 assert.equal(await card.getByRole('button',{name:'Autorizar este plano'}).count(),0,'autor não autoriza o próprio plano')
 await open('Davi','Infraestrutura');await box('Planos')
 await card.getByRole('button',{name:'Autorizar este plano'}).click();await card.getByText('sh iac99 apply').waitFor()
 await card.scrollIntoViewIfNeeded();await page.screenshot({path:'.local/tmp/tela99.png'})
 const h=await box('Escolha de hospedagem');await h.scrollIntoViewIfNeeded();await sizes('tela99')
 await done('tela99')
}finally{await browser.close()}
