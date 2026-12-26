import React,{useState} from 'react'
import {Field,Form} from './campos.jsx'

export default function Designer({data,send}){
 const [nodes,set]=useState([])
 const [list,toggle]=useState(false)
 const [edit,select]=useState(null)
 const current=nodes.find(n=>n.id===edit)||{}
 function add(_,fields){
   const node={...fields,after:(fields.after||'').split(',').map(x=>x.trim()).filter(Boolean)}
   set(edit?nodes.map(n=>n.id===edit?node:n):[...nodes,node])
   select(null)
 }
 return <>
  <h3>Designer</h3>
  <button aria-pressed={list} onClick={()=>toggle(!list)}>{list?'Ver diagrama':'Ver lista'}</button>
  {!nodes.length?<p>Adicione uma etapa para iniciar.</p>:<ol style={list?{}:{display:'flex',flexWrap:'wrap',gap:12,listStyle:'none'}}>
   {nodes.map(n=><li key={n.id}><button onClick={()=>select(n.id)}>{n.after.join(' + ')||'Início'} → {n.id} · {n.kind} · {n.owner}</button></li>)}
  </ol>}
  <Form key={edit||nodes.length} send={add} op="add" title={edit?'Salvar etapa':'Adicionar etapa'}>
   <Field label="Código da etapa" name="id" value={current.id}/>
   <Field label="Tipo de etapa" name="kind" options={data.types} value={current.kind}/>
   <Field label="Depende de (códigos por vírgula)" name="after" optional value={current.after?.join(',')}/>
   <Field label="Responsável" name="owner" options={data.people} value={current.owner}/>
   <Field label="Liberação" name="release" options={['Humano','Líder','Orquestrador']} value={current.release||'Humano'}/>
   <Field label="Risco" name="risk" options={['Baixo','Alto']} value={current.risk||'Alto'}/>
   <details><summary>Condições, prazos e vínculos</summary>
    <Field label="Substituto" name="substitute" options={data.people} optional value={current.substitute}/>
    <Field label="Calendário" name="calendar" options={['Úteis','Corridos']} optional value={current.calendar}/>
    {Object.entries({deadline:'Prazo em horas',priority:'Prioridade',minimum:'Prioridade mínima',quorum:'Quórum',returns:'Limite de devoluções'}).map(([name,label])=><Field key={name} {...{name,label}} type="number" value={current[name]} optional/>)}
    {Object.entries({queue:'Fila',event:'Evento',documents:'Documentos',memory:'Memória',policy:'ID da política',skill:'ID da skill',tool:'ID da ferramenta'}).map(([name,label])=><Field key={name} {...{name,label}} value={current[name]} optional/>)}
   </details>
  </Form>
  <Form op="simulate" title="Simular processo" send={send} extra={{nodes}}><Field name="name" label="Nome do processo"/></Form>
  <h3>Versões e fila de aprovação</h3>
  {!data.records.length&&<p>Sem processos.</p>}
  {data.records.slice().reverse().map(r=><details key={r.id}><summary>{r.name} · v{r.version} · {r.status}</summary>
    <p>{r.waves.map(group=>group.join(' + ')).join(' → ')}</p>
    {r.delivery&&<><p><del>{r.previous}</del> <ins>{r.delivery}</ins></p><p>{r.fingerprint}</p>
      {r.past.map((e,i)=><p key={i}>{e.actor} · {e.node} · {e.op} · {e.evidence}</p>)}</>}
    {['Simulado','Publicado','Ativo'].includes(r.status)&&<Form send={send} confirm extra={{id:r.id}} op={{Simulado:'publish',Publicado:'activate',Ativo:'start'}[r.status]} title={{Simulado:'Publicar',Publicado:'Ativar',Ativo:'Iniciar'}[r.status]}>
     {r.status==='Ativo'&&<Field name="delivery" label="Entrega"/>}
    </Form>}
    {r.status==='Aberta'&&<>
     {r.queue.map(n=><section key={n.id}><p>{n.id} · {n.kind} · {n.queue} · {n.owner} · {n.release} · {r.deadlines[n.id]}</p>
       {[n.release!=='Humano'||n.kind==='Distribuir'?['distribute','Distribuir']:['approve','Aprovar'],['return','Devolver'],['reject','Rejeitar'],['escalate','Escalonar']].map(([op,title])=><Form key={op} {...{op,title,send}} extra={{id:r.id,node:n.id,fingerprint:r.fingerprint}} confirm><Field name="evidence" label="Evidência ou motivo"/></Form>)}
     </section>)}
     {r.author===data.actor&&['change','cancel'].map(op=><Form key={op} {...{op,send}} extra={{id:r.id,fingerprint:r.fingerprint}} title={op==='change'?'Alterar entrega':'Cancelar'} confirm><Field name="evidence" label={op==='change'?'Nova entrega':'Motivo'}/></Form>)}
    </>}
  </details>)}
 </>
}
