import {screen} from './tela-ciclo.mjs'
await screen(27,'Programação',async p=>{
 await p.locator('summary').filter({hasText:'João <'}).first().click()
 await p.getByText(/Ran 8 tests/).first().waitFor()
 await p.getByText(/diff --git a\/help_config/).first().waitFor()
})
