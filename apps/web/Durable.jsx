import React from 'react'
import {Field,Form} from './campos.jsx'
export default function Durable({data,send}){
 return <>
  <h2>Execução durável</h2>
  <p>Novas tarefas usam {data.engine}. Tarefas anteriores seguem no motor original até terminar.</p>
  <Form send={send} op="switch" title="Alterar para novas tarefas" confirm>
    <Field name="engine" label="Motor" options={['fila','durável']}/>
    <Field name="reason" label="Motivo"/>
  </Form>
  <h3>Drenagem e falhas</h3>
  {data.groups.length?data.groups.map(g=><p key={g.engine+g.state}>{g.engine} · {g.state} · {g.n}</p>):'Sem tarefas.'}
  <p>Para intervir em uma falha, abra a demanda e consulte as execuções.</p>
 </>
}
