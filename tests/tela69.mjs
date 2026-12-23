import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
// Etapa 69 pela tela (depois de tests/design69.py): kit ativo, arquivos da entrega, guia com contagem documentada e tema do portal.
const documented=Number(readFileSync('docs/ciclo-4/etapa-69.md','utf8').match(/Contagem documentada do guia: (\d+) entradas/)[1])
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
const ratio=(a,b)=>{const l=c=>{const v=c.match(/\d+/g).slice(0,3).map(x=>x/255).map(x=>x<=0.04045?x/12.92:((x+0.055)/1.055)**2.4);return 0.2126*v[0]+0.7152*v[1]+0.0722*v[2]}
  const [x,y]=[l(a),l(b)].sort((p,q)=>q-p);return (x+0.05)/(y+0.05)}
try {
  const page=await browser.newPage({viewport:{width:390,height:844}})
  const external=[]
  await page.route('**/*',r=>{if(new URL(r.request().url()).origin==='http://127.0.0.1:4232')return r.continue();external.push(r.request().url());return r.abort()})
  page.setDefaultTimeout(90000)
  const click=name=>page.getByRole('button',{name,exact:true}).click()
  const login=async who=>{await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption(who);await page.getByRole('button',{name:'Administração',exact:true}).waitFor()}
  const body=()=>page.evaluate(()=>{const s=getComputedStyle(document.body);return {bg:s.backgroundColor,fg:s.color,tema:document.documentElement.dataset.tema||''}})
  await page.goto('http://127.0.0.1:4232/')
  await login('Ana')
  const base=await body()
  assert.equal(base.bg,'rgb(16, 23, 35)','portal deve começar no tema padrão')
  await click('Administração')
  await click('Kit de Design')
  await page.getByRole('article',{name:'Lia'}).getByText(/Kit: Design · Lia v\d+ · Ativo · Agente: Lia agente · Persona efetiva: Lia/).waitFor()
  await page.getByRole('article',{name:'Mila'}).getByText(/Persona efetiva: Mila/).waitFor()
  // Guia: contagem exibida = contagem documentada em etapa-69.md
  const count=await page.getByLabel('Contagem do guia').textContent()
  const [shown,declared]=count.match(/(\d+) entradas contadas · (\d+) declaradas/).slice(1).map(Number)
  assert(shown===documented&&declared===documented&&/contagem confere/.test(count),count+' × '+documented)
  // Arquivos da entrega aprovada pelo teste de servidor
  const done=page.getByRole('article',{name:/^Entrega DSG-/}).filter({hasText:'· Aprovada'}).first()
  await done.getByText(/Contraste mínimo de texto [\d.]+:1 · recursos remotos 0 · requisições bloqueadas 0/).waitFor()
  await done.getByRole('button',{name:/^Ver arquivos de DSG-/}).click()
  const files=page.getByRole('article',{name:'Arquivos da entrega'})
  await files.getByText(/regenerados e idênticos ao registro: sim/).waitFor()
  const width=async name=>files.getByRole('img',{name}).evaluate(i=>i.complete?i.naturalWidth:new Promise(ok=>i.onload=()=>ok(i.naturalWidth)))
  assert.equal(await width('Captura do app autocontido no navegador isolado'),390)
  assert.equal(await width('Arte generativa em SVG'),360)
  assert.equal(await width('Pôster em PNG'),1240)
  // Tema aplicado ao portal por Produto, gravado no servidor
  await click('Aplicar ao portal: Papel')
  await page.getByLabel('Tema do portal').getByText(/Tema do portal: Papel \(aplicado por Ana\)/).waitFor()
  await page.waitForFunction(()=>document.documentElement.dataset.tema==='Papel')
  let t=await body()
  assert.equal(t.bg,'rgb(250, 247, 242)')
  assert(ratio(t.fg,t.bg)>=4.5,'contraste do corpo '+ratio(t.fg,t.bg))
  const btn=await page.getByRole('button',{name:'Atualizar módulo'}).evaluate(b=>{const s=getComputedStyle(b);return {bg:s.backgroundColor,fg:s.color}})
  assert(ratio(btn.fg,btn.bg)>=4.5,'contraste do botão')
  // Outra sessão: o tema vem do servidor ao entrar; Boreal continua no padrão
  await page.reload()
  await login('Bia')
  assert.equal((await body()).bg,'rgb(16, 23, 35)','Boreal não recebe o tema de Aurora')
  await login('Ana')
  await page.waitForFunction(()=>document.documentElement.dataset.tema==='Papel')
  assert.equal((await body()).bg,'rgb(250, 247, 242)')
  await click('Administração')
  await click('Kit de Design')
  await page.getByRole('article',{name:'Tema Papel'}).getByText(/Papel · aplicado/).waitFor()
  for(const w of [390,1280]){
    await page.setViewportSize({width:w,height:900})
    await page.getByRole('heading',{name:'Kit de Design'}).scrollIntoViewIfNeeded()
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'rolagem horizontal em '+w)
    await page.screenshot({path:'.local/tmp/tela69-'+w+'.png'})
  }
  await page.getByRole('heading',{name:'Tema do portal'}).scrollIntoViewIfNeeded()
  await page.screenshot({path:'.local/tmp/tela69-temas.png'})
  // Reversão
  await click('Restaurar tema padrão')
  await page.getByLabel('Tema do portal').getByText('Tema do portal: padrão').waitFor()
  await page.waitForFunction(()=>!document.getElementById('tema-portal'))
  assert.equal((await body()).bg,base.bg)
  assert.deepEqual(external,[],'requisição externa: '+external.join(', '))
  console.log(`Tela do kit de Design OK: Lia e Mila ativas, guia ${shown}=${documented} documentadas, app 390 px, SVG 360 px, pôster 1240 px, tema Papel aplicado e persistido (Boreal intacto), restaurado; 390 e 1280 px sem rolagem horizontal`)
}finally{await browser.close()}
