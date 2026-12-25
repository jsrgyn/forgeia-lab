// Etapa 86 · transferência assinada: Ana exporta um documento na Aurora, Bia vê a prévia na Boreal e Eva (autoria) importa; pacote adulterado é recusado.
import {start} from './ui.mjs'
import {readFileSync} from 'node:fs'
const {browser,page,open,sizes,done,assert}=await start()
const A='Transferência de conhecimento'
const form=name=>page.getByRole('form',{name,exact:true})
// Espaços ao final são JSON válido e fazem o pacote passar do limite geral de 8 KB.
const file=text=>({name:'pacote.json',mimeType:'application/json',buffer:Buffer.from(text+' '.repeat(9000))})
const show=async name=>{const s=page.locator('summary').filter({hasText:new RegExp('^'+name+'$')});if(!await form(name).isVisible())await s.click()}
try{
 await open('Ana',A)
 await show('Gerar pacote')
 const docs=form('Gerar pacote').getByRole('group',{name:'Documentos'}).getByRole('checkbox')
 const slug=await docs.last().getAttribute('value')
 await docs.last().check()
 const [dl]=await Promise.all([page.waitForEvent('download'),form('Gerar pacote').getByRole('button').click()])
 const pack=readFileSync(await dl.path(),'utf8'),p=JSON.parse(pack)
 assert.deepEqual(Object.keys(p).sort(),['content','env','sha256','signature'])
 const body=JSON.parse(Buffer.from(p.content,'base64').toString()).body
 assert.equal(body.documentos.length,1);assert.equal(body.documentos[0].slug,slug)
 console.log('Pacote assinado com',slug,pack.length,'caracteres')
 await sizes('transfer86')
 await open('Bia',A)
 await show('Prévia do pacote')
 const raw=Buffer.from(p.content,'base64').toString()
 await form('Prévia do pacote').getByLabel('Arquivo do pacote').setInputFiles(file(JSON.stringify({...p,content:Buffer.from(raw.replace('Aurora','Aurorb')).toString('base64')})))
 await form('Prévia do pacote').locator('button').click()
 await page.getByText(/Pacote inválido|Assinatura inválida/).first().waitFor()
 await form('Prévia do pacote').getByLabel('Arquivo do pacote').setInputFiles(file(pack))
 await form('Prévia do pacote').locator('button').click()
 const result=page.getByRole('status',{name:'Resultado'})
 await result.getByText(slug).waitFor()
 await show('Importar tipo selecionado')
 await form('Importar tipo selecionado').getByLabel('Arquivo do pacote').setInputFiles(file(pack))
 await form('Importar tipo selecionado').getByLabel('Tipo').selectOption('documentos')
 await form('Importar tipo selecionado').locator('button').click()
 await page.getByText('Somente a autoria do projeto cria rascunhos editoriais').waitFor()
 // A autora da Boreal importa; o documento chega em revisão.
 await open('Eva',A)
 await show('Importar tipo selecionado')
 await form('Importar tipo selecionado').getByLabel('Arquivo do pacote').setInputFiles(file(pack))
 await form('Importar tipo selecionado').getByLabel('Tipo').selectOption('documentos')
 await form('Importar tipo selecionado').locator('button').click()
 await result.getByText(/rascunho ou revisão/).waitFor()
 assert.match(await page.getByRole('region',{name:'Tabela'}).last().innerText(),new RegExp(slug))
 await done('tela86')
}finally{await browser.close()}
