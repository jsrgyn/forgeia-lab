import {screen} from './tela-ciclo.mjs'
await screen(19,'IA · Local',async p=>{
 await p.getByText(/CPU .*RAM/).first().waitFor()
 await p.getByText(/ficticio · Ollama · Servidor desligado/).first().click()
 await p.getByText(/Download bloqueado/).first().waitFor()
})
