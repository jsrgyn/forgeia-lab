import React from 'react'
import {Field,Form} from './campos.jsx'
export default function Coordination({data,send}){
 return <>
  <h2>Coordenação</h2>
  <Form op="create" title="Enfileirar" send={send}>
   <Field label="Demanda" name="code" options={data.codes}/><Field label="Competência" name="function" options={['Analista','Programador']}/>
   <Field label="Prioridade" name="priority" type="number" value="3"/><Field label="Prazo em minutos" name="minutes" type="number" value="60"/>
   <Field label="Política" name="policy" options={data.policies}/><Field label="Dependência" name="dependency" options={data.records} optional/>
   <Field label="Vaga" name="emergency" options={[{id:'false',name:'Comum'},{id:'true',name:'Emergência'}]}/>
  </Form>
  <h3>Caixa de mensagens</h3>
  {!data.records.length&&<p>Sem delegações.</p>}
  {data.records.map(r=><p key={r.id}><a href={'#task-'+r.id}>{r.name}</a> · {r.messages.at(-1).summary} · {r.status}</p>)}
  {data.records.map(r=><details key={r.id} id={'task-'+r.id}><summary>{r.name} · {r.status}</summary>
   <p>{r.context} · {r.steps} passos · {r.credits} créditos sintéticos</p>
   {r.messages.map((m,i)=><p key={i}>{m.summary} · {data.agents.find(a=>a.id===m.recipient)?.name||m.recipient}</p>)}
   {Object.entries({claim:'Atribuir',delegate:'Delegar',pause:'Pausar',transfer:'Transferir',resume:'Retomar',fail:'Informar falha',doubt:'Solicitar regra',escalate:'Escalar',deliver:'Entregar'}).map(([op,title])=><Form key={op} {...{op,title,send}} extra={{id:r.id}}>
    {['claim','delegate','transfer'].includes(op)&&<Field label="Destinatário" name="target" options={data.agents.filter(a=>a.function===r.function)}/>}
    {op==='deliver'&&<Field label="Evidência" name="evidence"/>}
   </Form>)}
  </details>)}
 </>
}
