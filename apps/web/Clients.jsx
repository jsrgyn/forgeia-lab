import React,{useState} from 'react'
export default function Clients({data,send}){
 const [value,show]=useState('')
 async function issue(e){
   e.preventDefault()
   const f=new FormData(e.currentTarget)
   show('')
   const result=await send('issue',{aud:f.get('aud'),name:f.get('name'),ttl:Number(f.get('ttl')),scopes:f.getAll('scope')})
   if(result)show(result.bearer)
 }
 return <section><h2>Clientes da API</h2>
   <p>O cliente herda seu projeto e apenas os escopos escolhidos. <a href="/api/v1/openapi.json">Contrato OpenAPI</a></p>
   <form onSubmit={issue}>
    <label>Destino<select name="aud"><option value="forgeia-v1">REST e GraphQL</option><option value="forgeia-mcp">MCP · read e opcionais propose e logs</option></select></label>
    <label>Cliente<input required name="name" placeholder="painel-local"/></label>
    <label>Validade em segundos<input required name="ttl" type="number" min="1" max="600" defaultValue="300"/></label>
    {data.scopes.map(x=><label key={x}><input type="checkbox" name="scope" value={x} defaultChecked={x==='read'}/>{x}</label>)}
    <button>Emitir acesso</button>
   </form>
   {value&&<details><summary>Exibir credencial temporária em local privado</summary>
    <input aria-label="Credencial temporária" readOnly value={value} onFocus={e=>e.target.select()}/>
    <button onClick={()=>show('')}>Ocultar e descartar</button></details>}
   {!data.records.length&&<p>Nenhum cliente com acesso.</p>}
   {data.records.map(x=><article key={x.client}>{x.name} · {x.aud} · {x.scopes.join(', ')} · {new Date(x.exp*1000).toLocaleTimeString('pt-BR')}
     <button onClick={()=>{show('');send('revoke',{client:x.client})}}>Revogar {x.name}</button></article>)}
   <h3>Propostas para revisão</h3>
   {!data.proposals.length&&<p>Nenhuma proposta pendente.</p>}
   {data.proposals.map(x=><p key={x.seq}>{x.proposal.kind} · {x.proposal.action} · {x.proposal.name} · Pendente</p>)}
 </section>
}
