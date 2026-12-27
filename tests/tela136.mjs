// React e React Native na tela: preparo, modelo, projeto, mudança enviada, etapas com situação real, arquivos da atividade e sugestão da profissão.
// Instância em que tests/react136.py já rodou. Uso: . ./engine.sh; node tests/tela136.mjs <instância>
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {execFileSync,spawn} from 'node:child_process'
import {readFileSync} from 'node:fs'
import {abre,abrir,acessivel,sobra} from './ui.mjs'
const name=process.argv[2],box='forgeia121-'+name,origin='https://127.0.0.1:'+readFileSync(`.local/share/33/instancias/${name}/porta`,'utf8').trim(),PASS='Vento leve na varanda'
const docker=(...a)=>execFileSync('docker',a,{encoding:'utf8',timeout:60000}).trim()
assert.equal(docker('inspect',box+'-api-1','--format','{{index .Config.Labels "forgeia.instancia"}}'),name,'não é instância descartável')
docker('exec',box+'-api-1','python','-B','-c',`
import conta,senha,people
from catalog import connect,dict_row
with connect() as db:
    c=db.cursor(row_factory=dict_row);people.system(c);conta.store(c,c.execute("SELECT person FROM people WHERE login='marta'").fetchone()['person'],senha.make('${PASS}'));c.execute('DELETE FROM login_tries')
`)
const bridge=spawn('sh',['instancia','portal',name],{stdio:'ignore',detached:true}),browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'}),errors=[]
const page=await (await browser.newContext({ignoreHTTPSErrors:true,acceptDownloads:true,viewport:{width:1280,height:850}})).newPage();page.setDefaultTimeout(12000)
const press=(n,o=page)=>o.getByRole('button',{name:n,exact:true}).first().click(),form=n=>page.getByRole('form',{name:n,exact:true})
async function sizes(tag){for(const [width,height] of [[390,850],[850,390],[800,850],[1920,1080],[1280,850]]){await page.setViewportSize({width,height});await page.waitForTimeout(80);await page.screenshot({path:`.local/tmp/tela136-${tag}-${width}x${height}.png`});assert.ok(await sobra(page)<=0,`${tag}: rolagem em ${width}`);const r=await acessivel(page);assert.deepEqual(r,[],`${tag} em ${width}`)}}
try{
 page.on('pageerror',e=>errors.push(e.message));page.on('dialog',d=>{errors.push('diálogo do navegador');d.dismiss()});page.on('response',r=>{if(r.status()>=500)errors.push(r.status()+' '+r.url())})
 for(let i=0;;i++)try{await page.goto(origin+'/entrar');break}catch(e){if(i>30)throw e;await page.waitForTimeout(400)}
 await page.getByLabel('Login ou e-mail').fill('marta');await page.getByLabel('Senha',{exact:true}).fill(PASS);await page.getByLabel('Senha',{exact:true}).press('Enter')
 const horta=page.getByLabel('Fábrica',{exact:true}).first();await horta.waitFor();const alvo=(await horta.locator('option').allTextContents()).find(t=>t.startsWith('Fábrica Horta'));assert.ok(alvo);await horta.selectOption({label:alvo})
 // 1 · Preparo, limites e modelo.
 await abrir(page,'Engenharia e tecnologias');const limites=page.getByRole('article',{name:'O que é verificado aqui'});await limites.scrollIntoViewIfNeeded();assert.match(await limites.innerText(),/Compilação nativa pendente/);assert.match(await limites.innerText(),/roda aqui, para Android e iOS/)
 assert.match(await page.getByRole('article',{name:'O que está preparado'}).innerText(),/9 de 9 ativas/);await sizes('preparo')
 await form('Baixar modelo').getByLabel('Tecnologia').selectOption('React Native');const [d]=await Promise.all([page.waitForEvent('download'),press('Baixar modelo',form('Baixar modelo'))]);assert.equal(d.suggestedFilename(),'modelo-react-native.zip')
 const c=form('Começar projeto pelo modelo');await c.getByLabel('Tecnologia').selectOption('React');await c.getByLabel('Nome do projeto').fill('Página de teste');await c.getByLabel('Código da demanda').fill('D99');await press('Começar projeto pelo modelo',c);await page.getByText('Demanda não encontrada').first().waitFor();await sizes('recusa')
 console.log('Preparo e modelo: OK')
 // 2 · Mudança de um arquivo, verificação de verdade e situação honesta.
 await abrir(page,'Integração e entrega contínuas');const m=form('Enviar mudança em projeto React');await m.getByLabel('Projeto',{exact:true}).selectOption({label:'Página da horta · React'});await m.getByLabel('Arquivo',{exact:true}).fill('LEIA-ME.md');await m.getByLabel('Conteúdo novo do arquivo').fill('# Página da horta');await sizes('mudanca');await press('Enviar mudança em projeto React',m)
 const cartao=()=>page.getByRole('article',{name:/^Página da horta/}).filter({hasText:'demanda D04'}).filter({has:page.getByRole('table')}).first()
 for(let i=0;;i++){if(await cartao().filter({hasText:'Aguarda'}).count()||await cartao().filter({hasText:'bloqueada'}).count())break;assert.ok(i<20,'a verificação não terminou');await page.waitForTimeout(2000);await abrir(page,'Engenharia e tecnologias');await abrir(page,'Integração e entrega contínuas')}
 const t=await cartao().innerText();for(const x of [/feita por Lia Web/,/testes\s+passou/,/acessibilidade\s+passou/,/tipos\s+passou/,/pacote\s+passou/])assert.match(t,x);assert.equal(await cartao().getByRole('button',{name:/^Decidir promoção/}).count(),0)
 await cartao().scrollIntoViewIfNeeded();await sizes('execucao');const [z]=await Promise.all([page.waitForEvent('download'),cartao().getByRole('button',{name:/^Baixar arquivos da atividade/}).click()]);assert.match(z.suggestedFilename(),/^D04-[0-9a-f]{12}\.zip$/)
 console.log('Mudança, etapas e arquivos: OK')
 // 3 · A profissão sugere habilidades e ferramenta; nada é marcado sozinho.
 await abrir(page,'Pessoas e agentes');await press('Novo agente');await page.getByLabel('Nome',{exact:true}).fill('Bia Telas');await page.getByLabel('Profissão',{exact:true}).fill('Desenvolvedor React');await page.getByRole('option',{name:/^Desenvolvedor React(?! Native)/}).first().click()
 await page.getByRole('button',{name:'Salvar e continuar',exact:true}).click();await page.locator('.passos').getByRole('button',{name:/O que sabe/}).click();const nota=page.getByRole('note').filter({hasText:'A profissão Desenvolvedor React sugere'});await nota.waitFor();assert.match(await nota.innerText(),/React: formulários/);assert.doesNotMatch(await nota.innerText(),/React Native/);await sizes('sugestao');await press('Marcar as sugestões')
 const caixas=page.locator('.marcas').filter({hasText:'React: rotas'});assert.ok(await caixas.locator('label').filter({hasText:'React: rotas'}).getByRole('checkbox').isChecked());assert.equal(await caixas.getByRole('checkbox',{checked:true}).count(),9)
 // Muitas opções com explicação: caixa visível e nenhum texto por cima do outro.
 for(const width of [390,1280]){await page.setViewportSize({width,height:850});assert.deepEqual(await caixas.locator('label').evaluateAll(l=>l.filter(e=>e.querySelector('input').getBoundingClientRect().width<24||e.getBoundingClientRect().height<e.querySelector('span').getBoundingClientRect().height-1).map(e=>e.textContent)),[],'opções sobrepostas em '+width)}
 await caixas.scrollIntoViewIfNeeded();await sizes('habilidades')
console.log('Sugestão da profissão: OK')
 assert.deepEqual(errors,[]);console.log('tela136 OK')
}catch(e){await page.screenshot({path:'.local/tmp/falha136.png'}).catch(()=>{});throw e}
finally{await browser.close();try{process.kill(-bridge.pid)}catch{}}
