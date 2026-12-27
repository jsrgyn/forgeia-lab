// Etapa 81, refeita na 134 · criar a base, incluir um texto, esperar o índice e achar o trecho, tudo pela tela.
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
import {abrir,acessivel,aceita,emMarkdown,sobra} from './ui.mjs'
const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell'}),origin='http://127.0.0.1:4232',errors=[]
try{
 const page=await browser.newPage({viewport:{width:1280,height:850}});page.setDefaultTimeout(12000);await emMarkdown(page)
 page.on('pageerror',e=>errors.push(e.message));page.on('response',r=>{if(r.status()>=400)errors.push(r.status()+' '+r.url())});await aceita(page)
 await page.route('**/*',r=>new URL(r.request().url()).origin===origin?r.continue():r.abort());await page.goto(origin)
 await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption('Ana')
 const click=(name,o=page)=>o.getByRole('button',{name,exact:true}).click(),fill=(l,v)=>page.getByLabel(l,{exact:true}).fill(v),name='jardim-'+Date.now().toString(36)
 await abrir(page,'Conhecimento · RAG');await click('Nova base');await click('Criar base');await page.getByText('Preencha este campo').first().waitFor()
 await fill('Nome',name);await fill('O que esta base contém','Prazos das mudas.');await page.locator('summary',{hasText:'Avançado'}).click();await page.getByText('Ela não reconhece sinônimos',{exact:false}).first().waitFor();await page.getByText('Mudar refaz o índice.',{exact:false}).first().waitFor();await click('Criar base')
 await page.getByRole('heading',{level:2,name}).waitFor();await page.locator('.registro .selo').getByText('Sem documento').waitFor()
 await page.getByRole('tab',{name:'Conteúdo'}).click();await click('Incluir arquivo ou texto');await fill('Título','Mudas');await fill('Ou cole o texto','O prazo de revisão das mudas é de quarenta dias.');await page.getByLabel('Tenho autorização para usar este material').check();await click('Incluir e indexar')
 await page.locator('.registro-topo .selo').getByText('Ativa',{exact:true}).waitFor({timeout:40000});await page.locator('[data-documento=Mudas]').getByText('No índice').waitFor()
 await page.getByRole('tab',{name:'Testar'}).click();await fill('Pergunta','Qual o prazo de revisão das mudas?');await click('Buscar trechos')
 const hit=page.getByText('O prazo de revisão das mudas é de quarenta dias.',{exact:true});await hit.waitFor()
 for(const [width,height] of [[390,850],[850,390],[800,850],[1920,1080],[1280,850]]){await page.setViewportSize({width,height});await hit.scrollIntoViewIfNeeded();await page.screenshot({path:`.local/tmp/rag81-${width}.png`});assert.ok(await sobra(page)<=0,'rolagem em '+width)}
 assert.deepEqual(await acessivel(page),[]);assert.deepEqual(errors,[]);console.log(name,'criada, indexada e recuperada nas cinco larguras')
}catch(e){console.log(errors,await browser.contexts()[0].pages()[0].getByRole('alert').allInnerTexts());await browser.contexts()[0].pages()[0].screenshot({path:'.local/tmp/falha81.png'});throw e}finally{await browser.close()}
