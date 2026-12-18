import {screen} from './tela-ciclo.mjs'
await screen(18,'IA · Conexões',async(p,click)=>{
 await p.getByText('OpenAI',{exact:true}).click()
 const f=p.locator('details[open] form').first()
 await f.locator('[name=expires]').fill('2099-01-01')
 await f.getByRole('button',{name:'Configurar'}).click()
 await p.getByText(/OpenAI · conta-lab · Configurado · Não verificado/).first().click()
 await p.getByText('Claude Code',{exact:true}).click()
})
