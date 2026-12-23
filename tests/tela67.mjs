import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
// Etapa 67 pela tela: bash executa no serviço isolado, abuso recusado com categoria, prompt versionado. 390 e 1280 px.
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try {
  const page=await browser.newPage({viewport:{width:390,height:844}})
  await page.route('**/*',r=>new URL(r.request().url()).origin==='http://127.0.0.1:4232'?r.continue():r.abort())
  page.setDefaultTimeout(30000)
  const click=name=>page.getByRole('button',{name,exact:true}).click()
  const result=()=>page.getByRole('article',{name:'Resultado da análise'})
  await page.goto('http://127.0.0.1:4232/')
  await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption('Carla')
  await click('Administração')
  await click('Ferramentas técnicas')
  await page.locator('select[name=kind]').selectOption('bash')
  await page.getByText(/ShellCheck 0.10.0 .* executa no serviço isolado/).waitFor()
  await click('Analisar entrada')
  await result().getByText('Entrada válida').waitFor()
  await result().getByText(/Execução isolada · código 0/).waitFor()
  assert.equal((await result().getByLabel('Saída padrão').innerText()).trim(),'2 projetos')
  await page.locator('textarea[name=source]').fill('curl https://invalid.test')
  await click('Analisar entrada')
  await result().getByText('Entrada recusada').waitFor()
  await result().getByText(/Recusado: saída de rede/).waitFor()
  await page.locator('select[name=kind]').selectOption('Prompts')
  await page.locator('input[name=name]').fill('Tela '+Math.random().toString(16).slice(2,8))
  await click('Analisar entrada')
  await result().getByText(/Regressão · 100% · salvo como v1/).waitFor()
  for(const width of [390,1280]){
    await page.setViewportSize({width,height:844})
    await result().scrollIntoViewIfNeeded()
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'rolagem horizontal em '+width)
    await page.screenshot({path:'.local/tmp/tela67-'+width+'.png'})
  }
  console.log('Tela técnica OK: bash isolado, recusa de rede e prompt v1 em 390 e 1280 px')
}finally{await browser.close()}
