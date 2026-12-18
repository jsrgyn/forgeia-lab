import {screen} from './tela-ciclo.mjs'
await screen(28,'Fábrica de Software',async p=>{
 await p.getByText(/D04 · Aguarda resposta/).waitFor()
 await p.locator('summary').filter({hasText:'retorno concluído'}).first().click()
 await p.getByText(/Retorno ao pacote/).first().waitFor()
})
