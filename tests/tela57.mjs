import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {abrir,aceita,emMarkdown,escolhe,sobra} from './ui.mjs'
// Etapa 57: Ana atribui pela tela a persona do último ensaio (kits57.py) a Maria, confere as
// ferramentas efetivas, remove a atribuição e confere o painel em 390 px e em desktop.
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try {
 for(const [width,height] of [[390,844],[1280,900]]){
  const page=await browser.newPage({viewport:{width,height}});await emMarkdown(page)
  page.setDefaultTimeout(8000)
  await aceita(page)
  await page.goto('http://127.0.0.1:4232/')
  await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption('Ana')
  await abrir(page,'Personas e kits')
  await page.locator('summary',{hasText:'Manutenção'}).click()
  await page.getByText(/Módulo ativado neste ambiente · migração aplicada/).waitFor()
  const assign=page.locator('form',{has:page.getByRole('button',{name:'Atribuir persona ao agente'})})
  await escolhe(assign,'Agente','Maria')
  // Sem persona do ensaio, rode tests/kits57.py antes.
  const persona=await escolhe(assign,'Persona',/^Rui [0-9a-f]{6} · Marketing$/,'Rui ')
  const tag=persona.slice(4,10)
  await assign.getByRole('button',{name:'Atribuir persona ao agente'}).click()
  const binding=page.getByRole('list',{name:'Atribuições ativas'}).getByRole('listitem').filter({hasText:'Maria → '+persona.split(' · ')[0]})
  await binding.waitFor()
  const effective=page.getByRole('form',{name:'Conferir permissões'})
  await escolhe(effective,'Conferir agente','Maria')
  await effective.getByRole('button').click()
  const panel=page.getByLabel('Permissões efetivas')
  await panel.getByText('Persona: Rui '+tag).waitFor()
  const tools=await panel.getByRole('list',{name:'Ferramentas permitidas'}).getByRole('listitem').allTextContents()
  assert.deepEqual(tools,['ler-briefing-'+tag])
  assert.ok(await sobra(page)<=0,'rolagem horizontal em '+width)
  await page.screenshot({path:`.local/tmp/tela57-${width}.png`,fullPage:false})
  await binding.getByRole('button',{name:'Remover'}).click()
  await binding.waitFor({state:'detached'})
  await page.getByText('Persona: nenhuma · Sem persona ativa').waitFor()
  console.log(`Atribuição pela tela, ferramentas efetivas [ler-briefing-${tag}] e remoção em ${width} px OK`)
  await page.close()
  await new Promise(r=>setTimeout(r,15000))
 }
} finally { await browser.close() }
