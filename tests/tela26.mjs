import {screen} from './tela-ciclo.mjs'
await screen(26,'Coordenação',async p=>{
 await p.getByText('Caixa de mensagens').waitFor()
 await p.locator('a[href^="#task-"]').first().click()
 await p.locator('summary').filter({hasText:'Ciclo interrompido'}).first().click()
})
