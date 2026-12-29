// Peças da interface: dois temas, coluna estreita, nome, teclado, foco, menu, dica, abas e árvore. Nada vem de fora.
import {acessivel,origin,sobra,start} from './ui.mjs'
const {browser,page,done,assert}=await start()
try{
 await page.goto(origin);await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption('Ana');await page.waitForSelector('#rolagem')
 const r=await page.goto(origin+'/sistema/pecas'),csp=r.headers()['content-security-policy'];assert.ok(csp&&!/https?:|\*/.test(csp),csp)
 const amostra=n=>page.getByRole('region',{name:n,exact:true}),NOMES=['Claro','Escuro','Claro estreita','Escuro estreita'];await amostra('Claro').waitFor()
 const faltam=await page.evaluate(()=>['botao','caixa','escolha','envio','selo','cartao','aviso','avatar','tabela','esqueleto','progresso','caminho','abas','linha-tempo','arvore'].filter(s=>document.querySelectorAll(`[data-amostra] [data-slot="${s}"]`).length<4));assert.deepEqual(faltam,[])
 // Contraste, nome, alvo e referências nos dois temas do portal; cada amostra guarda o próprio tema.
 for(const modo of ['claro','escuro'])for(const [width,height] of [[1280,850],[390,850]]){
  await page.evaluate(m=>{document.documentElement.dataset.modo=m},modo);await page.setViewportSize({width,height});await page.waitForTimeout(200)
  assert.deepEqual(await acessivel(page),[],`${modo} ${width}`);assert.ok(await sobra(page)<=0,`rolagem ${modo} ${width}`)
  const fundos=await page.evaluate(()=>['Claro','Escuro'].map(n=>getComputedStyle(document.querySelector(`[data-amostra="${n}"]`)).backgroundColor));assert.notEqual(fundos[0],fundos[1])
  await page.screenshot({path:`.local/tmp/tela146-${modo}-${width}.png`,fullPage:false})
 }
 await page.setViewportSize({width:1280,height:850})
 for(const n of NOMES){const a=amostra(n);await a.scrollIntoViewIfNeeded()
  // Nenhuma peça passa da coluna, nem na de 240 px.
  assert.deepEqual(await a.evaluate(e=>{const b=e.getBoundingClientRect();return [...e.querySelectorAll('[data-slot]')].filter(x=>!x.closest('table')&&x.getBoundingClientRect().right>b.right+1).map(x=>x.dataset.slot)}),[],n)
  // Tab passa por todos os controles e o foco aparece em cada um.
  await a.getByRole('button',{name:'Principal'}).focus();let vistos=0
  for(let i=0;i<60;i++){await page.keyboard.press('Tab');const f=await a.evaluate(e=>{const x=document.activeElement;if(!e.contains(x))return null;const s=getComputedStyle(x);return {q:(x.labels?.[0]?.textContent||x.textContent).slice(0,60)+' '+s.outline,ve:s.outlineStyle!=='none'&&parseFloat(s.outlineWidth)>=2}});if(!f)break;assert.ok(f.ve,'foco invisível '+f.q);vistos++}
  assert.ok(vistos>=18,n+' só '+vistos+' paradas de teclado')
  // Abas: setas, Home e End.
  const aba=x=>a.getByRole('tab',{name:x});await aba('Dados').focus();for(const [t,x] of [['ArrowRight','Vínculos'],['End','Testes'],['Home','Dados'],['ArrowLeft','Testes']]){await page.keyboard.press(t);assert.equal(await aba(x).getAttribute('aria-selected'),'true',t);assert.ok(await aba(x).evaluate(e=>e===document.activeElement))}
  // Menu: abre pelo teclado, anda, diz por que a ação está parada, fecha com Esc e devolve o foco.
  const m=a.getByRole('button',{name:'Mais ações de '+n});await m.focus();await page.keyboard.press('Enter');const menu=page.getByRole('menu');await menu.waitFor()
  assert.ok((await menu.innerText()).includes('Falta permissão.'));await page.waitForFunction(()=>document.activeElement.closest('[role=menu]'));await page.keyboard.press('ArrowDown');await page.waitForFunction(()=>document.activeElement.getAttribute('role')==='menuitem')
  if(n==='Claro')assert.deepEqual(await page.evaluate(()=>[...document.querySelectorAll('[role=menuitem]')].filter(e=>e.getBoundingClientRect().height<44).length),0)
  await page.keyboard.press('Escape');await menu.waitFor({state:'detached'});assert.ok(await m.evaluate(e=>e===document.activeElement),'foco volta ao botão do menu')
  // Dica: aparece com foco, fecha com Esc e o texto está na descrição do botão.
  const d=a.getByRole('button',{name:'Com dica'});await d.focus();await page.getByRole('tooltip').waitFor();assert.ok(await d.getAttribute('aria-description'));await page.keyboard.press('Escape');await page.getByRole('tooltip').waitFor({state:'detached'})
  await page.evaluate(()=>document.activeElement.blur())
  const g=a.getByRole('button',{name:'Fechar Fábrica Aurora'});await g.click();await a.getByRole('button',{name:'Abrir Fábrica Aurora'}).waitFor();assert.equal(await a.getByText('Setor de Qualidade').count(),0)
 }
 // Arquivo e escolha com busca pelo teclado.
 const a=amostra('Claro');await a.getByLabel('Envio de arquivo').setInputFiles({name:'nota.txt',mimeType:'text/plain',buffer:Buffer.from('oi')});await a.getByText('nota.txt').first().waitFor()
 const c=a.getByRole('combobox',{name:'Escolha com busca'});await c.fill('Ola');await page.keyboard.press('ArrowDown');await page.keyboard.press('Enter');assert.equal(await a.getByLabel('Escolha com busca').inputValue(),'Olavo Pires')
 await done('tela146')
}finally{await browser.close()}
