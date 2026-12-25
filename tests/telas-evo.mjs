// Percorre todas as áreas registradas em EVO_AREAS (ou só as informadas) em 390, 850×390, 800 e 1280, sem erro nem rolagem horizontal.
import {start} from './ui.mjs'
import {readFileSync} from 'node:fs'
const {browser,page,open,sizes,done,assert}=await start()
const all=JSON.parse(readFileSync('apps/web/Evo.jsx','utf8').match(/EVO_AREAS=(\[[^\]]*\])/)[1].replaceAll("'",'"'))
const areas=process.argv.length>2?process.argv.slice(2):all
try{
 await open('Ana',areas[0])
 for(const a of areas){
  await page.setViewportSize({width:1280,height:850})
  await page.getByLabel('Localizar módulo').fill(a)
  await page.getByRole('navigation',{name:'Módulos'}).getByRole('button',{name:a,exact:true}).click()
  await page.locator('section.evo h2').filter({hasText:a}).waitFor()
  assert.ok(await page.locator('section.evo details').count()>0,a+' sem seções')
  // Todo campo tem nome acessível.
  const bare=await page.locator('section.evo :is(input,select,textarea)').evaluateAll(x=>x.filter(i=>!i.labels?.length&&!i.getAttribute('aria-label')).length)
  assert.equal(bare,0,a+' com campo sem rótulo')
  await sizes('evo-'+a.normalize('NFD').replace(/[^\w]+/g,'-').toLowerCase())
 }
 await done('telas-evo · '+areas.length+' áreas')
}finally{await browser.close()}
