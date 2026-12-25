// Etapa 108 · mapa navegável por mouse e teclado, filtros e lista equivalente.
import {start} from './ui.mjs'
const {browser,page,open,sizes,done,assert}=await start()
try{
 await open('Lia','Grafo de conhecimento')
 const g=page.locator('.grafo');await g.getByLabel('Tipo').selectOption('entidade');await g.getByLabel('Procurar nó').fill('Cliente ');await g.getByRole('navigation',{name:'Nós encontrados'}).getByRole('button',{name:/^entidade · Cliente [0-9a-f]{6}/}).last().click()
 await g.getByRole('status').getByText('(entidade)').waitFor();await g.getByLabel('Tipo').selectOption('');await g.getByLabel('Distância').selectOption('3')
 const before=await g.locator('svg .node').count();assert.ok(before>=6,'poucos nós: '+before)
 const n=g.locator('svg .node').filter({hasText:'campo'}).first();await n.focus();await page.keyboard.press('Enter');await g.getByRole('status').getByText('(campo)').waitFor()
 await g.getByText(/^Relações em lista/).click();const rows=await g.locator('tbody tr').count();assert.equal(rows,await g.locator('svg .edge').count())
 await g.getByLabel('Só observadas').check();assert.equal(await g.locator('svg .back').count(),0)
 await page.locator('.grafo').scrollIntoViewIfNeeded();await page.screenshot({path:'.local/tmp/tela108a.png'});await sizes('tela108');await done('tela108')
}finally{await browser.close()}
