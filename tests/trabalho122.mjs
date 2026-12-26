// Tela do trabalho fora da simulação: quem responde, fontes usadas e espera com motivo. Rode depois de tests/essencial122.py na mesma instância de homologação.
// Uso: . ./engine.sh; node tests/trabalho122.mjs <instância>
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {execFileSync,spawn} from 'node:child_process'
import {readFileSync} from 'node:fs'
import {abrir,sobra} from './ui.mjs'
const name=process.argv[2],box='forgeia121-'+name,origin='https://127.0.0.1:'+readFileSync(`.local/share/33/instancias/${name}/porta`,'utf8').trim()
const docker=(...a)=>execFileSync('docker',a,{encoding:'utf8',timeout:60000}).trim()
assert.equal(docker('inspect',box+'-api-1','--format','{{index .Config.Labels "forgeia.instancia"}}'),name,'não é instância descartável')
const row=docker('exec',box+'-db-1','psql','-XAtq','-F',' ','-U','postgres','-d','lab','-c',"select j.project,q.person from jobs j join queue_members q on q.project=j.project and q.responsibility='Autoria' where j.state='concluído' order by j.id desc limit 1").split(' ')
const token=docker('exec','-e','F='+row[0],'-e','P='+row[1],box+'-api-1','python','-B','-c',`
import os,conta,people,senha
from catalog import connect,dict_row
with connect() as db:
    c=db.cursor(row_factory=dict_row);people.enter(c,os.environ['F'],os.environ['P']);conta.store(c,os.environ['P'],senha.make('Vento leve na varanda'));print(c.execute('SELECT login FROM people WHERE person=%s',(os.environ['P'],)).fetchone()['login'])
`)
const bridge=spawn('sh',['instancia','portal',name],{stdio:'ignore',detached:true}),browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'})
try{
 const page=await (await browser.newContext({ignoreHTTPSErrors:true,viewport:{width:1280,height:850}})).newPage(),errors=[]
 page.setDefaultTimeout(12000);page.on('pageerror',e=>errors.push(e.message))
 for(let i=0;;i++)try{await page.goto(origin);break}catch(e){if(i>30)throw e;await page.waitForTimeout(400)}
 await page.getByLabel('Login ou e-mail').fill(token);await page.getByLabel('Senha',{exact:true}).fill('Vento leve na varanda');await page.getByRole('button',{name:'Entrar',exact:true}).click()
 const jobs=page.getByRole('tabpanel'),abre=async n=>{await page.locator(`tr[data-id="${n}"]`).getByRole('link').click();await page.getByRole('heading',{level:2,name:new RegExp(n)}).waitFor();await page.getByRole('tab',{name:'Trabalhos dos agentes'}).click()}
 await abrir(page,'Demandas');await abre('D01')
 await jobs.getByText(/^Analista · quem responde: Motor local por regras/).waitFor()
 await jobs.getByRole('heading',{name:'Fontes usadas'}).waitFor();await jobs.getByText('Prazo de pedidos · v1').waitFor()
 await abre('D02')
 await jobs.getByText(/^Suporte · quem responde: Motor local por regras\. Se você solicitar, o trabalho fica aguardando/).waitFor()
 await jobs.getByText(/Aguardando provedor\. Nenhum provedor apto para Suporte/).waitFor()
 for(const [width,height] of [[390,850],[850,390],[800,850],[1280,850],[1920,1080]]){
  await page.setViewportSize({width,height});assert.ok(await sobra(page)<=0,'rolagem em '+width)
  await jobs.getByText(/Aguardando provedor/).first().scrollIntoViewIfNeeded();await page.screenshot({path:`.local/tmp/trabalho122-${width}x${height}.png`})
 }
 assert.deepEqual(errors,[]);console.log('trabalho122 OK · Analista mostra as fontes; Suporte aguarda com o motivo')
}finally{await browser.close();try{process.kill(-bridge.pid)}catch{}}
