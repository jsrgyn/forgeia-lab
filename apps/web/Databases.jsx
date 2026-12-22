import React,{useState} from 'react'
export default function Databases({data,send}){
 const [engine,select]=useState('SQLite')
 const [result,show]=useState('')
 const t=data.templates[engine]
 function register(e){
   e.preventDefault()
   const f=new FormData(e.currentTarget)
   send('register',{...t,alias:f.get('alias'),sector:data.sector,default:f.has('default'),agents:f.getAll('agent'),timeout:Number(f.get('timeout'))})
 }
 async function run(op,alias,values={}){
   show('')
   const r=await send(op,{alias,values})
   if(r)show(JSON.stringify(r))
 }
 return <section><h2>Bancos de dados</h2>
 <p>Setor {data.sector} · alvos de laboratório fixos. Escrita indisponível.</p>
 <form onSubmit={register}>
 <label>Motor<select name="engine" value={engine} onChange={e=>select(e.target.value)}>{Object.keys(data.templates).map(x=><option key={x}>{x}</option>)}</select></label>
 <p>{data.drivers[engine][0]} · {data.drivers[engine][2]} · {['SQLite','PostgreSQL'].includes(engine)?'Conexão local':'Contrato isolado'}</p>
 <dl>{Object.entries(t).map(([k,v])=><div key={k}><dt>{k}</dt><dd>{String(v)||'—'}</dd></div>)}</dl>
 <label>Alias lógico<input name="alias" required/></label>
 <label>Prazo em segundos<input name="timeout" min="1" max="3" type="number" defaultValue="2"/></label>
 <label><input type="checkbox" name="default"/>Padrão do setor</label>
 {Object.entries(data.agents).map(([id,name])=><label key={id}><input type="checkbox" name="agent" value={id}/>Permitir a {name}</label>)}
 <button>Registrar perfil</button></form>
 <pre role="status">{result}</pre>
 {data.records.filter(x=>x.active).map(x=><article key={x.id}><h3>{x.alias} · {x.engine} {x.default?'· padrão':''}</h3>
 <button onClick={()=>run('test',x.alias)}>Testar conexão</button>
 {['SQLite','PostgreSQL'].includes(x.engine)&&<>
 <button onClick={()=>run('metadata',x.alias)}>Ver metadados</button>
 <form onSubmit={e=>{e.preventDefault();const f=new FormData(e.currentTarget);run('query',x.alias,{after:Number(f.get('after')),limit:Number(f.get('limit'))})}}>
 <label>Após ID<input name="after" type="number" min="0" defaultValue="0"/></label>
 <label>Linhas<input name="limit" type="number" min="1" max="20" defaultValue="5"/></label><button>Consultar amostra</button></form></>}
 <button onClick={()=>{show('');send('revoke',{id:x.id})}}>Revogar {x.alias}</button></article>)}
 </section>
}
