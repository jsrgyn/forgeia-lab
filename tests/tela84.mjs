// Etapa 84 · estúdio Markdown: prévia segura (tabela, código, tarefas, imagem, Mermaid), rascunho recuperado, modos,
// edição concorrente, aprovação, citação no RAG, exportação HTML e edição da especialização DBA pelo mesmo editor.
// Requer uma base RAG da Ana criada por tests/markdown84.py (alias md84-*).
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {abrir,emMarkdown,sobra} from './ui.mjs'
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
const origin='http://127.0.0.1:4232'
const tag=Math.random().toString(16).slice(2,8)
const slug='ui84-'+tag
const PNG=Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==','base64')
const MD=`---
tipo: Manual
---
# Rotina DBA ${tag}

Checklist semanal com **prioridade** e termo kriptonita${tag}.

| Banco | Janela |
|---|---|
| MySQL 8 | sábado |

- [x] backup conferido
- [ ] reindexar

![logo](anexos/p.png) ![remota](https://exemplo.invalid/x.png)

<img src=x onerror="window.__xss=1"> <script>window.__xss=2</script>

\`\`\`sql
SELECT 1;
\`\`\`

\`\`\`mermaid
graph LR
A[Backup] --> B[Restaurar]
\`\`\`
`
// O portal aceita 30 acessos por minuto: espera a janela, como em ui.mjs, em vez de acusar falha falsa.
async function session(page,person,area){
 for(let i=0;;i++){
  let limited=false;const see=r=>{if(r.status()===429)limited=true};page.on('response',see)
  try{return await enter(page,person,area)}catch(e){if(!limited||i>7)throw e;console.log('limite de login: aguardando');await page.waitForTimeout(8000)}finally{page.off('response',see)}
 }
}
async function enter(page,person,area){
 await page.goto(origin)
 await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption(person)
 await page.getByRole('button',{name:'Conhecimento',exact:true}).click()
 await abrir(page,'Biblioteca editorial')
 await page.getByRole('heading',{name:'Biblioteca editorial · Markdown'}).waitFor()
}
const lista=async page=>{const d=page.locator('details.bloco').filter({has:page.locator('summary',{hasText:'Documentos'})}).first();if(!await d.evaluate(x=>x.open))await d.locator('summary').first().click()}
const openDoc=async(page,re)=>{await lista(page);await page.getByRole('list',{name:'Documentos'}).getByRole('button',{name:re}).first().click();await page.waitForTimeout(400)}
try{
 const ctx=await browser.newContext({acceptDownloads:true})
 const page=await ctx.newPage()
 page.setDefaultTimeout(10000);await emMarkdown(page)
 const errors=[]
 page.on('pageerror',e=>errors.push(e.message))
 await page.route('**/*',r=>new URL(r.request().url()).origin===origin?r.continue():r.abort())
 await session(page,'Ana')
 await page.getByLabel('Identificador').fill(slug)
 await page.getByLabel('Título editorial').fill('Rotina DBA '+tag)
 await page.getByLabel('Pasta editorial').fill('DBA')
 await page.getByLabel(/Importar MD/).setInputFiles({name:'p.png',mimeType:'image/png',buffer:PNG})
 const editor=page.getByRole('textbox',{name:'Markdown',exact:true})
 await editor.fill(MD);await page.getByRole('button',{name:'Lado a lado',exact:true}).click()
 const preview=page.locator('[aria-label="Prévia Markdown"]')
 await preview.locator('table').nth(1).waitFor()
 assert.equal(await preview.locator('input[type=checkbox]').count(),2)
 assert.equal(await preview.locator('img[src^="data:image/png"]').count(),1)
 assert.equal(await preview.locator('img[src="x"], script').count(),0)
 assert.match(await preview.innerText(),/imagem bloqueada: remota/)
 assert.match(await preview.innerText(),/onerror/)
 await preview.getByRole('img',{name:/Diagrama de fluxo: Backup para Restaurar/}).waitFor()
 await preview.locator('code[data-lang="sql"]').waitFor()
 await page.getByRole('table',{name:/Front matter/}).waitFor()
 assert.equal(await page.evaluate(()=>window.__xss),undefined)
 console.log('Prévia: tabela, tarefas, imagem de anexo, Mermaid em SVG, código SQL; HTML inseguro inerte')
 // Modos preservam conteúdo e sinal de pendência.
 for(const m of ['Prévia','Leitura','Apresentação','Editar','Lado a lado'])await page.getByRole('button',{name:m,exact:true}).click()
 assert.match(await editor.innerText(),new RegExp('kriptonita'+tag))
 await page.getByText('● Alterações pendentes').waitFor()
 // Telas: celular retrato e paisagem, tablet e desktop.
 for(const [width,height] of [[390,850],[850,390],[800,850],[1280,850]]){
  await page.setViewportSize({width,height})
  await page.screenshot({path:`.local/tmp/md84-${width}x${height}.png`})
  assert.ok(await sobra(page)<=0,'rolagem horizontal em '+width)
 }
 // Rascunho automático recuperado após recarga.
 await page.waitForTimeout(900)
 await session(page,'Ana')
 await page.getByRole('button',{name:'Recuperar rascunho'}).click()
 assert.match(await editor.innerText(),new RegExp('kriptonita'+tag))
 assert.equal(await page.getByLabel('Identificador').inputValue(),slug)
 console.log('Rascunho local recuperado após recarga')
 const base=page.getByLabel('Base de conhecimento')
 const alias=await base.evaluate(s=>[...s.options].map(o=>o.value).find(v=>v.startsWith('md84-')))
 assert.ok(alias,'rode tests/markdown84.py antes para criar a base md84-*')
 await base.selectOption(alias)
 await page.getByRole('button',{name:'Enviar para revisão'}).click()
 await page.getByRole('alert').filter({hasText:'Recurso externo recusado'}).waitFor()
 console.log('Imagem externa recusada ao salvar; rascunho preservado')
 await editor.fill(MD.replace(' ![remota](https://exemplo.invalid/x.png)',''))
 await page.getByRole('button',{name:'Enviar para revisão'}).click()
 await page.getByText('Versão v1 enviada para revisão independente.').waitFor()
 // Edição concorrente: outra sessão grava v2 a partir da v1; esta sessão é recusada ao salvar.
 const other=await (await browser.newContext()).newPage();await emMarkdown(other) // outro dispositivo: sessão própria
 await session(other,'Ana')
 await openDoc(other,new RegExp('Rotina DBA '+tag+' · v1'))
 await other.getByRole('textbox',{name:'Markdown',exact:true}).press('End')
 await other.getByRole('textbox',{name:'Markdown',exact:true}).pressSequentially(' Ajuste da outra aba.')
 await other.getByRole('button',{name:'Enviar para revisão'}).click()
 await other.getByText('Versão v2 enviada para revisão independente.').waitFor()
 await other.close()
 await editor.press('End')
 await editor.pressSequentially(' Ajuste concorrente.')
 await page.getByRole('button',{name:'Enviar para revisão'}).click()
 await page.getByRole('alert').filter({hasText:'Edição concorrente'}).waitFor().catch(async e=>{console.log(await page.getByRole('alert').allInnerTexts(),await page.getByRole('status').allInnerTexts());await page.screenshot({path:'.local/tmp/md84-erro.png'});throw e})
 console.log('Edição concorrente recusada:',(await page.getByRole('alert').filter({hasText:'Edição concorrente'}).innerText()).slice(0,90))
 // Revisora aprova e publica; o job de índice roda para a dona da base.
 await session(page,'Carla')
 await openDoc(page,new RegExp('Rotina DBA '+tag+' · v2 · Revisão'))
 await page.getByRole('button',{name:'Aprovar e publicar'}).click()
 await lista(page);await page.getByRole('list',{name:'Documentos'}).getByRole('button',{name:new RegExp('Rotina DBA '+tag+' · v2 · Publicado')}).waitFor()
 // Autora testa a recuperação: citação real md:slug v2.
 await session(page,'Ana')
 await page.getByRole('button',{name:'Descartar rascunho'}).click().catch(()=>{})
 await openDoc(page,new RegExp('Rotina DBA '+tag+' · v2 · Publicado'))
 await page.getByLabel('Pergunta de teste').fill('checklist semanal kriptonita'+tag)
 await page.waitForTimeout(1500)
 await page.getByRole('form',{name:'Testar recuperação'}).getByRole('button').click()
 await page.getByText(new RegExp(`Citação: md:${slug} v2`)).waitFor()
 console.log('Citação real no RAG: md:'+slug+' v2')
 const [dl]=await Promise.all([page.waitForEvent('download'),page.getByRole('button',{name:'Exportar HTML'}).click()])
 const html=readFileSync(await dl.path(),'utf8')
 assert.ok(!html.includes('<script')&&html.includes('Content-Security-Policy')&&html.includes('<svg'))
 await page.screenshot({path:'.local/tmp/md84-publicado.png',fullPage:false})
 console.log('Exportação HTML higienizada baixada')
 // Edição da especialização DBA pelo mesmo editor Markdown e nova versão.
 await abrir(page,'Personalidades e especializações')
 const busca=page.getByLabel('Buscar em perfis');if(await busca.count())await busca.fill('DBA Multiplataforma')
 const card=page.getByRole('article',{name:'Perfil DBA Multiplataforma',exact:true})
 await card.getByRole('button',{name:'Abrir perfil'}).click()
 const before=Number((await card.getByRole('heading').first().innerText()).match(/v(\d+)$/)[1])
 const md=card.getByRole('textbox',{name:'Instruções'})
 await md.press('Control+End')
 await md.pressSequentially(`\n\n## Revisão ${tag}\n\n- [x] Revisado pelo editor Markdown`)
 await card.getByRole('button',{name:'Prévia',exact:true}).click()
 await card.getByRole('article',{name:'Prévia · Instruções'}).getByRole('heading',{name:'Revisão '+tag}).waitFor()
 await card.getByRole('button',{name:'Salvar nova versão'}).click()
 await page.getByRole('heading',{name:new RegExp(`^DBA Multiplataforma · Especialização · Ativo · v${before+1}$`)}).waitFor()
 console.log(`Especialização DBA editada pelo editor Markdown: v${before} → v${before+1}`)
 assert.deepEqual(errors,[])
 console.log('tela84 OK')
}finally{await browser.close()}
