import React from 'react'
import {Field,Form} from './campos.jsx'
export default function Routing({data,send}){
 const options=data.profiles
 function create(op,d){
  const {first,second,scope,model,...rest}=d
  return send(op,{...rest,choices:[first,second].filter(Boolean),rules:scope&&model?{[scope]:[model]}:{}})
 }
 return <>
  <h2>IA · Políticas de seleção</h2>
  <p>Simulação em créditos locais. Sem saída de dados. Precedência {data.order.join(' → ')}</p>
  <details><summary>Nova política</summary>
   <Form send={create} op="create" title="Salvar política">
    <Field label="Nome" name="name"/><Field label="Modo" name="mode" options={data.modes}/>
    <Field label="Primeiro modelo" name="first" options={options}/><Field label="Alternativa" name="second" optional options={options}/>
    <Field label="Escopo preferencial" name="scope" optional options={data.order}/><Field label="Preferência" name="model" optional options={options}/>
    {Object.entries({budget:'Orçamento',quota:'Cota',quality:'Peso qualidade',cost:'Peso custo',latency:'Peso latência',timeout:'Tempo limite (s)'}).map(([name,label])=><Field key={name} {...{name,label}} type="number" value={name==='cost'?0:5}/>)}
   </Form>
  </details>
  {!data.records.length&&<p>Sem políticas.</p>}
  {data.records.slice().reverse().map(r=><details key={r.id}><summary>{r.name} · {r.mode} · {r.spent}/{r.budget}</summary>
   {['simulate','reserve'].map(op=><Form key={op} op={op} send={send} title={op==='simulate'?'Simular':'Reservar'} extra={{id:r.id}}>
    <Field label="Atividade" name="activity"/><Field label="Dados" name="data" options={['Restrita','Sintética']}/>
    <Field label="Sessão" name="session" options={options} optional/><Field label="Orquestrador" name="agent" options={options} optional/>
   </Form>)}
   {Object.keys(r.holds).map(hold=><Form key={hold} op="settle" title="Reconciliar" send={send} extra={{hold,id:r.id}}><Field label="Desfecho" name="outcome" options={['Sucesso','Falha','Timeout']}/></Form>)}
   <Form op="revoke" title="Revogar modelo" send={send} extra={{id:r.id}} confirm><Field label="Modelo" name="model" options={options.filter(x=>r.choices.includes(x.id))}/></Form>
  </details>)}
 </>
}
