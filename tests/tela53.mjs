import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {readdirSync,statSync} from 'node:fs'
import {abrir,aceita,sobra} from './ui.mjs'
const dir='.local/share/53/'
const report=dir+readdirSync(dir).filter(f=>f.startsWith('report-')).sort((a,b)=>statSync(dir+b).mtimeMs-statSync(dir+a).mtimeMs)[0]
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try {
 const page=await browser.newPage({viewport:{width:390,height:844}})
 page.setDefaultTimeout(8000)
 await aceita(page)
 await page.goto('http://127.0.0.1:4232/')
 const go=async(who,role)=>{
  await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption(who)
  await abrir(page,'Runtimes e formatos')
  await page.getByText('Perfil '+role+' ·').waitFor()
 }
 await go('Rui','Engenharia')
 await page.getByLabel('Relatório do executor isolado (JSON)').setInputFiles(report)
 await page.getByRole('button',{name:'Importar relatório'}).click()
 await page.getByText(/passou 31 · falhou 0 · bloqueado 10/).first().waitFor()
 await page.getByRole('row',{name:/Python python:3\.12-slim Instalado e verificado Python 3\.12\.16/}).waitFor()
 await page.getByRole('row',{name:/Pascal Free Pascal 3\.2\.2 Não instalado · bloqueado/}).waitFor()
 await page.getByText(/Projetos Delphi com VCL/).waitFor()
 await page.getByLabel('Arquivo até 64 KiB').setInputFiles('fixtures/runtimes53/bad.yaml')
 await page.locator('select[name=format]').selectOption('YAML')
 await page.getByRole('button',{name:'Validar formato'}).click()
 await page.getByText(/Inválido · ValueError: Tag, âncora/).waitFor()
 const quem=page.getByLabel('Agente especializado').first();await quem.selectOption(await quem.locator('option',{hasText:/^João( · |$)/}).first().getAttribute('value'))
 await page.getByRole('button',{name:'Encaminhar relatório'}).first().click()
 await page.getByText(/Relatório encaminhado a João/).first().waitFor()
 assert.ok(await sobra(page)<=0)
 await page.screenshot({path:'.local/tmp/tela53.png'})
 console.log('Relatório 31/0/10, registro com bloqueados, nota Delphi, YAML inseguro recusado e encaminhamento a João em 390 px OK')
} finally { await browser.close() }
