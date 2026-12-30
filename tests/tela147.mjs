// Casca, coleção única, painel de detalhe, pastas de arquivos e números do começo do dia, na simulação.
// Uso: . ./engine.sh; node tests/tela147.mjs [parte]
import {acessivel,origin,sobra,start,vai} from './ui.mjs'
const so=process.argv[2],{browser,ctx,page,done,assert}=await start(),b=(n,o=page)=>o.getByRole('button',{name:n,exact:true}),ficha=page.locator('.registro'),linhas=page.locator('.lista-padrao [data-id]')
const entra=async quem=>{await page.goto(origin);const troca=page.waitForResponse(r=>r.url().includes('/api/session/')&&!r.url().endsWith('/mode'));await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption(quem);await troca;await page.waitForSelector('#rolagem');await page.waitForTimeout(400)}
const pronta=async()=>{await linhas.first().waitFor();await page.locator('.lista-padrao[aria-busy=true]').waitFor({state:'detached'})},foco=()=>page.evaluate(()=>document.activeElement.textContent),caminho=()=>{const u=new URL(page.url());return u.pathname+u.search}
const api=(rota,corpo)=>page.evaluate(async([r,c])=>{const eu=await (await fetch('/api/account/eu',{method:'POST',headers:{'content-type':'application/json','X-Lab':'1'},body:'{}'})).json(),s=eu.session,x=await fetch('/api/'+r.replace('*',s.project),{method:'POST',headers:{'content-type':'application/json','X-Lab':'1','X-CSRF':s.csrf},body:JSON.stringify(c)});return {status:x.status,...await x.json()}},[rota,corpo])
const partes={
 async casca(){
  await entra('Ana');await vai(page,'/cadastros/estrutura');await pronta();const menu=page.getByRole('navigation',{name:'Menu principal'}),meus=page.getByRole('navigation',{name:'Favoritos e recentes'})
  await b('Guardar nos favoritos: Fábrica, escritórios e setores').click();await meus.getByRole('link',{name:'Fábrica, escritórios e setores'}).waitFor();await vai(page,'/trabalho/demandas');await pronta();await meus.getByRole('link',{name:'Fábrica, escritórios e setores'}).click();await page.getByRole('heading',{level:1,name:'Fábrica, escritórios e setores'}).waitFor()
  await b('Abertos há pouco',meus).click();await meus.getByRole('link',{name:'Demandas'}).waitFor();await page.reload();await meus.getByRole('link',{name:'Demandas'}).waitFor()
  // Outra pessoa não herda os favoritos desta.
  await entra('Rui');assert.equal(await meus.getByRole('link',{name:'Fábrica, escritórios e setores'}).count(),0);await entra('Ana');await meus.getByRole('link',{name:'Fábrica, escritórios e setores'}).waitFor()
  const modo=()=>page.evaluate(()=>document.documentElement.dataset.modo),antes=await modo();await page.locator('.troca-tema').click();assert.notEqual(await modo(),antes);await page.locator('.troca-tema').click();assert.equal(await modo(),antes)
  await b('Recolher o menu').click();assert.ok((await menu.boundingBox()).width<90);assert.equal(await meus.count(),0);assert.deepEqual(await acessivel(page),[]);await b('Mostrar os nomes do menu').click()
  // Atalhos: a lista abre com ?, e a opção de desligar vale na hora.
  await vai(page,'/cadastros/estrutura');await pronta();await page.keyboard.press('?');const j=page.getByRole('dialog',{name:'Atalhos de teclado'});await j.waitFor();assert.deepEqual(await acessivel(page),[]);await page.keyboard.press('Escape');await j.waitFor({state:'detached'})
  await page.keyboard.press('/');assert.equal(await page.evaluate(()=>document.activeElement.id),'busca-telas');await page.keyboard.type('ng?');assert.equal(await page.locator('.grade').count(),0);await page.keyboard.press('Escape');await page.evaluate(()=>document.activeElement.blur())
  await page.keyboard.press('g');await page.locator('.grade').waitFor();await page.keyboard.press('g');await page.locator('.tabela').waitFor();await page.keyboard.press('n');await page.getByRole('heading',{name:'Novo lugar'}).waitFor();assert.ok(caminho().endsWith('/novo'));await page.goBack()
  await page.keyboard.press('?');await j.getByLabel('Usar atalhos de uma tecla só').uncheck();await b('Fechar',j).click();await page.keyboard.press('g');await page.waitForTimeout(150);assert.equal(await page.locator('.grade').count(),0);await b('Conta de Ana').click();await b('Atalhos de teclado').click();await j.getByLabel('Usar atalhos de uma tecla só').check();await b('Fechar',j).click()
  // Uma ação principal à vista e as demais no menu.
  assert.deepEqual(await page.locator('#acoes-tela .principal').allTextContents(),['Novo lugar']);await b('Mais ações da tela').click();await page.getByRole('menuitem',{name:'Alocar demanda'}).waitFor();await page.keyboard.press('Escape')
 },
 async colecao(){
  await entra('Ana')
  for(const [url,nome] of [['/trabalho/demandas','demandas'],['/cadastros/agentes','agentes'],['/trabalho/arquivos','arquivos']]){
   await page.setViewportSize({width:1280,height:850});await vai(page,url);await pronta();const u0=caminho()
   // Só teclado: vai até uma linha do meio, abre, fecha com Esc e volta à mesma linha e altura.
   const n=await linhas.count(),k=Math.min(n-1,8),elo=linhas.nth(k).getByRole('link').first();await elo.focus();await elo.scrollIntoViewIfNeeded();const alto=await page.evaluate(()=>document.getElementById('rolagem').scrollTop),id=await linhas.nth(k).getAttribute('data-id'),texto=await elo.textContent()
   await page.keyboard.press('Enter');await ficha.locator('h2').first().waitFor();assert.ok(caminho().includes(encodeURIComponent(id)),caminho());await ficha.getByRole('region',{name:'Resumo'}).waitFor();await ficha.locator('.resumo-registro').getByRole('button',{name:'Copiar endereço'}).waitFor();assert.deepEqual(await acessivel(page),[],nome)
   const aberto=caminho();await page.reload();await ficha.locator('h2').first().waitFor();assert.equal(caminho(),aberto);const outra=await ctx.newPage();await outra.goto(origin+aberto);await outra.locator('.registro h2').first().waitFor();await outra.close()
   await pronta();await page.evaluate(()=>document.activeElement.blur());await page.keyboard.press('Escape');await ficha.waitFor({state:'detached'});assert.equal(await foco(),texto,nome+': o foco volta ao item')
   await linhas.nth(k).getByRole('link').first().scrollIntoViewIfNeeded();const y=await page.evaluate(()=>document.getElementById('rolagem').scrollTop);await linhas.nth(k).getByRole('link').first().click();await ficha.locator('h2').first().waitFor();await page.goBack();await ficha.waitFor({state:'detached'});assert.ok(Math.abs(await page.evaluate(()=>document.getElementById('rolagem').scrollTop)-y)<=2,nome+': altura da lista')
   // Celular: o registro ocupa a tela e voltar devolve a posição.
   await page.setViewportSize({width:390,height:850});await page.waitForTimeout(150);const m=linhas.nth(k).getByRole('link').first();await m.scrollIntoViewIfNeeded();const z=await page.evaluate(()=>document.getElementById('rolagem').scrollTop);await m.click();await ficha.locator('h2').first().waitFor();assert.equal(await linhas.first().isVisible(),false);assert.ok(await sobra(page)<=0);await b('Fechar registro').click();await ficha.waitFor({state:'detached'});assert.ok(Math.abs(await page.evaluate(()=>document.getElementById('rolagem').scrollTop)-z)<=2,nome+': altura no celular')
   assert.ok(alto>=0&&u0)
  }
  // Grade e lista: mesmo filtro, mesma página, mesmos escolhidos e nenhuma leitura nova.
  await page.setViewportSize({width:1280,height:850});await vai(page,'/trabalho/demandas?pagina=2&por=10&prioridade=Alta');await pronta();const ids=()=>linhas.evaluateAll(l=>l.map(e=>e.dataset.id)),A=await ids();assert.ok(A.length>1);await b('Escolher vários').click();for(const i of [0,1])await linhas.nth(i).getByRole('checkbox').check();await page.getByText('2 escolhidos').waitFor()
  let lidas=0;page.on('request',r=>{if(r.url().includes('/api/filas/')&&r.postData()?.includes('"lista"'))lidas++});const url=caminho();await b('Ver em grade').click();await page.locator('.grade').waitFor();assert.deepEqual(await ids(),A);assert.equal(await page.locator('.grade input:checked').count(),2);assert.equal(caminho(),url);assert.deepEqual(await acessivel(page),[]);for(const width of [390,800,1920]){await page.setViewportSize({width,height:850});assert.ok(await sobra(page)<=0,'grade em '+width);await page.screenshot({path:`.local/tmp/tela147-grade-${width}.png`})}await page.setViewportSize({width:1280,height:850})
  await b('Ver em lista').click();await page.locator('.tabela').waitFor();assert.deepEqual(await ids(),A);assert.equal(await page.locator('.tabela input:checked').count(),2);assert.equal(lidas,0,'trocar o modo não refaz a consulta')
  await b('Próxima').click();await page.getByText(/^21–/).waitFor();await page.getByText('2 escolhidos').waitFor();await b('Desmarcar').click();await b('Escolher vários').click();assert.equal(await page.locator('.escolhe').count(),0)
  await b('Ver em grade').click();await page.reload();await page.locator('.grade').waitFor();await page.getByLabel('Ordem').selectOption('-codigo');await page.waitForFunction(()=>location.search.includes('ordem=-codigo'));await b('Ver em lista').click()
 },
 async pastas(){
  for(const quem of ['Ana','Rui']){
   await entra(quem);const total=(await api('arquivos/*',{op:'lista',tamanho:10})).total;let vistas=0
   const desce=async pasta=>{const d=await api('arquivos/*',{op:'pastas',...(pasta?{pasta}:{})});assert.equal(d.status,200,JSON.stringify(d));for(const x of d.itens){const l=await api('arquivos/*',{op:'lista',tamanho:10,pasta:x.pasta});assert.equal(l.total,x.arquivos,x.pasta);vistas++;if(x.tipo!=='demanda'&&vistas<25)assert.equal((await desce(x.pasta)).arquivos,x.arquivos,x.pasta)}return d}
   assert.equal((await desce('')).arquivos,total,'a soma das pastas é o total');console.log(`  ${quem}: ${total} arquivos em ${vistas} pastas conferidas`)
  }
  for(const pasta of ['a/b/c/d','../x\u0000',{},'']){const r=await api('arquivos/*',{op:'lista',pasta});assert.ok(pasta===''?r.status===200:r.status===422,JSON.stringify([pasta,r.status]))}
  assert.equal((await api('arquivos/*',{op:'lista',pasta:'nao-existe'})).total,0);assert.equal((await api('arquivos/*',{op:'lista',ids:['x']})).total,0);assert.equal((await api('arquivos/*',{op:'lista',ids:'x'})).status,422)
  await entra('Ana');await vai(page,'/trabalho/arquivos?visao=pastas');const p=page.getByRole('region',{name:'Pastas'});await p.getByRole('listitem').first().waitFor();assert.deepEqual(await acessivel(page),[]);await page.screenshot({path:'.local/tmp/tela147-pastas.png'});await p.locator('ul a').first().click();await page.waitForFunction(()=>location.search.includes('pasta='));await pronta();assert.ok(await sobra(page)<=0);await page.goBack();await p.locator('ul a').first().waitFor()
  await vai(page,'/trabalho/arquivos');await pronta();const id=await linhas.first().getAttribute('data-id');await linhas.first().getByRole('link').click();await ficha.locator('h2').first().waitFor();await b('Guardar nos favoritos',ficha).click();await b('Fechar registro').click();for(const v of ['Favoritos','Abertos há pouco']){await page.getByRole('navigation',{name:'Visões'}).getByRole('link',{name:v}).click();await page.waitForFunction(i=>{const l=[...document.querySelectorAll('.lista-padrao[aria-busy=false] [data-id]')];return l.length===1&&l[0].dataset.id===i},id)}
  await page.getByRole('navigation',{name:'Visões'}).getByRole('link',{name:'Todos'}).click();await pronta();await b('Ver em grade').click();await page.locator('.grade .capa').first().waitFor();assert.ok(await sobra(page)<=0);await page.screenshot({path:'.local/tmp/tela147-arquivos-grade.png'});await b('Ver em lista').click()
 },
 async inicio(){
  for(const quem of ['Ana','Davi','Rui']){
   await entra(quem);const r=await api('filas/*',{op:'agora'}),n=page.getByRole('region',{name:'Agora'});if(r.status!==200){assert.equal(await n.count(),0);continue}
   await n.waitFor();const li=t=>n.getByRole('listitem').filter({has:page.getByRole('heading',{name:t})}),v=t=>li(t).locator('strong').textContent();assert.equal(await v('Equipes em execução'),String(r.equipes.total));assert.equal(await v('Falhas'),String(r.falhas.total));assert.equal(await li('Gasto do mês').count(),r.gasto?1:0)
   for(const s of await n.locator('small').allTextContents())assert.ok(s.length>20,'número sem origem');assert.deepEqual(await acessivel(page),[],quem);for(const width of [390,1280]){await page.setViewportSize({width,height:850});assert.ok(await sobra(page)<=0)}await page.screenshot({path:`.local/tmp/tela147-inicio-${quem}.png`,fullPage:true})
   console.log(`  ${quem}: equipes ${r.equipes.total}, falhas ${r.falhas.total} em ${r.falhas.tentativas}, gasto ${r.gasto?`${r.gasto.valor} de ${r.gasto.teto}`:'não mostrado'}`)
  }
 }
}
try{for(const [n,f] of Object.entries(partes))if(!so||so===n){await f();console.log('·',n)}await done('tela147')}
catch(e){await page.screenshot({path:'.local/tmp/tela147-erro.png'}).catch(()=>{});throw e}finally{await browser.close()}
