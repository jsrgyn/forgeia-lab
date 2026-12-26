import {screen} from './tela-ciclo.mjs'
await screen(14,'Pessoas e acesso',async p=>{
 await p.locator('li').filter({hasText:/^Ana · .*Acesso efetivo/}).first().waitFor()
 await p.getByRole('link',{name:'Usuários',exact:true}).first().waitFor()
 await p.getByLabel('Pessoa ou perfil').selectOption({label:'Operador'})
})
