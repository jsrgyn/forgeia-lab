import {screen} from './tela-ciclo.mjs'
import assert from 'node:assert/strict'
for(const [person,name] of [['Ana','Fábrica de Software'],['Bia','Agência de Marketing']]){
 await screen('30-'+person,'Nova unidade',async(p,click)=>{
  await p.getByLabel('Modelo de escritório').selectOption(name)
  await p.getByRole('button',{name:'Conferir prévia'}).press('Enter')
  await p.getByText('Importar escritório',{exact:true}).waitFor()
  const url=await p.getByText('Exportar modelo v1').getAttribute('href')
  const config=JSON.parse(decodeURIComponent(url.split(',')[1]))
  assert.equal(config.template,name)
  assert.equal(config.schema,1)
  assert(!/Ana|Bia|token|@|"id"/.test(JSON.stringify(config)))
  await p.getByText(name+' · Ativa',{exact:false}).first().waitFor()
  await p.setViewportSize({width:390,height:844})
  await p.getByRole('button',{name:'Conferir prévia'}).focus()
  assert(await p.evaluate(()=>document.activeElement.tagName==='BUTTON'))
 },person)
}
