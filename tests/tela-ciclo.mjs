import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {randomUUID} from 'node:crypto'
export async function screen(step,area,test,person='Ana'){
 const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
 try{
  const p=await browser.newPage({viewport:{width:1280,height:900},locale:'pt-BR'})
  p.setDefaultTimeout(6000)
  const errors=[]
  p.on('pageerror',e=>errors.push(e.message))
  const click=name=>p.getByRole('button',{name,exact:true}).click()
  await p.goto('http://127.0.0.1:4175/')
  await p.getByLabel(/PERFIL LOCAL/).selectOption(person)
  await click('Administração')
  await click(area)
  await p.getByText('Auditoria',{exact:true}).waitFor()
  await test(p,click)
  assert.deepEqual(errors,[])
  await p.screenshot({path:'.local/ciclo/tela-'+step+'.png',fullPage:true})
  console.log('Chromium',area,'OK')
 }finally{await browser.close()}
}
if(process.argv[2]==='13')await screen(13,'Estrutura',async(p,click)=>{
 await p.getByText('Novo item',{exact:true}).click()
 const f=p.locator('form').filter({hasText:'Criar'}).first()
 const name='Setor '+randomUUID().slice(0,6)
 await f.locator('[name=name]').fill(name)
 await f.locator('[name=parent]').selectOption({label:'Unidade padrão'})
 await f.locator('[name=owner]').selectOption('Ana')
 await click('Criar')
 await p.getByLabel('Buscar estrutura').fill(name)
 await click('Setor · '+name)
 await click('Prévia de impacto')
 await p.getByText(/descendentes/).first().waitFor()
})
