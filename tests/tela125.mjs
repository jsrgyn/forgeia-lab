// Perfis, cópia ajustada, prévia, menu de cada perfil, atribuição com alcance e recusa que explica. Instância em que tests/matriz125.py já rodou.
// Uso: . ./engine.sh; node tests/tela125.mjs <instância>
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {execFileSync,spawn} from 'node:child_process'
import {readFileSync} from 'node:fs'
import {abre,abrir,sobra} from './ui.mjs'
const name=process.argv[2],box='forgeia121-'+name,origin='https://127.0.0.1:'+readFileSync(`.local/share/33/instancias/${name}/porta`,'utf8').trim()
const docker=(...a)=>execFileSync('docker',a,{encoding:'utf8',timeout:60000}).trim(),sql=q=>docker('exec',box+'-db-1','psql','-XAtq','-U','postgres','-d','lab','-c',q)
assert.equal(docker('inspect',box+'-api-1','--format','{{index .Config.Labels "forgeia.instancia"}}'),name,'não é instância descartável')
docker('exec',box+'-api-1','python','-B','-c',`
import conta,senha
from catalog import connect,dict_row
import people
with connect() as db:
    c=db.cursor(row_factory=dict_row);people.system(c);rows=c.execute("SELECT person FROM people WHERE login IN ('op','usu','mon','mesc','aud','seta','nada','sup')").fetchall();s=senha.make('Vento leve na varanda')
    for r in rows:conta.store(c,r['person'],s)
    c.execute('DELETE FROM login_tries')
`)
sql("update principals set roles='{suporte}',scopes='{}' where person=(select person from people where login='sup')")
const bridge=spawn('sh',['instancia','portal',name],{stdio:'ignore',detached:true}),browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'}),errors=[]
async function session(who,pass){
 const page=await (await browser.newContext({ignoreHTTPSErrors:true,viewport:{width:1280,height:850}})).newPage();page.setDefaultTimeout(12000);page.on('pageerror',e=>errors.push(who+': '+e.message))
 for(let i=0;;i++)try{await page.goto(origin+'/entrar');break}catch(e){if(i>30)throw e;await page.waitForTimeout(400)}
 await page.getByLabel('Login ou e-mail').fill(who);await page.getByLabel('Senha',{exact:true}).fill(pass);await page.getByLabel('Senha',{exact:true}).press('Enter')
 const press=(n,w=page)=>w.getByRole('button',{name:n,exact:true}).first().click()
 async function sizes(tag){for(const [width,height] of [[390,850],[850,390],[800,850],[1920,1080],[1280,850]]){await page.setViewportSize({width,height});assert.ok(await sobra(page)<=0,`${tag}: rolagem em ${width}`);await page.screenshot({path:`.local/tmp/tela125-${tag}-${width}x${height}.png`,fullPage:false})}}
 return {page,press,sizes}
}
try{
 // 1 · Menu de cada perfil, igual à matriz: a busca só acha o que o perfil abre.
 const PAGINAS=['Visão geral','Demandas','Minha fila','Arquivos','Agentes','Regras','Versões','Operação','Fábrica ao vivo','Usuários','Perfis','Trilha de registros','Portal do solicitante']
 async function reach(page){const field=page.getByRole('combobox',{name:'Buscar telas'}),out=[];for(const n of PAGINAS){await field.fill(n);if(await page.locator(`[role=option][data-nome="${n}"]`).count())out.push(n)}await field.press('Escape');return out}
 const base=['Visão geral','Demandas','Minha fila','Arquivos','Agentes','Regras','Versões','Operação','Fábrica ao vivo'],menu={op:[...base,'Trilha de registros','Portal do solicitante'],usu:['Portal do solicitante'],mon:[...base.filter(x=>x!=='Regras')],aud:[...base,'Trilha de registros']}
 for(const [who,pages] of Object.entries(menu)){
  const {page,press,sizes}=await session(who,'Vento leve na varanda');await page.getByRole('navigation',{name:'Menu principal'}).waitFor();assert.deepEqual(await reach(page),pages,who)

  if(who==='usu'){await page.getByRole('link',{name:'Fazer um pedido'}).click();await page.getByRole('heading',{name:'Portal do solicitante',level:2}).waitFor();await page.getByText('A equipe ainda não criou as filas de atendimento.').waitFor({state:'attached'});await sizes('usuario')}
  if(who==='mon'){
   await abrir(page,'Demandas');assert.equal(await page.getByRole('button',{name:'Nova demanda',exact:true}).count(),0)
   await abrir(page,'Pessoas e agentes');await page.getByText('Seu perfil só consulta este módulo.').waitFor();await page.getByText('Agente A').first().waitFor();assert.equal(await page.getByRole('button',{name:'Novo agente',exact:true}).count(),0);await sizes('monitor')
   await page.goto(origin+'/perfis');await page.getByRole('heading',{name:'Você não tem acesso a esta tela'}).waitFor();assert.equal(new URL(page.url()).pathname,'/cadastros/perfis')
  }
  if(who==='aud'){await abrir(page,'Trilha de registros');await page.getByRole('region',{name:'Registros do período'}).waitFor();const wait=page.waitForEvent('download');await abre(page,'Exportar CSV');await press('Exportar CSV');assert.equal((await wait).suggestedFilename(),'trilha.csv');await sizes('trilha')}
  await page.context().close()
 }
 // 2 · Pessoa sem perfil: diz o que falta e quem concede.
 {const {page,sizes}=await session('nada','Vento leve na varanda');await page.getByRole('heading',{name:'Seu acesso ainda não abre nenhuma página'}).waitFor();await page.getByText(/Quem pode conceder: Marta Reis/).waitFor();await sizes('sem-acesso');await page.context().close()}
 // 3 · Administrador: matriz, prévia, cópia ajustada.
 const mine='Plantonista '+Date.now().toString(36).slice(-4),{page,press,sizes}=await session('marta','Jardim calmo às sete');await abrir(page,'Perfis');await page.getByRole('heading',{level:1,name:'Perfis e permissões'}).waitFor()
 const list=page.getByRole('navigation',{name:'Perfis'});await list.getByRole('button',{name:/^Monitor da fábrica/}).click();await page.getByText('Pronto · só leitura').waitFor();assert.equal(await page.getByRole('button',{name:'Ajustar',exact:true}).count(),0);await sizes('pronto')
 await press('Ver como este perfil');await page.getByText('Só uma prévia do menu',{exact:false}).waitFor();await page.getByText('Nenhuma tela com gravação').waitFor();await sizes('previa')
 await press('Copiar e ajustar');const d=page.getByRole('dialog');await d.getByLabel('Nome do novo perfil').fill(mine);await press('Criar cópia',d);await page.getByRole('heading',{level:2,name:mine}).waitFor()
 await page.getByLabel('Atendimento · Editar',{exact:true}).check();assert.ok(await page.getByLabel('Atendimento · Ler',{exact:true}).isChecked());await sizes('ajustar');await press('Salvar perfil');await page.getByText(`Perfil ${mine} salvo.`,{exact:false}).waitFor()
 // 4 · Atribuição com alcance: sem escolher o setor, recusa; escolhendo, vale na próxima ação da pessoa conectada.
 const other=await session('sup','Vento leve na varanda');await other.page.getByRole('navigation',{name:'Menu principal'}).waitFor()
 await page.goto(origin+'/usuarios');await page.getByLabel('Buscar por nome, login ou e-mail').fill('pessoa sup');await page.getByRole('link',{name:'Pessoa Sup',exact:true}).click();await page.getByRole('tab',{name:'Acesso',exact:true}).click();await press('Mudar acesso');const row=page.locator('.registro form')
 await row.getByLabel('Suporte',{exact:true}).uncheck();await row.getByLabel('Responsável por setor',{exact:true}).check();await press('Salvar acesso',row);await page.getByText(/Escolha o alcance de Responsável por setor/).waitFor()
 await row.getByRole('group',{name:'Setores de Responsável por setor'}).getByLabel('Setor B',{exact:true}).check();await sizes('alcance');await press('Salvar acesso',row);await page.getByText('Acesso salvo.',{exact:false}).waitFor();await page.getByText('Alcance de Responsável por setor').waitFor()
 await abrir(other.page,'Demandas');await other.page.getByText(/Você vê só o que está no seu alcance em/).waitFor();await other.page.locator('tr[data-id]').first().waitFor();assert.deepEqual((await other.page.locator('tr[data-id]').evaluateAll(x=>x.map(b=>b.dataset.id))).sort(),['D02']);await other.sizes('setor')
 assert.deepEqual(errors,[]);console.log('tela125 OK')
}catch(e){let n=0;for(const x of browser.contexts())for(const p of x.pages())await p.screenshot({path:`.local/tmp/tela125-erro${n++}.png`}).catch(()=>{});throw e}finally{await browser.close();try{process.kill(-bridge.pid)}catch{}}
