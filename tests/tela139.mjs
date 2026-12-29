// Monitor de agentes pela tela, em instância descartável: execuções com sucesso, devolução, erro, laço e dúvida; cada aba; comparação; exportação; limites; aviso; alcance; cinco tamanhos.
// Uso: . ./engine.sh; node tests/tela139.mjs <instância>. A fábrica nasce pelo mesmo preparo de atividades137.py e monitor139.py.
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {execFileSync,spawn} from 'node:child_process'
import {readFileSync} from 'node:fs'
import {acessivel,sobra} from './ui.mjs'
const name=process.argv[2],box='forgeia121-'+name,origin='https://127.0.0.1:'+readFileSync(`.local/share/33/instancias/${name}/porta`,'utf8').trim()
const docker=(a,input)=>execFileSync('docker',a,{encoding:'utf8',timeout:120000,input,maxBuffer:3e7}).trim()
assert.equal(docker(['inspect',box+'-api-1','--format','{{index .Config.Labels "forgeia.instancia"}}']),name,'não é instância descartável')
const sql=q=>docker(['exec',box+'-db-1','psql','-XAtq','-U','postgres','-d','lab','-c',q])
if(sql('select count(*) from people where owner')==='0')sql("insert into people(person,name,login,owner) values('Pdonoinstancia','Marta Reis','marta',true)")
const dono=sql('select person from people where owner'),fonte=readFileSync('tests/monitor139.py','utf8'),entre=(a,b)=>fonte.split(a)[1].split("'''")[0]
const seed=readFileSync('tests/atividades137.py','utf8').split("INSIDE=r'''")[1].split('# 1 ·')[0]+entre("COMUM=r'''")+`
SEGREDO='Girassol-9921'
for k in ('D01','D02','D04'):demand(k)
demand('D03',regras='')
works('D01');move('D01','Especificar','Íris');move('D01','Aprovar','Ada');works('D02');move('D02','Especificar','Íris');move('D02','Devolver','Ada');works('D02');works('D03')
works('D04')
for _ in range(2):
    if last('D04')['event']['state']==backlog.A:move('D04','Especificar','Íris')
    move('D04','Devolver','Ada');works('D04');move('D04','Retomar','Íris')
`+fonte.slice(fonte.indexOf('def aside(code)'),fonte.indexOf("demand('D08');i8"))+`
demand('D08');i8=aside('D08')
for _ in range(3):fail(take(i8),f'ValueError: conexão recusada senha={SEGREDO}')
tx(lambda c:monitor.avisa(c,A),A,OWNER);a=lambda k,t:next(f['agente'] for f in F_() if f['demanda']==k and f['fato']==t)
print('JSON'+json.dumps(dict(cookie=catalog.cookie_name,projeto=A,G=G,i8=i8,laco=a('D04','entregue'),erro=a('D08','esgotada'),volta=a('D02','devolvida'),s={w:v[0] for w,v in J.items()}),ensure_ascii=False))
`
const D=JSON.parse(docker(['exec','-i','-e','O='+dono,box+'-api-1','python','-B','-'],seed).split('\n').find(l=>l.startsWith('JSON')).slice(4));console.log('Preparo: OK')
const bridge=spawn('sh',['instancia','portal',name],{stdio:'ignore',detached:true}),browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'}),errors=[]
const SIZES=[[390,850],[850,390],[800,850],[1920,1080],[1280,850]]
async function pessoa(w){
 const ctx=await browser.newContext({ignoreHTTPSErrors:true,viewport:{width:1280,height:850},acceptDownloads:true});await ctx.addCookies([{name:D.cookie,value:D.s[w],domain:'127.0.0.1',path:'/api',secure:true,httpOnly:true,sameSite:'Strict'}])
 const page=await ctx.newPage();page.setDefaultTimeout(15000);page.on('pageerror',e=>errors.push(w+': '+e.message));page.on('dialog',d=>{errors.push('diálogo do navegador');d.dismiss()});page.on('console',m=>{if(m.type()==='error'&&/Content Security|Refused/.test(m.text()))errors.push(m.text().slice(0,300))});page.on('response',r=>{if(r.status()>=500)errors.push(r.status()+' '+r.url())})
 const press=(n,o=page)=>o.getByRole('button',{name:n,exact:true}).first().click(),ficha=page.locator('.registro')
 const o={page,press,ficha,ctx,
  async vai(q='',tela='acompanhar/agentes'){for(let i=0;;i++)try{await page.goto(origin+'/'+tela+q);break}catch(e){if(i>30)throw e;await page.waitForTimeout(400)}await page.locator('.tabela').or(ficha).or(page.locator('.estado:not([data-tipo=carregando])')).first().waitFor()},
  async abre(id){await o.vai('/'+id);await ficha.locator('h2').first().waitFor()},aba:n=>ficha.getByRole('tab',{name:n}).click(),
  botoes:()=>ficha.locator('.registro-topo .acoes button').allTextContents(),selo:t=>ficha.locator('.registro-topo .selo').getByText(t,{exact:true}).waitFor(),
  async sizes(tag){for(const [width,height] of SIZES){await page.setViewportSize({width,height});await page.waitForTimeout(80);await page.screenshot({path:`.local/tmp/tela139-${tag}-${width}x${height}.png`});const extra=await sobra(page);if(extra>0)assert.fail(`${tag}: rolagem de ${extra}px em ${width}: `+await page.evaluate(()=>{const r=document.getElementById('rolagem');return `doc ${document.documentElement.scrollWidth} rolagem ${r.scrollWidth}/${r.clientWidth}: `+[...document.querySelectorAll('body *')].filter(x=>x.getBoundingClientRect().right>innerWidth+1||(x.scrollWidth>x.clientWidth+1&&x.clientWidth)).map(x=>`${x.tagName}.${x.className} ${Math.round(x.getBoundingClientRect().right)} ${x.scrollWidth}/${x.clientWidth} ${getComputedStyle(x).overflowX}`).join(' | ')}))}assert.deepEqual(await acessivel(page),[],tag)}}
 return o
}
try{
 const [gil,beto,ada,mila,iris]=await Promise.all(['Gil','Beto','Ada','Mila','Íris'].map(pessoa)),linhas=p=>p.page.locator('.tabela tbody tr'),texto=async o=>(await o.innerText()).replace(/\s+/g,' ')
 // 1 · Lista: situação com o fato, números, filtros e ordem.
 // Em janela média a lista esconde a coluna de qualidade e avisa.
 await gil.vai();assert.equal(await linhas(gil).count(),4);await gil.page.locator('.colunas-fora').waitFor();await gil.page.setViewportSize({width:1600,height:850});await gil.page.locator('.lista-padrao[data-forma=tabela]').waitFor();const mudas0=await texto(gil.page.locator(`tr[data-id="${D.G.Mudas0}"]`));assert.match(mudas0,/Ocioso/);assert.match(mudas0,/Sem dado/);const erro=await texto(gil.page.locator(`tr[data-id="${D.erro}"]`));assert.match(erro,/Amostra pequena|Sem dado/);await gil.sizes('lista')
 await gil.vai('?alerta=sim');await gil.page.waitForFunction(()=>{const n=document.querySelectorAll('.tabela tbody tr').length;return n>0&&n<4});await gil.vai('?situacao=Ocioso');await gil.page.waitForFunction(()=>{const l=[...document.querySelectorAll('.tabela tbody tr')];return l.length>1&&l.length<4&&l.every(x=>/Ocioso/.test(x.textContent))})
 await gil.vai();await gil.press('Ver os limites dos alertas');await gil.page.getByRole('region',{name:'Limites dos alertas'}).waitFor();await gil.page.getByRole('link',{name:'Mudar no cadastro de agentes'}).click();const form=gil.page.locator('form.formulario');await form.getByLabel('Falhas seguidas, em atividades diferentes').fill('99');await gil.press('Salvar limites',form);await form.getByText('Use de 2 a 20').first().waitFor();await gil.sizes('limites');await form.getByLabel('Falhas seguidas, em atividades diferentes').fill('4');await gil.press('Salvar limites',form);await gil.page.getByText('Limites salvos.').waitFor();console.log('Lista, filtros e limites: OK')
 // 2 · Resumo: laço com fatos e limite, números com a conta à vista.
 await gil.abre(D.laco);const al=gil.ficha.getByRole('region',{name:'O trabalho se repete sem mudar'});await al.waitFor();const t=await texto(al);assert.match(t,/entregas iguais em D04/);assert.match(t,/Limite configurado: 3 vezes em 24 hora/);assert.match(await texto(gil.ficha.locator('.numeros')),/Taxa de conclusão .*Concluídas ÷/);await gil.ficha.getByText('Menos de 5 casos é amostra pequena',{exact:false}).waitFor();assert.match(await texto(gil.ficha.locator('.numeros')),/amostra pequena/);await gil.sizes('resumo')
 // 3 · Atividades, passo a passo da devolvida, arquivos e endereço da origem.
 await gil.abre(D.volta);await gil.aba('Atividades');await gil.ficha.getByLabel('Resultado').selectOption('devolvida');const linha=gil.ficha.locator('.ligados>li').filter({hasText:'D02'}).first();await linha.getByText('Devolvida por Ada',{exact:false}).waitFor();await gil.sizes('atividades');await linha.getByRole('button',{name:/Ver passo a passo/}).click()
 await gil.ficha.getByText('A entrega voltou para correção').waitFor();const passos=await gil.ficha.locator('.passos li>strong').allTextContents();assert.deepEqual([passos[0].replace(/ como.*/,''),passos[1],passos.at(-1)],['Recebeu D02','Abriu a entrada','A entrega voltou para correção']);assert.match(gil.page.url(),/ver=passos/);assert.match(gil.page.url(),/atividade=execucao-/);await gil.ficha.getByText('não o raciocínio do modelo',{exact:false}).waitFor();await gil.sizes('passos')
 await gil.ficha.getByRole('link',{name:/Abrir a atividade/}).click();await gil.page.getByRole('heading',{name:/^D02/}).first().waitFor()
 // 4 · Erros com causa e o que foi feito; segredo fora da tela.
 await gil.abre(D.erro+'?ver=erros');await gil.ficha.getByText('O agente tentou até o limite e parou').waitFor();await gil.ficha.getByText('Nova tentativa 2').waitFor();await gil.ficha.getByText('senha=[oculto]',{exact:false}).first().waitFor();assert.ok(!(await gil.page.content()).includes('Girassol'));await gil.sizes('erros')
 // 5 · Qualidade e comparação.
 await gil.abre(D.volta+'?ver=qualidade');await gil.ficha.getByText('Motivo da mudança').first().waitFor();await gil.ficha.locator('td[data-nome="Aprovadas na primeira entrega"]').first().waitFor();await gil.sizes('qualidade');await gil.abre(D.G.Mudas+'?ver=comparar');await gil.ficha.getByLabel('Comparar com').selectOption(D.G.Compras);await gil.ficha.getByText('Amostra pequena: menos de',{exact:false}).waitFor();assert.equal(await gil.ficha.locator('.comparacao thead th').count(),3);await gil.sizes('comparar')
 // 6 · Registros: nível, texto, segredo na busca e exportação.
 await gil.abre(D.erro+'?ver=registros');await gil.ficha.getByLabel('Nível').selectOption('Erro');await gil.page.waitForFunction(()=>document.querySelectorAll('.passos li').length===3);await gil.sizes('registros');await gil.ficha.getByLabel('Texto').fill('girassol');await gil.ficha.getByText('Nenhum registro com este filtro.').waitFor();await gil.ficha.getByLabel('Texto').fill('')
 await ada.vai();assert.equal(await linhas(ada).count(),2);await ada.abre(D.G.Mudas+'?ver=registros');const adaExporta=await ada.ficha.getByRole('button',{name:'Exportar CSV'}).isEnabled();assert.ok(adaExporta);const [csv]=await Promise.all([ada.page.waitForEvent('download'),ada.press('Exportar CSV',ada.ficha)]);const conteudo=readFileSync(await csv.path(),'utf8');assert.ok(conteudo.startsWith('\ufeffQuando;Nível;Fato')&&!conteudo.includes('Girassol'));await mila.abre(D.G.Mudas+'?ver=registros');assert.ok(await mila.ficha.getByRole('button',{name:'Exportar CSV'}).isDisabled());await mila.abre(D.G.Mudas);await mila.ficha.getByText('Seu perfil só consulta os agentes.').first().waitFor()
 // 7 · Alcance e aviso a quem responde.
 await beto.vai();assert.equal(await linhas(beto).count(),2);await beto.vai('/'+D.G.Mudas);await beto.page.getByText('Agente não encontrado').first().waitFor()
 await iris.vai('','trabalho/atividades');await iris.page.locator('.avisos-atividade').waitFor();if(await iris.page.getByRole('button',{name:'Mostrar mais'}).count())await iris.press('Mostrar mais');const aviso=iris.page.locator('.avisos-atividade').getByRole('link',{name:/o trabalho se repete|tentou até o limite/}).first();await aviso.click();await iris.ficha.getByText('O que merece atenção').waitFor();assert.match(iris.page.url(),/acompanhar\/agentes\//);console.log('Abas, comparação, exportação, alcance e aviso: OK')
 // 8 · Período guardado no endereço e uso pelo teclado.
 await gil.abre(D.laco);await gil.ficha.getByLabel('Período').selectOption('30');await gil.page.waitForURL(/periodo=30/);await gil.ficha.getByRole('tab',{name:'Resumo'}).focus();await gil.page.keyboard.press('ArrowRight');await gil.page.waitForURL(/ver=atividades/);assert.match(gil.page.url(),/periodo=30/)
 assert.deepEqual(errors,[]);console.log('tela139 OK')
}catch(e){for(const c of browser.contexts())for(const p of c.pages())await p.screenshot({path:`.local/tmp/tela139-erro-${browser.contexts().indexOf(c)}.png`,fullPage:true}).catch(()=>{});console.log(errors);throw e}
finally{await browser.close();try{process.kill(-bridge.pid)}catch{}}
