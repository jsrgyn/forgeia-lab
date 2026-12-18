import {screen} from './tela-ciclo.mjs'
await screen(17,'Pessoas e agentes',async p=>{
 await p.locator('summary').filter({hasText:'João · Programador'}).click()
 await p.locator('details[open]').filter({hasText:'João · Programador'}).getByText(/Autoria não autentica/).waitFor()
 await p.getByText('Cadastrar agente',{exact:true}).click()
 await p.getByRole('combobox',{name:/Nível/}).selectOption('Líder')
})
