import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {abrir,aceita,sobra} from './ui.mjs'
// Etapa 71 pela tela (depois de tests/social71.py): kit ativo, pauta → rascunho → sugestões de texto, arquivos da entrega agendada,
// carrossel, vídeo, PDF, e-mails, sequência com descadastro, limites, responsividade e isolamento.
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try {
  const page=await browser.newPage({viewport:{width:390,height:844}})
  const external=[],errors=[]
  await page.route('**/*',r=>{const u=new URL(r.request().url());if(u.origin==='http://127.0.0.1:4232'||u.protocol==='blob:'||u.protocol==='data:')return r.continue();external.push(r.request().url());return r.abort()})
  page.on('pageerror',e=>errors.push(e.message))
  page.setDefaultTimeout(90000)
  await aceita(page)
  const click=name=>page.getByRole('button',{name,exact:true}).click()
  const login=async who=>{await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption(who);await page.getByRole('button',{name:'Conta de '+who.split('@')[0],exact:true}).waitFor()}
  await page.goto('http://127.0.0.1:4232/')
  await login('Lia')
  await abrir(page,'Kit de Social & Conteúdo')
  await page.getByRole('article',{name:'Bia'}).getByText(/Kit: Social & Conteúdo · Bia v\d+ · Ativo · Agente: Bia agente · Persona efetiva: Bia/).waitFor()
  await page.getByRole('article',{name:'Tereza'}).getByText(/Persona efetiva: Tereza/).waitFor()
  // Pauta → rascunho → sugestões de texto pela tela
  await page.getByRole('form',{name:'Criar pauta'}).getByRole('button').last().click()
  const fresh=page.getByRole('article',{name:/^Entrega SOC-/}).filter({hasText:'· Pauta'}).first()
  await fresh.getByRole('button',{name:'Gerar rascunho'}).click()
  const draft=page.getByRole('article',{name:/^Entrega SOC-/}).filter({hasText:'· Rascunho'}).first()
  await draft.getByText(/Rascunho de Bia agente: calendário válido/).waitFor()
  await draft.getByRole('button',{name:'Ver sugestões de texto'}).click()
  const sugg=page.getByRole('table',{name:'Sugestões da revisão linguística'})
  await sugg.getByText('você',{exact:true}).first().waitFor()
  await sugg.getByText('kit faça você mesmo',{exact:true}).first().waitFor()
  // Entrega agendada pelo teste de servidor
  const done=page.getByRole('article',{name:/^Entrega SOC-/}).filter({hasText:'· Agendada'}).first()
  await done.getByText(/Calendário: 30 dias \(30 datas distintas\)/).waitFor()
  await done.getByText(/Revisão linguística: rodada 2 .* pendentes 0/).waitFor()
  await done.getByText(/Agendamento simulado por Davi: 30 itens .* publicados 0/).waitFor()
  await done.getByRole('button',{name:/^Ver arquivos de SOC-/}).click()
  const files=page.getByRole('article',{name:'Arquivos da entrega'})
  await files.getByText(/regenerados e idênticos ao registro: sim/).waitFor()
  assert.equal(await files.getByRole('table',{name:'Calendário editorial'}).locator('tbody tr').count(),30)
  const cards=files.getByRole('img',{name:/^Card \d do carrossel/})
  assert.equal(await cards.count(),5)
  for(let i=0;i<5;i++)assert.equal(await cards.nth(i).evaluate(im=>im.complete?im.naturalWidth:new Promise(ok=>im.onload=()=>ok(im.naturalWidth))),1080)
  const video=files.getByLabel('Vídeo da entrega')
  assert.match(await video.getAttribute('src'),/^blob:/)
  assert.equal(await files.getByLabel('Cenas do roteiro').locator('li').count(),5)
  assert.match(await files.getByLabel('PDF do e-book').innerText(),/^\d+ páginas/)
  const [ebook]=await Promise.all([page.waitForEvent('download'),files.getByRole('button',{name:'Baixar e-book (PDF)'}).click()]);assert.equal(ebook.suggestedFilename(),'ebook-horta.pdf')
  assert.equal(await files.getByLabel('E-mails da sequência').locator(':scope > li').count(),5)
  await files.getByText(/enviado: não/).waitFor()
  // Sequência: L02 descadastrado e envios cancelados
  const seq=page.getByRole('article',{name:/^Sequência SEQ/}).filter({hasText:'dia simulado 20'}).first()
  const rows=await seq.getByRole('table').locator('tbody tr').allTextContents()
  assert(rows.filter(r=>r.startsWith('L02')&&r.includes('Cancelado')&&r.includes('Descadastro')).length===3,rows.join('|'))
  assert(rows.filter(r=>r.includes('Entregue na caixa local')).length===12,rows.join('|'))
  await page.getByText(/Descadastrados: .*L02/).waitFor()
  await page.getByText(/Sem conferência automática com a fonte/).first().waitFor()
  for(const w of [390,1280]){
    await page.setViewportSize({width:w,height:900})
    await page.getByRole('heading',{name:'Kit de Social & Conteúdo',level:2}).scrollIntoViewIfNeeded()
    assert(await sobra(page)<=0,'rolagem horizontal em '+w)
    await page.screenshot({path:'.local/tmp/tela71-'+w+'.png'})
  }
  await files.getByRole('img',{name:/^Card 1 do carrossel/}).scrollIntoViewIfNeeded()
  await page.screenshot({path:'.local/tmp/tela71-arquivos.png'})
  await seq.scrollIntoViewIfNeeded()
  await page.screenshot({path:'.local/tmp/tela71-sequencia.png'})
  // Boreal não vê as entregas de Aurora
  await page.reload()
  await login('Bia')
  await abrir(page,'Kit de Social & Conteúdo')
  await page.getByRole('heading',{name:'Kit de Social & Conteúdo',level:2}).waitFor()
  assert.equal(await page.getByRole('article',{name:/^Entrega SOC-/}).count(),0)
  assert.equal(await page.getByRole('article',{name:/^Sequência SEQ/}).count(),0)
  assert.deepEqual(errors,[],'erros na página: '+errors.join(' | '))
  assert.deepEqual(external,[],'requisição externa: '+external.join(', '))
  console.log('Tela do kit de Social & Conteúdo OK: Bia e Tereza ativas, pauta → rascunho → sugestões de texto pela tela, calendário de 30 linhas, 5 cards de 1080 px, vídeo e PDF da entrega, 5 e-mails, L02 com 3 envios cancelados, 12 entregas na caixa local, Boreal sem entregas de Aurora; 390 e 1280 px sem rolagem horizontal')
}finally{await browser.close()}
