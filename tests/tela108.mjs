// Etapa 108 · mapa navegável por mouse e teclado, filtros e lista equivalente.
import {start} from './ui.mjs'
const {browser,page,open,sizes,done,assert}=await start()
try{
 await open('Lia','Grafo de conhecimento')
 // O mapa corta nos 300 nós mais ligados: com muitos grafos acumulados, procura uma tabela que ainda tenha a vizinhança inteira.
 const g=page.locator('.grafo'),found=g.getByRole('navigation',{name:'Nós encontrados'}).getByRole('button');let before=0,fields=0,total=1
 for(let i=0;i<total&&!(before>=6&&fields);i++){
  await g.getByLabel('Tipo').selectOption('tabela');await g.getByLabel('Procurar nó').fill('cliente');await found.first().waitFor();total=await found.count()
  await found.nth(i).click();await g.getByRole('status').getByText('(tabela)').waitFor()
  await g.getByLabel('Tipo').selectOption('');await g.getByLabel('Distância').selectOption('3')
  before=await g.locator('svg .node').count();fields=await g.locator('svg .node').filter({hasText:'campo'}).count()
 }
 assert.ok(before>=6&&fields,`poucos nós: ${before} em ${total} tabelas`)
 const n=g.locator('svg .node').filter({hasText:'campo'}).first();await n.focus();await page.keyboard.press('Enter');await g.getByRole('status').getByText('(campo)').waitFor()
 await g.getByText(/^Relações em lista/).click();const rows=await g.locator('tbody tr').count();assert.equal(rows,await g.locator('svg .edge').count())
 await g.getByLabel('Só observadas').check();assert.equal(await g.locator('svg .back').count(),0)
 await page.locator('.grafo').scrollIntoViewIfNeeded();await page.screenshot({path:'.local/tmp/tela108a.png'});await sizes('tela108');await done('tela108')
}finally{await browser.close()}
