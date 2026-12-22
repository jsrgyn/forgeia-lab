import React,{useState} from 'react'
export default function Integrations({data,send}){
 const [text,edit]=useState(JSON.stringify(data.examples[0],null,2))
 const [feedback,show]=useState('')
 async function install(e){
   e.preventDefault()
   const d=Object.fromEntries(new FormData(e.currentTarget))
   try{d.manifest=JSON.parse(text)}catch{return show('JSON inválido')}
   d.destination=data.destination
   d.quota=Number(d.quota)
   show('')
   await send('install',d)
 }
 async function run(op,alias,operation){
   show('')
   const result=await send(op,{alias,operation})
   if(result&&Object.keys(result).length)show(JSON.stringify(result))
 }
 return <section><h2>Central de integrações</h2>
   <p>Laboratório · {data.destination} · autenticação e respostas locais. Nenhum serviço externo conectado.</p>
   <details><summary>Manifesto JSON Schema</summary><pre>{JSON.stringify(data.schema,null,2)}</pre></details>
   <nav>{data.examples.map(x=><button key={x.name} onClick={()=>edit(JSON.stringify(x,null,2))}>Modelo {x.protocol}</button>)}</nav>
   <form onSubmit={install}>
    <label>Alias da instância<input name="alias" required pattern="[a-z][a-z0-9\-]{1,32}"/></label>
    <label>Conta lógica<input name="account" required/></label>
    <label>Setor autorizado<select name="sector">{data.sectors.map(x=><option key={x}>{x}</option>)}</select></label>
    <label>Cota por versão<input type="number" min="1" max="1000" defaultValue="30" name="quota"/></label>
    <label style={{width:'100%'}}>Definição sem credenciais<textarea value={text} onChange={e=>edit(e.target.value)} rows="12"/></label>
    <button>Instalar desativada</button>
   </form>
   <p role="status">{feedback}</p>
   {data.records.map(x=><section key={x.alias}><h3>{x.alias} · {x.definition.protocol} {x.definition.version}</h3>
    <p>{x.sector} · {x.account} · {x.used}/{x.quota} · {x.definition.auth}</p>
    <nav><button onClick={()=>run('rotate',x.alias)}>Rotacionar e suspender</button>
    <button onClick={()=>run('revoke',x.alias)}>Revogar</button></nav>
    {Object.entries(x.operations).map(([key,op])=><div key={key}><strong>{key}</strong> · {op.state} · {op.health||'Sem verificação atual'}
      {op.read&&op.state!=='Revogada'&&<nav>
       <button onClick={()=>run('test',x.alias,key)}>Testar conexão</button>
       <button disabled={op.state!=='Testada'} onClick={()=>run('publish',x.alias,key)}>Publicar leitura</button>
       <button disabled={op.state!=='Publicada'} onClick={()=>run('call',x.alias,key)}>Consultar por alias</button></nav>}</div>)}
   </section>)}
 </section>
}
