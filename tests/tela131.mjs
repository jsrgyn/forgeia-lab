// Todas as telas e abas do registro, na simulação (base cheia) ou em instância descartável vazia em que tests/tela123.mjs já rodou.
// Em cada uma: cinco larguras, teclado, claro e escuro, ajuda em cinco partes e nenhum JSON solto, alerta ou diálogo do navegador.
// Uso: . ./engine.sh; node tests/tela131.mjs [instância] [filtro]
import assert from 'node:assert/strict'
import {spawn} from 'node:child_process'
import {readFileSync} from 'node:fs'
import {acessivel,sobra,start,vai} from './ui.mjs'
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
const nome=process.argv[2]&&process.argv[2]!=='-'?process.argv[2]:'',filtro=new RegExp(process.argv[3]||''),registro=JSON.parse(readFileSync('apps/web/telas.json','utf8')),textos=JSON.parse(readFileSync('apps/web/conteudo/introducoes.json','utf8'))
const todas=registro.telas.filter(t=>nome?!t.simulacao:true).flatMap(t=>t.partes.map((p,i)=>({t,n:p.modulo||p.pagina,p,url:`/${t.categoria}/${t.chave}`+(i?'?aba='+p.chave:'')}))),lista=todas.filter(x=>filtro.test(x.n))
// 1 · Texto de ajuda para toda tela, com as cinco partes, sem jargão interno.
assert.deepEqual(todas.filter(x=>!textos[x.n]).map(x=>x.n),[]);const curta=s=>typeof s==='string'&&s.length>5&&s.length<=170
for(const [k,v] of Object.entries(textos)){assert.ok([v.o_que,v.para_que,v.quando,...v.como].every(curta)&&v.como.length>1&&Object.keys(v.exemplo).length,'ajuda de '+k);assert.ok(!/\betapa \d|\.(py|jsx)\b|docs\//.test(JSON.stringify(v)),'jargão em '+k)}
let browser,page,bridge,erros=[]
if(nome){
 const origin='https://127.0.0.1:'+readFileSync(`.local/share/33/instancias/${nome}/porta`,'utf8').trim()
 bridge=spawn('sh',['instancia','portal',nome],{stdio:'ignore',detached:true});browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
 page=await (await browser.newContext({ignoreHTTPSErrors:true,viewport:{width:1280,height:850}})).newPage();page.setDefaultTimeout(12000)
 page.on('pageerror',e=>erros.push(e.message));page.on('dialog',d=>{erros.push('diálogo do navegador');d.dismiss()})
 for(let i=0;;i++)try{await page.goto(origin);break}catch(e){if(i>30)throw e;await page.waitForTimeout(400)}
 await page.getByLabel('Login ou e-mail').fill('marta@example.invalid');await page.getByLabel('Senha',{exact:true}).fill('Barco azul no cais');await page.getByLabel('Senha',{exact:true}).press('Enter')
}else{const s=await start();({browser,page}=s);page.on('pageerror',e=>erros.push(e.message));page.on('dialog',()=>erros.push('diálogo do navegador'));await s.open('Ana','Bancos de dados')}
const ruins=[],negadas=[];page.on('request',r=>{if(!/^(https?:\/\/127\.0\.0\.1:|blob:|data:)/.test(r.url()))erros.push('saída para '+r.url())})
try{
 await page.waitForFunction(()=>document.querySelector('#rolagem')).catch(async e=>{await page.screenshot({path:'.local/tmp/tela131-erro.png'});throw e});let feitas=0
 const passa=async lista=>{for(const {t,n,url} of lista){
  const nota=m=>ruins.push(n+': '+m)
  try{
   await page.setViewportSize({width:1280,height:850});await vai(page,url);await page.getByRole('heading',{level:1,name:t.nome,exact:true}).waitFor()
   await page.waitForFunction(()=>{const r=document.querySelector('#rolagem'),m=r.querySelector(':scope > .modulo');return !r.querySelector('[role=status]:not(:empty)')?.textContent.includes('Carregando')&&(!m||m.dataset.pronto==='true')&&!r.querySelector('.colecao[aria-busy=true]')})
   // Tela de outra função mostra o que falta e quem pode conceder. Na simulação elas são vistas depois, com a pessoa certa.
   if(await page.getByRole('heading',{name:'Você não tem acesso a esta tela'}).count()){assert.ok((await page.locator('#rolagem').innerText()).includes('Quem pode conceder'));negadas.push(n);if(await sobra(page)>0)nota('rolagem na recusa');continue}
   const intro=page.locator('details.introducao');await intro.waitFor();if(!await intro.evaluate(e=>e.open))await intro.locator('summary').click()
   assert.deepEqual(await intro.locator('h2').allTextContents(),['O que é','Para que serve','Quando usar','Como configurar','Exemplo preenchido'],'ajuda')
   // Só o que está à vista: o conteúdo técnico fica fechado em Detalhes técnicos.
   const texto=await page.locator('#rolagem').innerText(),solto=texto.match(/.{0,40}(\[object Object\]|\bundefined\b|\bNaN\b|\{"[a-z]|\[\{).{0,40}/);if(solto)nota('conteúdo cru: '+solto[0])
   // As peças mostram um erro de exemplo; a cópia avisa quando está atrasada. Falhas recentes é aviso verdadeiro da base de ensaio, onde as provas provocam falhas.
   for(const a of await page.locator('#rolagem [role=alert]').allInnerTexts())if(a.trim()&&!a.trim().startsWith('Falhas recentes')&&!['Peças da interface','Recuperação'].includes(n))nota('alerta: '+a.slice(0,120))
   if(texto.replace(await intro.innerText(),'').trim().length<15)nota('tela em branco')
   for(const [modo,w,h] of [['escuro',390,850],['escuro',850,390],['claro',800,850],['claro',1920,1080],['claro',1280,850]]){
    await page.evaluate(m=>{document.documentElement.dataset.modo=m},modo);await page.setViewportSize({width:w,height:h});const x=await sobra(page);if(x>0)nota(`rolagem de ${x}px em ${w}`)
    if(w===390||w===1280)for(const r of await acessivel(page))nota(`${modo} ${w}: ${r}`)}
   // Teclado: do título, Tab entra na tela e o foco aparece.
   await page.locator('h1').first().evaluate(e=>{e.tabIndex=-1;e.focus()})
   const focos=[];for(let i=0;i<4;i++){await page.keyboard.press('Tab');focos.push(await page.evaluate(()=>{const e=document.activeElement,s=getComputedStyle(e);return {quem:e.outerHTML.slice(0,90),ve:e===document.body||s.outlineStyle!=='none'||s.boxShadow!=='none'||!!e.closest('label,.campo')}}))}
   if(new Set(focos.map(f=>f.quem)).size<2)nota('Tab não anda');for(const f of focos)if(!f.ve)nota('foco invisível '+f.quem)
   if(await page.locator('#rolagem [tabindex]:not([tabindex="0"]):not([tabindex="-1"])').count())nota('ordem de foco forçada')
   feitas++
  }catch(e){nota('FALHA '+e.message.split('\n').slice(0,3).join(' ').slice(0,260))}
 }}
 await passa(lista)
 // As telas de outra função, com quem responde por ela.
 if(!nome)for(const quem of ['Davi','Rui','Lia']){const l=negadas.splice(0);if(!l.length)break;await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption(quem);await page.waitForTimeout(800);await passa(lista.filter(x=>l.includes(x.n)))}
 if(!nome)assert.deepEqual(negadas,[])
 if(negadas.length)console.log('  de outra função, com o motivo na tela: '+negadas.join(', '))
 for(const r of [...new Set([...ruins,...erros])])console.log('  '+r)
 assert.equal(ruins.length+erros.length,0);console.log(`tela131 OK · ${feitas} telas e abas ${nome?'em base vazia':'em base cheia'}, cinco larguras, dois temas e teclado`)
}finally{await browser.close();if(bridge)try{process.kill(-bridge.pid)}catch{}}
