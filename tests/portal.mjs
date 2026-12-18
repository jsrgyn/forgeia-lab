import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {existsSync} from 'node:fs'
const shell='.local/chrome06/chrome-mac/headless_shell'
const browser=await chromium.launch({executablePath:existsSync(shell)?shell:undefined})
try{
 for(const width of [1366,390]){
  const page=await browser.newPage({viewport:{width,height:844},isMobile:width<500,hasTouch:width<500,timezoneId:'UTC'})
  page.setDefaultTimeout(12000)
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  let loads=0
  page.on('load',()=>loads++)
  const button=name=>page.getByRole('button',{name,exact:true})
  const profile=async person=>{
    await page.getByLabel(/PERFIL LOCAL/).selectOption(person)
    await page.locator('.cards button').first().waitFor()
  }
  const codes=()=>page.locator('.ticket').evaluateAll(els=>els.map(e=>e.dataset.code).sort())
  const fits=async()=>assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'largura')
  await page.goto('http://127.0.0.1:4173/')
  await profile('Ana')
  await fits()
  await page.screenshot({path:'.local/portal-'+width+'.png',fullPage:true})
  const all=await codes()
  assert.deepEqual(all,['D01','D02','D03','D04'])
  const expected=[all,['D01'],['D03','D04'],['D02','D03','D04'],[],['D02'],['D02'],['D02'],[],[]]
  const cards=page.locator('.cards button')
  assert.equal(await cards.count(),expected.length)
  for(const [i,ids] of expected.entries()){
    const value=await cards.nth(i).locator('strong').innerText()
    if([0,1,2,3,7,8].includes(i))assert.equal(+value,ids.length)
    if(i===6)assert.equal(value,'100%')
    await cards.nth(i).press('Enter')
    assert.deepEqual(await codes(),ids)
    await button('Visão geral').click()
  }
  await page.getByLabel('Buscar',{exact:true}).fill('D03')
  assert.deepEqual(await codes(),['D03'])
  await page.getByRole('combobox',{name:'Prioridade'}).selectOption('Baixa')
  assert.deepEqual(await codes(),[])
  await button('Limpar filtros').click()
  await button('Agentes').click()
  await page.getByText(/tokens medidos|Consumo · indisponível/).first().waitFor()
  await fits()
  await page.getByRole('combobox',{name:'Projeto'}).selectOption('Boreal')
  await profile('Eva')
  assert(!(await codes()).includes('D01'))
  const code=await page.evaluate(async()=>{
    const login=await fetch('/api/session/Eva',{method:'POST',headers:{'X-Lab':'1','Content-Type':'application/json'},body:'{}'})
    const {csrf}=await login.json()
    async function post(body){
      const r=await fetch('/api/backlog/Boreal',{method:'POST',headers:{'Content-Type':'application/json','X-Lab':'1','X-CSRF':csrf},body:JSON.stringify(body)})
      if(!r.ok)throw Error(await r.text())
      return r.json()
    }
    const {items}=await post({action:'Consultar'})
    let n=600000
    while(items['D'+n])n++
    const code='D'+n
    const base={code,reason:'Ensaio do portal',evidence:'Filtro por nome fictício'}
    await post({...base,key:crypto.randomUUID(),action:'Cadastrar',content:{problema:'Busca incompleta',objetivo:'Encontrar Sol Verde',perfis:'Operador',fluxo:'Consultar Clientes',regras:'Ignorar caixa',referencias:'C001',prioridade:'Média',responsavel:'Eva'}})
    await post({...base,key:crypto.randomUUID(),action:'Especificar',expected:1})
    return code
  })
  await profile('Bia')
  await button('Minha fila').click()
  const before=await codes()
  assert(before.includes(code))
  await page.locator('[data-code="'+code+'"]').click()
  await button('Devolver').click()
  const reason='Incluir cenário sem resultados '+code
  await page.locator('[name=reason]').fill(reason)
  await page.locator('[name=evidence]').fill('Busca vazia sem critério')
  await fits()
  let dialog
  page.once('dialog',async d=>{dialog=d.message();await d.accept()})
  await button('Confirmar · Devolver').click()
  await page.locator('ol').getByText('Motivo · '+reason,{exact:true}).waitFor()
  assert.match(dialog,/Boreal.*v2 → v3.*Laboratório local simulado/)
  assert.deepEqual(await codes(),before.filter(id=>id!==code))
  assert.equal(loads,1)
  await button('Demandas').click()
  await page.locator('[data-code="'+code+'"]').click()
  await page.locator('ol').getByText('Motivo · '+reason,{exact:true}).waitFor()
  assert.deepEqual(errors,[])
  console.log(width,'10 cartões OK',code,reason,'fila',before.length,'→',before.length-1,'carregamentos',loads)
  await page.close()
 }
}finally{await browser.close()}
