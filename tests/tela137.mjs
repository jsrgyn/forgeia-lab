// Minhas atividades pela tela, em instância descartável: cada decisão por pessoas de alcances diferentes, conflito entre duas pessoas, lote, avisos, quadro, prazo, contagem no menu e cinco tamanhos.
// Uso: . ./engine.sh; node tests/tela137.mjs <instância>. A fábrica do teste nasce pelo mesmo preparo de atividades137.py.
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {execFileSync,spawn} from 'node:child_process'
import {readFileSync} from 'node:fs'
import {acessivel,sobra} from './ui.mjs'
const name=process.argv[2],box='forgeia121-'+name,origin='https://127.0.0.1:'+readFileSync(`.local/share/33/instancias/${name}/porta`,'utf8').trim()
const docker=(a,input)=>execFileSync('docker',a,{encoding:'utf8',timeout:120000,input}).trim()
assert.equal(docker(['inspect',box+'-api-1','--format','{{index .Config.Labels "forgeia.instancia"}}']),name,'não é instância descartável')
const sql=q=>docker(['exec',box+'-db-1','psql','-XAtq','-U','postgres','-d','lab','-c',q])
if(sql('select count(*) from people where owner')==='0')sql("insert into people(person,name,login,owner) values('Pdonoinstancia','Marta Reis','marta',true)")
const dono=sql('select person from people where owner')
const seed=readFileSync('tests/atividades137.py','utf8').split("INSIDE=r'''")[1].split('# 1 ·')[0]+`
for n in ('D01','D02','D03','D06','D07','D08'):demand(n,prioridade='Baixa');do('Íris','demanda-'+n,'avancar')
demand('D04',regras='');run('D04','Analista',1);j4=until('D04','aguardando')['id'];demand('D05');demand('D09','Compras');demand('D10')
def held(c):
    x=jobs.manage(c,A,P['Íris'],jobs.Order(code='D10',version=1,action='solicitar',specialty='Analista'))['jobs'][0];c.execute("UPDATE jobs SET available=now()+interval '1 hour' WHERE id=%s",(x['id'],));return x['id']
j10=tx(held,A,P['Íris'])
def avisos():
    access._reads.set(True)
    try:tx(lambda c:T.avisa(c,A),A,OWNER)
    finally:access._reads.set(False)
avisos()
print('JSON'+json.dumps(dict(cookie=catalog.cookie_name,j4=j4,j10=j10,s={w:v[0] for w,v in J.items()}),ensure_ascii=False))
`
// As sessões ficam só na memória deste processo.
const D=JSON.parse(docker(['exec','-i','-e','O='+dono,box+'-api-1','python','-B','-'],seed).split('\n').find(l=>l.startsWith('JSON')).slice(4));console.log('Preparo: OK')
const bridge=spawn('sh',['instancia','portal',name],{stdio:'ignore',detached:true}),browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'}),errors=[]
const SIZES=[[390,850],[850,390],[800,850],[1920,1080],[1280,850]]
async function pessoa(w){
 const ctx=await browser.newContext({ignoreHTTPSErrors:true,viewport:{width:1280,height:850}});await ctx.addCookies([{name:D.cookie,value:D.s[w],domain:'127.0.0.1',path:'/api',secure:true,httpOnly:true,sameSite:'Strict'}])
 const page=await ctx.newPage();page.setDefaultTimeout(12000);page.on('pageerror',e=>errors.push(w+': '+e.message));page.on('dialog',d=>{errors.push('diálogo do navegador');d.dismiss()});page.on('response',r=>{if(r.status()>=500)errors.push(r.status()+' '+r.url())})
 const press=(n,o=page)=>o.getByRole('button',{name:n,exact:true}).first().click(),ficha=page.locator('.registro')
 const o={w,page,press,ficha,janela:page.getByRole('dialog'),
  async vai(q=''){for(let i=0;;i++)try{await page.goto(origin+'/trabalho/atividades'+q);break}catch(e){if(i>30)throw e;await page.waitForTimeout(400)}await page.locator('.contagem').or(page.locator('.registro')).first().waitFor()},
  async abre(id){await o.vai('/'+id);await ficha.locator('h2').first().waitFor()},
  botoes:()=>ficha.locator('.registro-topo .acoes button').allTextContents(),
  selo:t=>ficha.locator('.registro-topo .selo').getByText(t,{exact:true}).waitFor(),
  async decide(nome,texto,perigo){await press(nome,ficha);const f=ficha.locator('form');await f.waitFor();assert.ok((await ficha.innerText()).includes('O que acontece:'));if(texto!==undefined)await f.locator('textarea').fill(texto);await press('Confirmar · '+nome,f);if(perigo){await o.janela.waitFor();await press(nome,o.janela)}await f.waitFor({state:'detached'})},
  async sizes(tag){for(const [width,height] of SIZES){await page.setViewportSize({width,height});await page.waitForTimeout(80);await page.screenshot({path:`.local/tmp/tela137-${tag}-${width}x${height}.png`});const extra=await sobra(page);if(extra>0)assert.fail(`${tag}: rolagem de ${extra}px em ${width}: `+await page.evaluate(()=>{const r=document.getElementById('rolagem'),w=r.getBoundingClientRect().left+r.clientWidth;return [...r.querySelectorAll('*')].filter(e=>e.getBoundingClientRect().right>w+1).slice(0,12).map(e=>e.tagName+'.'+e.className+' '+Math.round(e.getBoundingClientRect().width)+' '+e.textContent.slice(0,30)).join(' | ')}))}assert.deepEqual(await acessivel(page),[],tag)}}
 return o
}
const numero=p=>p.page.locator('nav .aviso-menu').first().innerText({timeout:5000}).catch(()=>'0')
try{
 const [ada,beto,iris,gil,mila,marta]=await Promise.all(['Ada','Beto','Íris','Gil','Mila','dono'].map(pessoa))
 // 1 · A fila de quem decide, o número do menu e os avisos.
 await ada.vai();assert.equal(await ada.page.locator('.tabela tbody tr').count(),6);assert.equal((await numero(ada)).trim(),'6');await ada.page.getByRole('heading',{name:/^Avisos/}).waitFor();await ada.sizes('decidir')
 await beto.vai('?visao=tudo');let t=await beto.page.locator('main').innerText();assert.ok(t.includes('D09')&&!t.includes('D01'),'Beto só vê Compras');await beto.vai('/demanda-D01');await beto.page.getByText('não encontrada',{exact:false}).first().waitFor()
 await mila.vai('/demanda-D01');await mila.ficha.locator('h2').waitFor();assert.deepEqual(await mila.botoes(),['Abrir na origem']);await mila.sizes('consulta');console.log('Fila, alcance e consulta: OK')
 // 2 · Aprovar, reprovar e devolver.
 await ada.abre('demanda-D01');assert.deepEqual((await ada.botoes()).slice(0,4),['Aprovar','Reprovar','Devolver para revisão','Cancelar']);await ada.sizes('ficha');await ada.press('Aprovar',ada.ficha);await ada.press('Confirmar · Aprovar',ada.ficha);await ada.ficha.getByText('Preencha este campo').first().waitFor();await ada.sizes('aprovar');await ada.ficha.locator('form textarea').fill('Conferi os critérios');await ada.press('Confirmar · Aprovar',ada.ficha);await ada.ficha.locator('form').waitFor({state:'detached'});assert.ok(!(await ada.botoes()).includes('Aprovar'))
 await ada.abre('demanda-D02');await ada.decide('Reprovar','Não vamos fazer',true);await ada.selo('Cancelada')
 await ada.abre('demanda-D03');await ada.decide('Devolver para revisão','Falta dizer quem usa');await ada.selo('Devolvida');await iris.abre('demanda-D03');await iris.ficha.getByText('Falta dizer quem usa').first().waitFor();await iris.sizes('devolvida');console.log('Aprovar, reprovar e devolver: OK')
 // 3 · Duas pessoas com a mesma ficha aberta: a segunda vê o que aconteceu e não perde o texto.
 await Promise.all([ada.abre('demanda-D08'),marta.abre('demanda-D08')]);await marta.press('Devolver para revisão',marta.ficha);await marta.ficha.locator('textarea').fill('Escrevi com calma este motivo');await ada.decide('Aprovar','Conferi primeiro');
 await marta.press('Confirmar · Devolver para revisão',marta.ficha);await marta.ficha.locator('.conflito').waitFor();t=await marta.ficha.locator('.conflito').innerText();assert.ok(t.includes('Ada Reis')&&t.includes('Escrevi com calma este motivo'),t);await marta.sizes('conflito');console.log('Duas pessoas: OK')
 // 4 · Dúvida, pausar, retomar e cancelar execução.
 await iris.abre('execucao-'+D.j4);await iris.ficha.getByText('O agente pergunta:').waitFor();await iris.sizes('duvida');await iris.decide('Responder dúvida','Avisar em um dia útil.');await iris.abre('demanda-D04');await iris.press('Pedido',iris.ficha).catch(()=>{});assert.ok((await iris.ficha.innerText()).includes('Avisar em um dia útil.'))
 await iris.abre('demanda-D05');await iris.decide('Pausar','Espera o contrato');await iris.selo('Pausada');await iris.decide('Retomar','Contrato assinado');await iris.selo('Na fila')
 await gil.abre('execucao-'+D.j10);await gil.decide('Pausar','Conferir a regra');await gil.selo('Pausada');await gil.decide('Retomar');await gil.selo('Na fila');await gil.press('Cancelar',gil.ficha);await gil.ficha.locator('form textarea').fill('Não precisa mais');await gil.sizes('cancelar');await gil.press('Confirmar · Cancelar',gil.ficha);await gil.janela.waitFor();await gil.press('Cancelar',gil.janela);await gil.selo('Cancelada')
 for(const [aba,nome] of [['Resultado','Quem fez'],['Linha do tempo','Não precisa mais'],['Versão anterior','primeira versão']]){await gil.ficha.getByRole('tab',{name:aba,exact:true}).click();await gil.ficha.getByText(nome,{exact:false}).first().waitFor();await gil.sizes('aba-'+aba.split(' ')[0].normalize('NFD').replace(/[^\w]/g,''))}console.log('Responder, pausar, retomar e cancelar: OK')
 // 5 · Prazo, lote e avisos.
 await iris.abre('demanda-D05');await iris.press('Combinar prazo',iris.ficha);await iris.ficha.getByLabel('Entregar até').fill(new Date(Date.now()+864e5).toISOString().slice(0,10));await iris.press('Salvar prazo',iris.ficha);await iris.ficha.getByRole('button',{name:'Mudar prazo'}).waitFor()
 await ada.vai();assert.equal((await numero(ada)).trim(),'2');for(const c of await ada.page.locator('.escolhe input').all())await c.check();await ada.press('Aprovar as escolhidas');await ada.page.getByLabel('O que você conferiu').fill('Conferidas uma a uma');await ada.sizes('lote');await ada.press('Confirmar · Aprovar');await ada.page.getByRole('heading',{name:'2 de 2 decisões gravadas'}).waitFor();await ada.sizes('lote-fim');await ada.press('Atualizar a lista');await ada.page.getByText('Nada espera uma decisão sua agora').waitFor();assert.equal(await ada.page.locator('nav .aviso-menu').count(),0);await ada.sizes('vazio')
 // 6 · Quadro com as mesmas contagens, filtros e teclado.
 await marta.vai('?visao=tudo');const lista=await marta.page.locator('.contagem b').allTextContents();await marta.press('Quadro');await marta.page.locator('.colunas').waitFor();const col=(await marta.page.locator('.colunas h3').allTextContents()).map(x=>x.split('· ')[1]);assert.deepEqual(col,lista);await marta.sizes('quadro')
 await marta.page.locator('#quadro-tipo').selectOption('Execução');await marta.page.waitForFunction(()=>[...document.querySelectorAll('.colunas li small')].length&&[...document.querySelectorAll('.colunas li small:first-of-type')].every(x=>x.textContent.startsWith('Execução')));const elo=marta.page.locator('.colunas li a').first();await elo.focus();await marta.page.keyboard.press('Enter');await marta.ficha.locator('h2').waitFor();console.log('Prazo, lote e quadro: OK')
 assert.deepEqual(errors,[]);console.log('tela137 OK')
}catch(e){for(const c of browser.contexts())for(const p of c.pages())await p.screenshot({path:`.local/tmp/tela137-erro-${browser.contexts().indexOf(c)}.png`,fullPage:true}).catch(()=>{});console.log(errors);throw e}
finally{await browser.close();try{process.kill(-bridge.pid)}catch{}}
