import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {abrir,aceita,sobra} from './ui.mjs'
// Etapa 70 pela tela (depois de tests/marketing70.py): kit ativo, entrega aprovada, relatório, anúncios, recusa ética e responsividade.
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try {
  const page=await browser.newPage({viewport:{width:390,height:844}})
  const external=[]
  await page.route('**/*',r=>{if(new URL(r.request().url()).origin==='http://127.0.0.1:4232')return r.continue();external.push(r.request().url());return r.abort()})
  page.setDefaultTimeout(90000)
  await aceita(page)
  const click=name=>page.getByRole('button',{name,exact:true}).click()
  const login=async who=>{await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption(who);await page.getByRole('button',{name:'Conta de '+who.split('@')[0],exact:true}).waitFor()}
  await page.goto('http://127.0.0.1:4232/')
  await login('Lia')
  await abrir(page,'Kit de Marketing')
  await page.getByRole('article',{name:'Rui'}).getByText(/Kit: Marketing · Rui v\d+ · Ativo · Agente: Rui agente · Persona efetiva: Rui/).waitFor()
  await page.getByRole('article',{name:'Nara'}).getByText(/Persona efetiva: Nara/).waitFor()
  // Entrega aprovada pelo teste de servidor
  const done=page.getByRole('article',{name:/^Entrega MKT-/}).filter({hasText:'· Aprovada'}).first()
  await done.getByText(/Auditoria SEO: 15 achados com prioridade e correção/).waitFor()
  await done.getByText(/Páginas programáticas: 50 geradas · duplicatas 0 · quase duplicatas 0/).waitFor()
  await done.getByRole('button',{name:/^Ver arquivos de MKT-/}).click()
  const files=page.getByRole('article',{name:'Arquivos da entrega'})
  await files.getByText(/regenerados e idênticos ao registro: sim/).waitFor()
  await files.locator('summary',{hasText:'Relatório de conversão'}).click()
  assert((await files.getByLabel('Relatório CRO').textContent()).length>200,'relatório de conversão vazio')
  const seo=await files.getByLabel('Relatório SEO').textContent()
  for(const rule of ['Página do sitemap bloqueada pelo robots.txt','Página linkada com noindex','Canonical aponta para outra página','Link interno quebrado','Página sem title',
    'Meta description repetida','Página sem h1','Mais de um h1','html sem atributo lang','Imagem sem texto alternativo','Imagem acima do limiar de peso',
    'Imagem sem width e height','Scripts síncronos no head','Página indexável fora do sitemap','Conteúdo abaixo do mínimo de palavras'])assert(seo.includes(rule),'relatório sem '+rule)
  assert.equal((seo.match(/^\| (Alta|Média|Baixa) \|/gm)||[]).length,15)
  assert.equal(await files.getByLabel('Páginas programáticas').locator('li').count(),50)
  // Títulos Google conferidos na tela contra o limite exibido
  const heads=await files.getByRole('table').filter({has:page.getByText(/Títulos Google \(máximo 30 caracteres\)/)}).locator('tbody tr td:first-child').allTextContents()
  assert(heads.length>=3&&heads.length<=15&&heads.every(h=>[...h.normalize('NFC')].length<=30),heads.join('|'))
  const width=async name=>files.getByRole('img',{name}).evaluate(i=>i.complete?i.naturalWidth:new Promise(ok=>i.onload=()=>ok(i.naturalWidth)))
  assert.equal(await width('Captura da página programática no navegador isolado'),390)
  assert.equal(await width('Captura do artigo citável no navegador isolado'),390)
  // Recusa de padrão manipulativo pela tela
  await page.getByLabel('Texto do material').fill('Não, prefiro pagar mais caro')
  await page.getByRole('form',{name:'Verificar texto'}).getByRole('button').click()
  await page.getByLabel('Resultado da verificação ética').getByText(/Recusado \(422\): Recusado: PP-03 Confirmshaming \(praticas-proibidas v1\.0\.0\)/).waitFor()
  await page.getByLabel('Recusas registradas').getByText(/verificação ética · Recusado: PP-03/).first().waitFor()
  await page.getByText(/Sem conferência automática com a fonte/).first().waitFor()
  for(const w of [390,1280]){
    await page.setViewportSize({width:w,height:900})
    await page.getByRole('heading',{name:'Kit de Marketing',level:2}).scrollIntoViewIfNeeded()
    assert(await sobra(page)<=0,'rolagem horizontal em '+w)
    await page.screenshot({path:'.local/tmp/tela70-'+w+'.png'})
  }
  await files.scrollIntoViewIfNeeded()
  await page.screenshot({path:'.local/tmp/tela70-arquivos.png'})
  // Boreal não vê a entrega de Aurora
  await page.reload()
  await login('Bia')
  await abrir(page,'Kit de Marketing')
  await page.getByRole('heading',{name:'Kit de Marketing',level:2}).waitFor()
  assert.equal(await page.getByRole('article',{name:/^Entrega MKT-/}).count(),0)
  assert.deepEqual(external,[],'requisição externa: '+external.join(', '))
  console.log(`Tela do kit de Marketing OK: Rui e Nara ativos, relatório com 15 achados, 50 páginas, ${heads.length} títulos ≤ 30, capturas de 390 px, recusa PP-03 exibida, Boreal sem entregas de Aurora; 390 e 1280 px sem rolagem horizontal`)
}finally{await browser.close()}
