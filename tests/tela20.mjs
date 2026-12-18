import {screen} from './tela-ciclo.mjs'
await screen(20,'IA · Modelos e perfis',async(p,click)=>{
 for(const [i,name] of ['id','other'].entries()){
  const el=p.locator('select[name='+name+']')
  const options=await el.locator('option').evaluateAll(nodes=>nodes.filter(x=>x.textContent.startsWith('Programação')).map(x=>x.value))
  await el.selectOption(options.slice(-2)[i])
 }
 await click('Comparar perfis')
 await p.getByText(/"success":6/).waitFor()
})
