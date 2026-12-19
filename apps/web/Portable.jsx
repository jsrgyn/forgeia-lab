import React,{useState} from 'react'

export default function Portable({data,send}){
 const [roots,select]=useState([])
 const [preview,show]=useState(null)
 const [type,filter]=useState('')
 const [status,notify]=useState('')
 const items=data.records
 function change(next){select(next);show(null);notify('')}
 function branch(root){
   const selected=new Set([root])
   let previous=0
   while(previous!==selected.size){
     previous=selected.size
     for(const item of items){
       if(['Estrutura','Vínculos'].includes(item.type)&&item.requires.some(id=>selected.has(id)))selected.add(item.id)
     }
   }
   change([...new Set([...roots,...selected])])
 }
 async function download(){
   const grant=await send('export',{roots,review:preview.review})
   if(!grant)return
   const result=await send('download',grant)
   if(!result)return
   const url=URL.createObjectURL(new Blob([Uint8Array.from(atob(result.zip),x=>x.charCodeAt(0))],{type:'application/zip'}))
   const a=document.createElement('a')
   a.href=url;a.download='forgeia-config.zip';a.click()
   setTimeout(()=>URL.revokeObjectURL(url),10000)
   change([]);notify('ZIP emitido. Atualize o módulo para conferir a auditoria.')
 }
 return <section><h2>Portabilidade · Exportar</h2>
   <p>Organização e projeto {data.project} · altere o perfil para trocar o escopo autorizado. Escolha unidades e setores em Estrutura.</p>
   <label>Tipo de configuração<select value={type} onChange={e=>filter(e.target.value)}>
     <option value="">Todos</option>{data.types.map(t=><option key={t}>{t}</option>)}
   </select></label>
   <nav><button onClick={()=>change(items.map(x=>x.id))}>Selecionar tudo</button>
     <button onClick={()=>change([])}>Limpar seleção</button></nav>
   {items.filter(x=>!type||x.type===type).map(x=><div key={x.id}><label>
     <input type="checkbox" checked={roots.includes(x.id)} onChange={e=>change(e.target.checked?[...roots,x.id]:roots.filter(k=>k!==x.id))}/>
     {x.type} · {x.label} · v{x.version} · {x.sensitivity}
   </label>
   {x.type==='Estrutura'&&<button onClick={()=>branch(x.id)}>Incluir ramo · {x.label}</button>}
   </div>)}
   <p>Sem histórico de tarefas, contas de serviço, dados de clientes ou credenciais. Tipos sem registros: {data.types.filter(t=>!items.some(x=>x.type===t)).join(', ')}</p>
   <button disabled={!roots.length} onClick={async()=>show(await send('preview',{roots}))}>Conferir dependências</button>
   {preview&&<>
     <h3>{preview.included.length} configurações · {preview.omitted.length} omitidas</h3>
     <ul>{Object.entries(preview.counts).map(([k,n])=><li key={k}>{k} · {n}</li>)}</ul>
     <details><summary>Dependências e omissões</summary>{items.map(x=><p key={x.id}>{x.label} · {roots.includes(x.id)?'Selecionado':preview.included.includes(x.id)?'Dependência':'Omitido'} · {x.sensitivity}</p>)}</details>
     <button onClick={download}>Exportar ZIP assinado</button>
   </>}
   <p role="status">{status}</p>
 </section>
}
