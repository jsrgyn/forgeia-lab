import {screen} from './tela-ciclo.mjs'
await screen(14,'Pessoas e acesso',async p=>{
 await p.locator('summary').filter({hasText:'Ana ·'}).click()
 await p.getByText(/Acesso efetivo/).first().waitFor()
 await p.getByLabel('Pessoa ou perfil').selectOption({label:'Operador'})
})
