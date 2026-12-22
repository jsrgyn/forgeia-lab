// Teste funcional real no portal. Requer resultados do runner: sh qa50 api v1 e sh qa50 api v2.
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {readdirSync,statSync,readFileSync,writeFileSync} from 'node:fs'
const dir='.local/share/33/qa/'
const latest=p=>dir+readdirSync(dir).filter(f=>f.startsWith(p)&&f.endsWith('.json')).sort((a,b)=>statSync(dir+b).mtimeMs-statSync(dir+a).mtimeMs)[0]
const v1=latest('api-v1-'),v2=latest('api-v2-')
const sha=JSON.parse(readFileSync(v1)).sha
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
const started=Date.now()
let error=null
try {
 const page=await browser.newPage({viewport:{width:390,height:844}})
 page.setDefaultTimeout(8000)
 await page.goto('http://127.0.0.1:4232/')
 const as=async who=>{
  await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption(who)
  await page.getByRole('button',{name:'Administração',exact:true}).click()
  await page.getByRole('button',{name:'QA e evidências',exact:true}).click()
  await page.getByRole('heading',{name:'QA e evidências'}).waitFor()
 }
 const ok=async()=>{await page.getByRole('status').filter({hasText:/Registro salvo|"id"/}).first().waitFor();assert.equal(await page.getByRole('alert').count(),0)}
 await as('Lia')
 assert.equal(await page.getByRole('button',{name:'Salvar caso'}).count(),0,'programação não edita casos')
 await as('Carla')
 const name='API-003 recusar cliente sem nome'
 await page.getByLabel('Nome do caso').fill(name)
 await page.getByLabel('Requisito (demanda)').fill('D01')
 await page.getByLabel('Tipo').selectOption('API')
 await page.getByRole('button',{name:'Salvar caso'}).click();await ok()
 const load=async file=>{
  await page.getByLabel('Arquivo').setInputFiles(file)
  await page.getByLabel('Formato').selectOption('runner')
  await page.getByRole('button',{name:'Importar resultado'}).click();await ok()
 }
 await load(v1)
 const defect=page.locator('article').filter({hasText:name+' · Aberto · SHA '+sha.slice(0,12)}).last()
 await defect.waitFor()
 await as('Lia')
 await defect.getByLabel('SHA da correção').fill(sha)
 await defect.getByRole('button',{name:'Marcar corrigido'}).click();await ok()
 await as('Carla')
 await load(v2)
 const fixed=page.locator('article').filter({hasText:name+' · Corrigido · SHA '+sha.slice(0,12)}).last()
 // Execução v2 (passou) mais recente: o mesmo SHA pode ter execuções v1 que falharam em ensaios anteriores.
 const runs=await fixed.getByLabel('Execução do reteste').locator('option').evaluateAll(o=>o.map(x=>[x.value,x.textContent]))
 const pass=runs.filter(([,t])=>t.split(' · ')[1]==='v2').pop()
 assert.ok(pass,'sem execução v2 para o SHA da correção')
 await fixed.getByLabel('Execução do reteste').selectOption(pass[0])
 await fixed.getByRole('button',{name:'Registrar reteste'}).click();await ok()
 const closed=page.locator('article').filter({hasText:name+' · Fechado · SHA '+sha.slice(0,12)}).last()
 await closed.getByText('Aberto · Carla').waitFor()
 await closed.getByText('Corrigido · Lia').waitFor()
 await page.getByText(/falhou · API-003 recusar cliente sem nome · esperado 422/).first().waitFor()
 await page.getByText(/Ferramentas, edições e limites/).click()
 await page.getByText(/k6 · Intercâmbio por arquivo · --summary-export JSON · não instalado/).waitFor()
 await page.getByRole('button',{name:'Montar requisição Jira Cloud'}).click()
 await page.locator('pre').filter({hasText:'/rest/api/3/issue'}).waitFor()
 assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth))
 await page.screenshot({path:'.local/tmp/tela50.png',fullPage:false})
 console.log('Caso pela Qualidade, falha real importada, defeito, correção pela autoria, reteste com histórico e contrato Jira em 390 px OK')
} catch(e){error=e;throw e}
finally {
 await browser.close()
 const seconds=((Date.now()-started)/1000).toFixed(2)
 writeFileSync(dir+'tela50.xml',`<testsuite name="tela50" tests="1" failures="${error?1:0}"><testcase classname="tela50" name="FUNC-001 fluxo de defeito no portal" time="${seconds}">${error?'<failure message="falha"/>':''}</testcase></testsuite>`)
}
