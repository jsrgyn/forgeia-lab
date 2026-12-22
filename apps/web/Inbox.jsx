import React from 'react'
export default function Inbox({data,send}){
 function register(e){
   e.preventDefault()
   const f=new FormData(e.currentTarget)
   send('register',{agent:f.get('agent'),auto:f.has('auto')})
 }
 return <section><h2>Entrada de incidentes</h2>
 <p>Suporte · diagnóstico sem correção automática. O retorno usa consulta assinada de status.</p>
 <form onSubmit={register}>
 <label>Responsável<select name="agent"><option value="">Suporte humano</option>
 {Object.entries(data.agents).map(([k,v])=><option key={k} value={k}>{v}</option>)}</select></label>
 <label><input type="checkbox" name="auto"/>Abrir demanda de baixa prioridade para códigos de erro reconhecidos</label>
 <button>Registrar origem</button></form>
 {data.records.filter(x=>x.active).map(x=><article key={x.id}>
 <p>{x.id} · {data.agents[x.agent]||'Suporte'} · {x.auto?'Abertura automática':'Triagem humana'}</p>
 <button onClick={()=>send('queue',{id:x.id})}>{x.available?'Pausar fila':'Retomar fila'}</button>
 <button onClick={()=>send('manual',{id:x.id})}>Usar suporte humano</button>
 <button onClick={()=>send('revoke',{id:x.id})}>Revogar origem</button>
 </article>)}
 <h3>Recepções</h3>
 {data.items.map(x=><article key={x.id}><p>{x.component} · {x.summary} · {x.status} · {x.receipts} recebimento(s) · {x.code}</p>
 <details><summary>Rastreio</summary>{x.id} · {x.source}</details>
 {!x.code&&(x.source.startsWith('mail-')||data.records.some(r=>r.id===x.source&&r.active))&&<button onClick={()=>send('triage',{id:x.source,tracking:x.id})}>Autorizar diagnóstico</button>}
 </article>)}</section>
}
