import React from 'react'
import {Field,Form} from './campos.jsx'
import {Operacao} from './Colecao.jsx'
const MOTOR={fila:'Fila simples','durável':'Durável: retoma do ponto em que parou'}
export default function Durable({data,send}){
 return <section>
  <h2>Execução durável</h2>
  <p>Novas tarefas usam {data.engine}. Tarefas anteriores seguem no motor original até terminar.</p>
  <Operacao titulo="Trocar o motor" op="switch" principal><Form send={send} op="switch" title="Alterar para novas tarefas" confirm="Só as tarefas criadas a partir de agora usam o motor escolhido.">
    <Field name="engine" label="Motor" options={Object.entries(MOTOR).map(([id,name])=>({id,name}))} value={data.engine}/><Field name="reason" label="Motivo"/></Form></Operacao>
  <h3>Tarefas por situação</h3>
  {data.groups.length?<ul>{data.groups.map(g=><li key={g.engine+g.state}>{g.engine} · {g.state} · {g.n}</li>)}</ul>:<p>Sem tarefas.</p>}
  <p>Para intervir em uma falha, abra a demanda e consulte as execuções.</p>
 </section>
}
