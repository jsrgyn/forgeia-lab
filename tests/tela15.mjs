import {screen} from './tela-ciclo.mjs'
import {randomUUID} from 'node:crypto'
await screen(15,'Biblioteca',async(p,click)=>{
 for(const tab of ['Integrações','Regras','Documentos','Capacidades','Ferramentas'])await click(tab)
 const name='Exemplo '+randomUUID().slice(0,7)
 await p.getByLabel('Nome do item').fill(name)
 await p.getByLabel('Adaptador').selectOption('Validar formulário')
 await click('Criar rascunho')
 await p.locator('summary').filter({hasText:name}).click()
})
