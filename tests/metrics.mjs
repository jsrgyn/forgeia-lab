import assert from 'node:assert/strict'
import {dashboard,day,published} from '../apps/web/metrics.mjs'
const start='2026-12-14T02:30:00Z'
assert.equal(day(start),'2026-12-13')
const sequence=(code,actions)=>actions.map((action,i)=>({
  code,version:i+1,action,role:'QA',state:action==='Publicar'?published:'QA',
  utc:new Date(Date.parse(start)+i*3600000).toISOString(),
  content:{regras:'teste',dependencias:[],responsavel:'Eva',prioridade:'Alta'}
}))
const data={items:{
  D11:sequence('D11',['Criar','Devolver','Integrar','Devolver','Integrar','Aprovar','Publicar']),
  D12:sequence('D12',['Criar','Aprovar'])},
  options:{D11:{},D12:{}},jobs:[],defects:[7,8].map(h=>({code:'D11',utc:new Date(Date.parse(start)+h*3600000).toISOString()}))}
const find=(label,filters={})=>dashboard(data,filters).cards.find(c=>c.label===label)
assert.equal(find('Retrabalho de QA').value,'50%')
assert.equal(find('Retrabalho de QA').n,2)
assert.deepEqual(find('Retrabalho de QA').list.map(r=>r.code),['D11'])
assert.equal(find('Retrabalho de QA',{to:'2026-12-13'}).value,'Sem dados')
assert.equal(find('Retrabalho de QA',{from:'2026-12-14',to:'2026-12-14'}).value,'50%')
assert.equal(find('Criação até publicação').value,'6 h')
assert.equal(find('Espera por aprovação').value,'2 h')
assert.equal(find('Semana de 14/12/2026').value,1)
assert.equal(find('Defeitos pós-versão').value,2)
assert.equal(find('Defeitos pós-versão').list.length,1)
assert.equal(find('Com atividade',{owner:'Ana'}).value,0)
console.log('Fuso, janela, semana, médias, QA distinto, amostra vazia, responsável e defeitos OK')
