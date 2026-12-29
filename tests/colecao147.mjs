// Coleção com 5.000 registros de verdade no banco: trocar grade e lista não refaz a consulta e mantém filtro, página e escolhidos.
// Uso: . ./engine.sh; node tests/colecao147.mjs <instância descartável em que tests/tela138.mjs já rodou>
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {execFileSync,spawn} from 'node:child_process'
import {readFileSync} from 'node:fs'
import {acessivel,sobra} from './ui.mjs'
const name=process.argv[2],box='forgeia121-'+name,origin='https://127.0.0.1:'+readFileSync(`.local/share/33/instancias/${name}/porta`,'utf8').trim(),docker=(a,input)=>execFileSync('docker',a,{encoding:'utf8',timeout:60000,input}).trim()
assert.equal(docker(['inspect',box+'-api-1','--format','{{index .Config.Labels "forgeia.instancia"}}']),name,'não é instância descartável')
const sql=q=>docker(['exec',box+'-db-1','psql','-XAtq','-U','postgres','-d','lab','-c',q])
sql(`insert into files(org,id,grupo,versao,nome,tipo,formato,tamanho,hash,autor,node,demanda,origem,chave,situacao,criado) select f.org,gen_random_uuid(),gen_random_uuid(),1,'volume-'||to_char(n,'FM0000')||'.txt','Texto','TXT',5,f.hash,f.autor,f.node,f.demanda,f.origem,'volume147|'||n,case when n%2=0 then 'Aprovado' else 'Aguardando decisão' end,now()-make_interval(mins=>n) from (select * from files where demanda='D01' order by criado limit 1) f,generate_series(1,5000) n on conflict do nothing`)
assert.equal(sql("select count(*) from files where chave like 'volume147|%'"),'5000')
const bridge=spawn('sh',['instancia','portal',name],{stdio:'ignore',detached:true}),browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try{
 const page=await (await browser.newContext({ignoreHTTPSErrors:true,viewport:{width:1280,height:850}})).newPage(),erros=[];page.setDefaultTimeout(15000);page.on('pageerror',e=>erros.push(e.message))

 // A sessão de quem enviou os arquivos, criada por dentro como nos outros roteiros de instância.
 const D=JSON.parse(docker(['exec','-i','-e','Q='+sql("select autor from files where chave like 'volume147|%' limit 1"),box+'-api-1','python','-B','-'],`
import json,os,catalog,people,sessao
from catalog import connect,dict_row
p=os.environ['Q']
with connect() as db:
    c=db.cursor(row_factory=dict_row);people.system(c)
    r=c.execute('SELECT p.generation g,o.project FROM principals p JOIN lab_orgs o ON o.org_id=p.org WHERE p.person=%s LIMIT 1',(p,)).fetchone()
    print(json.dumps(dict(cookie=catalog.cookie_name,valor=sessao.start(c,p,str(r['project']),r['g'],'teste'))))
`))
 await page.context().addCookies([{name:D.cookie,value:D.valor,domain:'127.0.0.1',path:'/api',secure:true,httpOnly:true,sameSite:'Strict'}])
 const linhas=page.locator('.lista-padrao [data-id]'),b=n=>page.getByRole('button',{name:n,exact:true}),ids=()=>linhas.evaluateAll(l=>l.map(e=>e.dataset.id)),onde=()=>page.url()
 let lidas=0;page.on('request',r=>{if(r.url().includes('/api/arquivos/')&&r.postData()?.includes('"lista"'))lidas++})
 for(let i=0;;i++)try{await page.goto(origin+'/trabalho/arquivos?busca=volume&situacao=Aprovado&pagina=40&por=50');break}catch(e){if(i>40)throw e;await page.waitForTimeout(400)}
 await page.getByText('1951–2000 de 2500 arquivos').waitFor();const A=await ids();assert.equal(A.length,50);await b('Escolher vários').click();for(const i of [0,7,49])await linhas.nth(i).getByRole('checkbox').check()
 const url=onde(),antes=lidas,tempos=[];for(let i=0;i<6;i++){const grade=i%2===0,t=await page.evaluate(async n=>{const t=performance.now();document.querySelector('[data-modo-lista]').click();while(!document.querySelector(n))await new Promise(requestAnimationFrame);await new Promise(requestAnimationFrame);return performance.now()-t},grade?'.grade':'.tabela');tempos.push(Math.round(t));assert.deepEqual(await ids(),A);assert.equal(onde(),url);assert.equal(await page.locator('.escolhe input:checked').count(),3)}
 assert.equal(lidas,antes,'trocar o modo refez a consulta');if(await page.locator('.grade').count()===0)await b('Ver em grade').click();assert.deepEqual(await acessivel(page),[]);assert.ok(await sobra(page)<=0)
 // Prova contrária: o contador enxerga uma leitura quando ela existe.
 await b('Próxima').click();await page.getByText('2001–2050 de 2500 arquivos').waitFor();assert.ok(lidas>antes);await page.getByText('3 escolhidos').waitFor()
 assert.deepEqual(erros,[]);console.log(`colecao147 OK · 5.000 registros, 2.500 no filtro, página 40; troca em ${tempos.join(', ')} ms sem nenhuma leitura nova`)
}finally{await browser.close();try{process.kill(-bridge.pid)}catch{}}
