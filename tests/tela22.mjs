import {screen} from './tela-ciclo.mjs'
await screen(22,'Estrutura',async(p,click)=>{
 await click('Conhecimento')
 await click('Memórias')
 await p.locator('input[name=query]').fill('C001')
 await p.locator('select[name=mode]').first().selectOption('Textual')
 await click('Buscar fontes')
 await p.getByText(/Lua Azul/).first().waitFor()
})
