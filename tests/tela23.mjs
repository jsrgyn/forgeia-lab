import {screen} from './tela-ciclo.mjs'
import {randomUUID} from 'node:crypto'
await screen(23,'Estrutura',async(p,click)=>{
 await click('Processos')
 await p.getByLabel('Código da etapa').fill('inicio')
 for(const [field,value] of Object.entries({kind:'Triagem',owner:'Ana',release:'Líder',risk:'Baixo'}))await p.locator('select[name='+field+']').selectOption(value)
 await click('Adicionar etapa')
 await click('Ver lista')
 const name='Teste '+randomUUID().slice(0,6)
 await p.getByLabel('Nome do processo').fill(name)
 await click('Simular processo')
 await p.locator('summary').filter({hasText:name}).click()
})
