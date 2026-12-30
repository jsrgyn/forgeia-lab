// Dispositivos por emulação: celular só por toque e só por teclado, relógio, tablet, TV e zoom de 200%. Uso: . ./engine.sh; node tests/tela148.mjs [parte]
import assert from 'node:assert/strict'
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import {acessivel,origin,sobra,vai} from './ui.mjs'
import {confere,mede} from './leitura148.mjs'
const so=process.argv[2],browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'}),erros=[],foto=(p,n)=>p.screenshot({path:`.local/tmp/tela148-${n}.png`})
async function aparelho(o,quem='Ana'){
 const ctx=await browser.newContext({viewport:{width:o.w,height:o.h},hasTouch:!!o.toque,isMobile:!!o.toque,deviceScaleFactor:1}),page=await ctx.newPage();page.setDefaultTimeout(12000);page.on('pageerror',e=>erros.push(e.message))
 await page.goto(origin);await page.setViewportSize({width:1280,height:850});await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption(quem);await page.waitForSelector('#rolagem');await page.waitForTimeout(400);await page.setViewportSize({width:o.w,height:o.h});return page
}
const api=(page,rota,corpo)=>page.evaluate(async([r,c])=>{const h={'content-type':'application/json','X-Lab':'1'},s=(await (await fetch('/api/account/eu',{method:'POST',headers:h,body:'{}'})).json()).session,x=await fetch('/api/'+r.replace('*',s.project),{method:'POST',headers:{...h,'X-CSRF':s.csrf},body:JSON.stringify(c)});return {status:x.status,...await x.json()}},[rota,corpo])
// Quem tem o que decidir agora, e a primeira pendência com botão de decisão.
async function pendencia(page){
 for(const quem of ['Ana','Lia','Rui','Davi']){await page.setViewportSize({width:1280,height:850});await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption(quem);await page.waitForTimeout(600)
  const l=await api(page,'atividades/*',{op:'lista',visao:'decidir',tamanho:10});for(const x of l.itens||[]){const d=await api(page,'atividades/*',{op:'ver',id:x.id}),m=d.decisoes?.find(m=>!m.perigo&&m.texto&&!m.opcoes);if(m)return {quem,id:x.id,titulo:x.titulo,codigo:x.codigo,nome:m.nome,versao:d.versao}}}
 throw Error('nenhuma pendência na simulação')
}
const CAMPOS=[['Problema','Teste de celular '+Date.now().toString(36)],['Objetivo','Conferir o celular'],['Quem usa','Atendimento'],['Passo a passo','Abrir e criar'],['Regras','Nenhuma nova'],['Referências','C148'],['Motivo','Teste'],['Evidência','Roteiro 148']]
// Só teclado: Tab até o controle com este nome. O mouse não é usado.
const nomeFoco=()=>{const e=document.activeElement;return (e.getAttribute('aria-label')||[...(e.labels||[])].map(l=>(l.querySelector('.nome')||l).textContent).join(' ')||e.textContent||'').trim()}
async function ate(page,nome,max=160){for(let i=0;i<max;i++){const n=await page.evaluate(nomeFoco);if(typeof nome==='string'?n===nome||n.startsWith(nome+' '):nome.test(n)){assert.ok(await page.evaluate(()=>{const e=document.activeElement,s=getComputedStyle(e),b=e.getBoundingClientRect();return s.outlineStyle!=='none'&&b.bottom>0&&b.top<innerHeight}),'foco escondido em '+n);return}await page.keyboard.press('Tab')}throw Error('Tab não chega a '+nome)}
async function tarefas(page,modo){
 const toque=modo==='toque',b=n=>page.getByRole('button',{name:n,exact:true}).first(),usa=async n=>{if(toque)await b(n).tap();else{await ate(page,n);await page.keyboard.press('Enter')}},ficha=page.locator('.registro')
 // 1 · Criar uma demanda.
 await vai(page,'/trabalho/demandas');await b('Nova demanda').waitFor()
 const alto=await b('Nova demanda').evaluate(e=>e.getBoundingClientRect().bottom);if(toque)assert.ok(alto>850*.8,'ação principal longe do polegar: '+alto);await foto(page,modo+'-demandas')
 await usa('Nova demanda');await page.getByLabel('Problema',{exact:true}).waitFor()
 // O formulário vem em passos: quando o próximo campo não está à vista, segue adiante.
 const responsavel=async()=>{const resp=page.getByLabel('Responsável',{exact:true}).first();if(toque){await resp.evaluate(e=>e.scrollIntoView({block:'center'}));await resp.tap()}else await ate(page,'Responsável');await page.keyboard.insertText('Lia');const op=ficha.locator('[role=option]').filter({hasText:'Lia'}).first();await op.waitFor()
  if(toque)await op.tap();else{if(!await resp.getAttribute('aria-activedescendant'))await page.keyboard.press('ArrowDown');await page.keyboard.press('Enter')}}
 for(const [k,v] of CAMPOS){const c=page.getByLabel(k,{exact:true}).first();if(!await c.isVisible()){await usa('Continuar');await c.waitFor()}if(toque){await c.evaluate(e=>e.scrollIntoView({block:'center'}));await c.tap()}else await ate(page,k);await page.keyboard.insertText(v);if(k==='Quem usa')await responsavel()}
 await usa('Continuar');await page.getByText('Confira antes de enviar').waitFor()
 await foto(page,modo+'-criar');const envia=await page.locator('.registro form button.principal').last().textContent();await usa(envia.trim());await ficha.getByRole('heading',{level:2}).filter({hasText:/D\d+/}).waitFor();console.log(`  ${modo}: demanda criada · ${(await ficha.locator('h2').first().textContent()).slice(0,60)}`)
 // 2 · Decidir uma pendência.
 const p=await pendencia(page);await page.setViewportSize({width:390,height:850});await vai(page,'/trabalho/atividades');await page.locator('.lista-padrao [data-id]').first().waitFor()
 const elo=page.locator(`.lista-padrao [data-id="${p.id}"] a`).first();if(!await elo.count()){await vai(page,'/trabalho/atividades?busca='+encodeURIComponent(p.codigo));await elo.waitFor()}
 if(toque)await elo.tap();else{await ate(page,(await elo.textContent()).trim(),400);await page.keyboard.press('Enter')}
 await b(p.nome).waitFor();assert.ok(await ficha.evaluate(e=>e.getBoundingClientRect().width>=innerWidth-2),'o registro ocupa a tela');await foto(page,modo+'-pendencia');await usa(p.nome);const t=ficha.locator('form textarea').first();await t.waitFor();if(toque)await t.tap();else for(let i=0;i<20&&!await t.evaluate(e=>e===document.activeElement);i++)await page.keyboard.press('Tab');await page.keyboard.insertText('Conferido no celular');await usa('Confirmar · '+p.nome);await ficha.locator('form').waitFor({state:'detached'})
 const d=await api(page,'atividades/*',{op:'ver',id:p.id});assert.ok(d.versao!==p.versao||!d.decisoes?.some(m=>m.nome===p.nome),'a decisão foi gravada');console.log(`  ${modo}: ${p.quem} decidiu “${p.nome}”`)
 // 3 · Abrir um arquivo.
 await vai(page,'/trabalho/arquivos');const a=page.locator('.lista-padrao [data-id] a').first();await a.waitFor();const nome=(await a.textContent()).trim();if(toque)await a.tap();else{await ate(page,nome,200);await page.keyboard.press('Enter')}await ficha.locator('h2').first().waitFor();assert.ok(await sobra(page)<=0);await foto(page,modo+'-arquivo');await usa('Fechar registro');await a.waitFor()
}
const partes={
 async toque(){const p=await aparelho({w:390,h:850,toque:true},'Lia');await tarefas(p,'toque')
  // Tudo o que se toca tem 44 px de altura, fora ligação no meio de texto.
  for(const u of ['/','/trabalho/demandas','/trabalho/arquivos','/trabalho/atividades','/cadastros/agentes','/sistema/pecas']){await vai(p,u);await p.waitForTimeout(900);assert.deepEqual(await p.evaluate(()=>[...document.querySelectorAll('button:not(.ligacao),.botao,select,summary,input:not([type=checkbox],[type=radio],[type=hidden],[type=file],[type=range]),.menu a,.partes a')].filter(e=>e.getClientRects().length&&!e.closest('[data-amostra]')&&e.getBoundingClientRect().height>1&&e.getBoundingClientRect().height<43.5).map(e=>e.outerHTML.slice(0,90)).slice(0,5)),[],u)}
  await p.getByRole('button',{name:'Abrir menu'}).tap();await p.getByRole('dialog',{name:'Menu'}).waitFor();await foto(p,'gaveta')},
 async teclado(){await tarefas(await aparelho({w:390,h:850},'Lia'),'teclado')},
 async relogio(){
  const p=await aparelho({w:1280,h:850}),x=await pendencia(p);await p.setViewportSize({width:200,height:240});await p.reload();const r=p.locator('.relogio');await r.waitFor();assert.equal(await p.locator('.casca,form,.menu').count(),0,'nada de menu nem cadastro')
  await vai(p,'/cadastros/usuarios');await r.getByRole('heading',{level:1,name:/^Pendência 1 de \d+$/}).waitFor();await r.getByRole('link',{name:'Abrir',exact:true}).waitFor();assert.equal(await r.locator('article').count(),1);assert.ok(await r.locator('.selo').innerText());assert.deepEqual(await acessivel(p),[]);assert.deepEqual(await mede(p),[]);await foto(p,'relogio')
  if(await r.getByRole('button',{name:'Próxima'}).count()){await r.getByRole('button',{name:'Próxima'}).click();await r.getByRole('heading',{name:/^Pendência 2 /}).waitFor()}
  await r.getByRole('link',{name:'Abrir',exact:true}).click();await p.locator('.registro h2').first().waitFor();assert.deepEqual(await mede(p),[]);assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));await foto(p,'relogio-aberta');await r.getByRole('link',{name:'Voltar às pendências'}).click();await r.getByRole('button',{name:'Abrir a tela completa'}).click();await p.locator('.casca').waitFor();console.log(`  relógio: pendências de ${x.quem}, uma por vez`)
 },
 async tablet(){
  const p=await aparelho({w:800,h:1100,toque:true});await vai(p,'/trabalho/demandas');const l=p.locator('.lista-padrao [data-id]');await l.first().waitFor();assert.equal(await p.locator('.casca').getAttribute('data-menu'),'estreito');assert.ok((await p.locator('.lateral').boundingBox()).width<=66);await l.nth(1).getByRole('link').first().tap();await p.locator('.registro h2').first().waitFor();assert.ok(await l.first().isVisible(),'lista e registro lado a lado');assert.ok(await sobra(p)<=0);assert.deepEqual(await mede(p),[]);await foto(p,'tablet')
  await p.getByRole('button',{name:'Abrir menu'}).tap();const g=p.getByRole('dialog',{name:'Menu'});await g.waitFor();await g.getByRole('link',{name:'Início',exact:true}).tap();await g.waitFor({state:'detached'})
 },
 async tv(){
  for(const [w,h] of [[1920,1080],[3840,2160]]){const p=await aparelho({w,h});await p.goto(origin+'/?tv');await p.locator('.tv').waitFor();await p.getByText(/^Agentes \d+/).or(p.getByText('Totais indisponíveis')).first().waitFor();await p.waitForTimeout(300)
   // A 3 m, numa TV de 43 polegadas (535 mm de altura): 16 minutos de arco pedem maiúscula de 14 mm.
   const menor=await p.evaluate(()=>{let m=1e9;const t=document.createTreeWalker(document.querySelector('.tv'),NodeFilter.SHOW_TEXT);while(t.nextNode())if(t.currentNode.data.trim()&&t.currentNode.parentElement.getClientRects().length)m=Math.min(m,parseFloat(getComputedStyle(t.currentNode.parentElement).fontSize));return m}),mm=menor*.72*535/h;assert.ok(mm>=13.9,`letra de ${menor}px dá ${mm.toFixed(1)} mm`)
   const texto=await p.locator('.tv').innerText();for(const n of ['Ana','Lia','Rui','Davi','@'])assert.ok(!texto.includes(n),'dado pessoal na TV: '+n)
   assert.deepEqual(await mede(p),[]);assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));const quem=()=>p.evaluate(()=>document.activeElement.textContent),A=await quem();await p.keyboard.press('ArrowRight');assert.notEqual(await quem(),A);assert.ok(await p.evaluate(()=>parseFloat(getComputedStyle(document.activeElement).outlineWidth)>=5),'foco visível de longe');await foto(p,'tv-'+w);console.log(`  TV ${w}: menor letra ${menor.toFixed(0)} px, maiúscula de ${mm.toFixed(1)} mm a 3 m`)
   await vai(p,'/trabalho/demandas').catch(()=>{});await p.goto(origin+'/trabalho/demandas');await p.locator('.lista-padrao [data-id]').first().waitFor();assert.ok(await p.evaluate(()=>parseFloat(getComputedStyle(document.documentElement).fontSize))>=(w>1920?26:16));await foto(p,'grande-'+w)}
 },
 async zoom(){
  // Zoom de 200% divide a janela por dois; a letra em 200% do navegador muda a base de tudo.
  const p=await aparelho({w:640,h:425}),ruins=[],nota=(w,m)=>ruins.push(w+' '+m);
  for(const u of ['/','/trabalho/demandas','/trabalho/arquivos','/trabalho/atividades','/cadastros/agentes','/cadastros/usuarios','/processos/modelos','/conhecimento/bases','/cadastros/estrutura','/inicio/painel']){await p.setViewportSize({width:1280,height:850});await vai(p,u);await p.waitForTimeout(700);await confere(p,{larguras:[[640,425]],nota:(w,m)=>nota(u+' zoom',m),longo:false});await p.setViewportSize({width:1280,height:850});await p.evaluate(()=>{document.documentElement.style.fontSize='200%'});await confere(p,{larguras:[[1280,850]],nota:(w,m)=>nota(u+' letra',m),longo:false});if(u==='/trabalho/demandas')await foto(p,'letra-200');await p.evaluate(()=>{document.documentElement.style.fontSize=''})}
  assert.deepEqual(ruins,[])
 }
}
try{for(const [n,f] of Object.entries(partes))if(!so||so===n){await f();console.log('·',n)}assert.deepEqual(erros,[]);console.log('tela148 OK')}
catch(e){for(const c of browser.contexts())for(const p of c.pages())await foto(p,'erro-'+(so||'tudo')).catch(()=>{});throw e}finally{await browser.close()}
