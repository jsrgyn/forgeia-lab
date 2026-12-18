import {screen} from './tela-ciclo.mjs'
await screen(16,'Biblioteca',async(p,click)=>{
 await click('Skills')
 await p.getByText('Nova skill',{exact:true}).click()
 await p.getByLabel('Instruções',{exact:true}).fill('Pergunte sobre a demanda')
 await p.getByText('Composição final',{exact:true}).click()
 await click('Compor')
 await p.getByText(/"origens"/).first().waitFor()
})
