// Etapa 115 · publicar, revisar, exportar, prever, importar em outra organização, mapear e ativar pela tela.
import {start} from './ui.mjs'
const {browser,page,open,sizes,box,use,done,assert}=await start()
const A='Catálogo de recursos',card=(n,s)=>page.locator('section.evo > details').filter({has:page.locator(':scope > summary',{hasText:s})}).locator('article').filter({has:page.locator('h4',{hasText:n})}).first()
const shut=()=>page.getByRole('button',{name:'Fechar resultado'}).click().catch(()=>{}),tag=Date.now().toString(36).slice(-5)
try{
 // Um processo próprio desta rodada é preparado pelo Designer do serviço (tests/preparo115.py).
 const {execFileSync}=await import('node:child_process'),name=execFileSync('sh',['-c',`. ./engine.sh; cat tests/lib88.py tests/preparo115.py | docker exec -i -e TAG=${tag} forgeia33-simulation-api-1 python -B -`],{encoding:'utf8'}).trim()
 await open('Ana',A);await box('Publicar');await use('Publicar','Publicar no catálogo',[['Recurso aprovado',{label:'Processo · '+name}],['Para que serve','Conferir a entrega com evidência'],['Licença','MIT'],['O que mudou','Primeira versão']]);await shut()
 await box('Recursos');await card(name,'Recursos').getByText('v1 · Em revisão').waitFor();assert.equal(await card(name,'Recursos').getByText('Revisar versão').count(),0)
 await open('Carla',A);await box('Recursos');await use(card(name,'Recursos'),'Revisar versão 1',[['Decisão','aprovar'],['Observação','Conferido']]);await shut()
 await open('Ana',A);const s=await box('Pacote');await s.getByText('Exportar pacote',{exact:true}).first().click();await s.getByRole('checkbox',{name,exact:true}).check()
 const [d]=await Promise.all([page.waitForEvent('download'),s.getByRole('form',{name:'Exportar pacote'}).locator('button').last().click()]);const zip=await d.path();assert.match(d.suggestedFilename(),/\.zip$/);await shut()
 const file={name:'catalogo.zip',mimeType:'application/zip',buffer:(await import('node:fs')).readFileSync(zip)}
 await open('Bia',A);await use('Pacote','Prévia do pacote',[['Arquivo ZIP',file]]);await page.getByText('criar em revisão').first().waitFor();await page.screenshot({path:'.local/tmp/tela115-previa.png'});await shut()
 await use('Pacote','Importar para revisão',[['Arquivo ZIP',{...file,buffer:Buffer.from('lixo')}]]);await page.getByText(/Pacote recusado/).first().waitFor()
 await use('Pacote','Importar para revisão',[['Arquivo ZIP',file]]);await shut()
 await open('Ivo',A);await box('Recursos');await use(card(name,'Recursos'),'Revisar versão 1',[['Decisão','aprovar'],['Observação','Conferido']]);await shut()
 await open('Bia',A);await box('Recursos');await use(card(name,'Recursos'),'Ativar versão 1',[['Escopo','QA'],['Pessoa para QA','Ivo']]);await shut();await box('Ativações');await card(name,'Ativações').getByText('ativo para novas execuções').waitFor()
 await card(name,'Ativações').scrollIntoViewIfNeeded();await sizes('tela115');await use(card(name,'Ativações'),'Retirar',[['Motivo','Fim do ensaio']]);await done('tela115')
}catch(e){console.log(await page.getByRole('alert').allTextContents());await page.screenshot({path:'.local/tmp/tela115-erro.png'});throw e}finally{await browser.close()}
