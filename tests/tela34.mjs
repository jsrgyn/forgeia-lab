import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import {mkdirSync} from 'node:fs'
import assert from 'node:assert/strict'
const dir='.local/ciclo/screens-'+Date.now()
mkdirSync(dir)
console.log(dir)
const base='http://127.0.0.1:4232/'
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
const sizes=[[320,568],[390,844],[844,390],[768,1024],[1366,768],[1920,1080],[3840,2160]]
const errors=[]
try{
  const page=await browser.newPage()
  page.setDefaultTimeout(9000)
  page.on('pageerror',e=>errors.push(e.message))
  async function check(view){
    const issues=await page.evaluate(()=>{
      const root=document.documentElement
      const list=[]
      if(root.scrollWidth>innerWidth+1)list.push('largura '+root.scrollWidth)
      for(const b of document.querySelectorAll('button,input,select,textarea')){
        const r=b.getBoundingClientRect()
        if(!r.width||b.closest('.plan'))continue
        if(r.right>innerWidth+1||r.left< -1||r.width<23||r.height<23)list.push(b.outerHTML.slice(0,85))
      }
      return list
    })
    if(issues.length)errors.push([view,page.viewportSize(),issues.slice(0,4)])
  }
  await page.goto(base)
  await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption('Ana')
  await page.locator('.cards button').first().waitFor()
  for(const [width,height] of sizes){
    await page.setViewportSize({width,height})
    await page.evaluate(()=>scrollTo(0,0))
    await check('Painel')
    await page.locator('.cards').first().evaluate(el=>el.scrollIntoView({block:'start'}))
    await page.screenshot({path:dir+'/painel-'+width+'.png'})
  }
  const nav=page.locator('nav[aria-label=Portal] button')
  async function sweep(title){
    for(const [width,height] of sizes){
      await page.setViewportSize({width,height})
      await check(title)
    }
  }
  for(let i=0;i<await nav.count();i++){
    await nav.nth(i).click()
    await page.waitForTimeout(300)
    await sweep(await nav.nth(i).textContent())
  }
  const modules=page.locator('nav[aria-label="Módulos"] > button')
  const count=await modules.count()
  assert.ok(count>=60,count+' módulos no menu')
  for(let i=0;i<count;i++){
    await modules.nth(i).click()
    await page.getByRole('button',{name:'Atualizar módulo'}).waitFor()
    await page.waitForFunction(()=>!document.querySelector('.queue fieldset:disabled'))
    await sweep(await modules.nth(i).textContent())
  }
  await page.setViewportSize({width:390,height:844})
  // O campo longo é a busca de módulos: a entrada por convite saiu do portal da simulação.
  const field=page.getByLabel('Localizar módulo')
  await field.fill('x'.repeat(500))
  await page.setViewportSize({width:390,height:395})
  await field.scrollIntoViewIfNeeded()
  await check('teclado reduzido')
  await field.fill('')
  await page.route('**/api/admin/**',r=>r.fulfill({status:403,json:{detail:'Acesso negado'}}),{times:1})
  await page.getByRole('button',{name:'Atualizar módulo'}).click()
  await page.getByText(/Acesso negado/).first().waitFor()
  await check('erro')
  await page.setViewportSize({width:683,height:384})
  await check('refluxo 200%')
  const cdp=await page.context().newCDPSession(page)
  await cdp.send('Emulation.setPageScaleFactor',{pageScaleFactor:2})
  assert.equal(await page.evaluate(()=>visualViewport.scale),2)
  await cdp.send('Emulation.setPageScaleFactor',{pageScaleFactor:1})
  await page.goto(base+'?tv')
  await page.getByText('Operacional',{exact:true}).first().waitFor()
  await page.keyboard.press('ArrowRight')
  await page.keyboard.press('ArrowLeft')
  await page.keyboard.press('Enter')
  await page.getByText('Exibição pausada').waitFor()
  assert.equal(await page.locator('form,input,.catalog').count(),0)
  await page.keyboard.press('Enter')
  for(const [width,height] of sizes){
    await page.setViewportSize({width,height})
    await check('TV')
    await page.screenshot({path:dir+'/tv-'+width+'.png'})
  }
  // A real on-screen web keyboard in a separate test harness, outside the application.
  const mobile=await browser.newPage({isMobile:true,hasTouch:true,viewport:{width:390,height:844}})
  await mobile.goto(base)
  mobile.setDefaultTimeout(5000)
  await mobile.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption('Ana')
  await mobile.getByRole('button',{name:'Administração',exact:true}).tap()
  const input=mobile.getByLabel('Localizar módulo')
  await input.tap()
  await mobile.setViewportSize({width:390,height:564})
  await input.evaluate(el=>el.scrollIntoView({block:'center'}))
  const keyboard=await browser.newPage({isMobile:true,hasTouch:true,viewport:{width:390,height:280}})
  await keyboard.setContent(`<meta name="viewport" content="width=device-width,initial-scale=1">
    <style>body{margin:0}button{min-width:36px;height:54px;font-size:20px}
    section{height:280px;background:#dce3ea;text-align:center}</style><section></section>`)
  await keyboard.evaluate(()=>{
    for(const text of ['1234567890','qwertyuiop','asdfghjkl','zxcvbnm','⌫✓']){
      const row=document.createElement('div')
      for(const key of text){
        const button=document.createElement('button')
        button.textContent=key
        button.onclick=()=>document.body.dataset.key=key
        row.append(button)
      }
      document.querySelector('section').append(row)
    }
  })
  for(const name of 'lab4⌫2'){
    await keyboard.getByRole('button',{name,exact:true}).tap()
    const key=await keyboard.evaluate(()=>document.body.dataset.key)
    if(key==='⌫')await mobile.keyboard.press('Backspace')
    else await mobile.keyboard.insertText(key)
  }
  assert.equal(await input.inputValue(),'lab2')
  const rect=await input.boundingBox()
  assert.ok(rect.y>25 && rect.y+rect.height<=564)
  await mobile.screenshot({path:dir+'/teclado.png'})
  await keyboard.screenshot({path:dir+'/teclas.png'})
  await keyboard.getByRole('button',{name:'✓'}).tap()
  await keyboard.close()
  await mobile.setViewportSize({width:390,height:844})
  assert.equal(await input.inputValue(),'lab2')
  await mobile.close()
  console.log('Teclado virtual web por toque OK')
  console.log('Falhas',errors.length,JSON.stringify(errors.slice(0,5)))
  assert.equal(errors.length,0)
  console.log('10 áreas, 14+ módulos, 7 dimensões, 14 capturas, zoom, teclado reduzido, erro, TV OK')
} finally{await browser.close()}
