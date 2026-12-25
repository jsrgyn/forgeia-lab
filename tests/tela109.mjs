// Etapa 109 · registrar esquema e consumidor, analisar e ler caminho, pontos sem prova e texto da migração.
import {start} from './ui.mjs'
const {browser,page,open,sizes,box,use,done,assert}=await start()
const n='Tela '+Date.now().toString(36).slice(-6)
const reg=(form,name,text,layer='extensão')=>use('Artefatos','Registrar artefato',[['Sistema',n],['Tipo',form],['Nome',name],['Camada',layer],['Conteúdo',text]])
try{
 await open('Rui','Impacto no ERP')
 await reg('esquema','base','CREATE TABLE cliente (codigo CHAR(4) PRIMARY KEY, nome VARCHAR(120));');await reg('exportação','Arquivo '+n,'cliente.nome[120]')
 await use('Planos','Analisar mudança de campo',[['Sistema',{label:n}],['Tabela','cliente'],['Campo','nome'],['Mudança','tamanho'],['Valor novo','200'],['Motivo','Nomes longos '+n]])
 const c=page.locator('section.evo article').filter({hasText:'Nomes longos '+n}).first();await c.waitFor()
 await c.getByText('Limite fixo de 120').waitFor();assert.ok((await c.locator('pre').innerText()).includes('MODIFY nome VARCHAR(200)'));await c.getByText(/Nenhum teste ligado/).waitFor()
 await page.getByRole('button',{name:'Fechar resultado'}).click();await c.scrollIntoViewIfNeeded();await page.screenshot({path:'.local/tmp/tela109a.png'});await sizes('tela109');await done('tela109')
}finally{await browser.close()}
