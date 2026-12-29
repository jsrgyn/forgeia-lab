// Etapa 83 · Biblioteca de arquivos na tela: CSV protegido, landing com prévia isolada e ZIP, em 390, 850x390, 800 e 1280 px.
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {abrir,sobra} from './ui.mjs'
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try{
 const page=await browser.newPage({acceptDownloads:true});await page.addInitScript(()=>{try{localStorage.setItem('forgeia.formulario.inteiro','sim')}catch{}})
 const origin='http://127.0.0.1:4232'
 const errors=[],outside=[]
 page.on('pageerror',e=>errors.push(e.message))
 page.on('console',m=>{if(m.type()==='error')errors.push(m.text())})
 page.on('response',r=>{if(r.status()>=400)errors.push(r.status()+' '+r.url())})
 await page.route('**/*',r=>{const u=new URL(r.request().url());if(u.origin===origin||u.protocol==='data:'||u.href==='about:srcdoc')return r.continue();outside.push(u.href);return r.abort()})
 await page.goto(origin)
 const click=name=>page.getByRole('button',{name,exact:true}).click()
 await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption('Ana')
 await abrir(page,'Biblioteca de arquivos')
 await page.getByRole('heading',{name:'Biblioteca de arquivos',level:2}).waitFor()
 await page.getByRole('form',{name:'Processar cópia'}).getByLabel('Tipo').selectOption('CSV')
 await page.getByLabel('Arquivo',{exact:true}).setInputFiles({name:'clientes.csv',mimeType:'text/csv',buffer:Buffer.from('codigo;cliente\n00123;Lua\n00456;=SOMA(1)\n')})
 await click('Processar cópia')
 await page.getByText(/células iniciadas por = \+ - @ foram prefixadas/).waitFor()
 await page.getByText('Zeros à esquerda preservados como texto').waitFor()
 // Arquivo de ~100 KB: passa do limite geral de 8 KB e cabe no limite de 200 KB da biblioteca.
 const big='codigo;cliente\n'+Array.from({length:4000},(_,i)=>String(i).padStart(6,'0')+';Pessoa ficticia '+i).join('\n')
 assert.ok(big.length>90000&&big.length<200000)
 await page.getByLabel('Arquivo',{exact:true}).setInputFiles({name:'grande.csv',mimeType:'text/csv',buffer:Buffer.from(big)})
 await click('Processar cópia')
 await page.getByRole('heading',{name:/4001 linhas|4000 linhas/}).waitFor()
 await page.getByRole('button',{name:'Página de divulgação',exact:true}).click()
 for(const [l,v] of [['Identificador','horta-ficticia'],['Subtítulo','Mudas revisadas a cada quarenta dias'],['Descrição (metadados)','Página de teste'],['Contato','Atendimento']])await page.getByLabel(l,{exact:true}).fill(v)
 await page.locator('input[name=title]').fill('Horta Fictícia')
 await click('Gerar nova versão')
 const frame=page.getByTitle('Prévia isolada da landing page')
 await frame.waitFor()
 assert.equal(await frame.getAttribute('sandbox'),'')
 await page.frameLocator('iframe[title="Prévia isolada da landing page"]').getByRole('heading',{name:'Horta Fictícia'}).waitFor()
 for(const [width,height] of [[390,850],[850,390],[800,850],[1280,850]]){
   await page.setViewportSize({width,height})
   await frame.evaluate(el=>el.scrollIntoView({block:'center'}))
   await page.screenshot({path:`.local/tmp/biblioteca83-${width}x${height}.png`})
   assert.ok(await sobra(page)<=0)
 }
 const [zip]=await Promise.all([page.waitForEvent('download'),click('Exportar ZIP')])
 assert.match(zip.suggestedFilename(),/horta-ficticia\.zip/)
 // Leitura automática: quem processou não aprova; outra pessoa abre o registro, corrige e aprova.
 const papel=await browser.newPage();await papel.setContent('<body style="font:64px Arial;margin:60px;background:#fff">Nota ficticia 42</body>')
 const foto=await papel.screenshot();await papel.close()
 await page.setViewportSize({width:1280,height:850})
 await page.getByRole('button',{name:'PDF e imagens',exact:true}).click()
 await page.getByRole('form',{name:'Processar cópia'}).getByLabel('Tipo').selectOption('PNG')
 await page.getByLabel('Arquivo',{exact:true}).setInputFiles({name:'nota42.png',mimeType:'image/png',buffer:foto})
 await click('Processar cópia')
 await page.getByText('Quem processou não aprova.').waitFor({timeout:60000})
 await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption('Davi')
 await abrir(page,'Biblioteca de arquivos')
 await page.getByRole('button',{name:'Conferir leitura',exact:true}).first().click()
 await page.getByLabel('Texto para revisão humana').fill('Nota fictícia 42')
 await click('Aprovar como outra pessoa')
 await page.getByRole('button',{name:'Ver leitura',exact:true}).first().waitFor()
 assert.deepEqual(errors,[]);assert.deepEqual(outside,[])
 console.log('CSV protegido, landing com prévia isolada sem tráfego externo e ZIP baixado em 390, 850x390, 800 e 1280')
}finally{await browser.close()}
