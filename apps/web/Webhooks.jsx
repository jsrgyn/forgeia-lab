import React,{useState} from 'react'
export default function Webhooks({data,send}){
 const [fields,choose]=useState(['code'])
 function subscribe(e){
   e.preventDefault()
   send('subscribe',{...Object.fromEntries(new FormData(e.currentTarget)),sector:data.sector,fields,destination:'local:reference'})
 }
 return <section><h2>Webhooks de saída</h2>
 <p>Receptor de referência local · {data.sector} · CloudEvents v1</p>
 <form onSubmit={subscribe}>
 <label>Evento<select name="action">{data.events.map(x=><option key={x}>{x}</option>)}</select></label>
 <label>Prioridade<select name="priority">{['*','Alta','Média','Baixa'].map(x=><option key={x}>{x}</option>)}</select></label>
 {Object.entries(data.fields).map(([k,v])=><label key={k}><input type="checkbox" checked={fields.includes(k)} onChange={e=>choose(e.target.checked?[...fields,k]:fields.filter(x=>x!==k))}/>{v}</label>)}
 <p>Prévia dos dados · {JSON.stringify(Object.fromEntries(fields.map(k=>[data.fields[k],{code:'D00',state:'Teste',version:1}[k]])))}</p>
 <button disabled={!fields.length}>Criar assinatura</button></form>
 {!data.records.some(x=>x.active)&&<p>Nenhuma assinatura.</p>}
 {data.records.filter(x=>x.active).map(x=><article key={x.id}>{x.action} · {x.priority} · {x.id.slice(0,8)}
 <button onClick={()=>send('test',{id:x.id})}>Enfileirar teste</button>
 <button onClick={()=>send('rotate',{id:x.id})}>Rotacionar segredo</button>
 <button onClick={()=>send('pause',{id:x.id})}>Encerrar assinatura</button></article>)}
 <h3>Entregas e falhas</h3>
 {!data.jobs.length&&<p>Nenhuma entrega.</p>}
 {data.jobs.map(x=><article key={x.id}>{x.sub.slice(0,8)} · {x.event.action} · {x.status} · {x.tries} tentativa(s) · {x.code??'—'}
 <details><summary>Envelope</summary><pre>{JSON.stringify(x.event,null,2)}</pre></details>
 {x.status!=='Entregue'&&data.records.some(s=>s.active&&s.id===x.sub)&&<>
 {x.due>0&&<p>Disponível a partir de {new Date(x.due*1000).toLocaleTimeString('pt-BR')}</p>}
 <button onClick={()=>send(x.status==='Falha'?'retry':'dispatch',{id:x.id})}>{x.status==='Falha'?'Reenfileirar':'Enviar agora'}</button></>}</article>)}
 </section>
}
