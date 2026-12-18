import {screen} from './tela-ciclo.mjs'
await screen(21,'IA · Políticas de seleção',async p=>{
 await p.locator('summary').filter({hasText:'Rota '}).first().click()
 const f=p.locator('details[open] form').first()
 await f.locator('[name=activity]').fill('D01')
 await f.locator('[name=data]').selectOption('Restrita')
 await f.getByRole('button',{name:'Simular'}).click()
 await p.getByText(/"rejected"/).waitFor()
})
