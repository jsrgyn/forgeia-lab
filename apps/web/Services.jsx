import React,{useState} from 'react'
export default function Services({data,send}){
 const [provider,set]=useState('Trello')
 const [page,show]=useState(null)
 const [query,search]=useState('')
 const [wiki,choose]=useState('manual')
 const records=data.records.filter(x=>x.provider===provider)
 const browse=async offset=>show(await send('browse',{provider,offset,query,wiki}))
 return <section><h2>Serviços e Git</h2>
 <p>Contratos locais · sem publicação externa ou gastos. Para testar o Git bare local consulte a etapa 46.</p>
 <label>Serviço<select name="provider" value={provider} onChange={e=>{set(e.target.value);show(null);search('')}}>{data.providers.map(k=><option key={k}>{k}</option>)}</select></label>
 {provider==='Wiki'&&<label>Fonte<select value={wiki} onChange={e=>{choose(e.target.value);show(null)}}><option>manual</option><option>operacao</option></select></label>}
 <label>Busca<input value={query} onChange={e=>search(e.target.value)}/></label>
 <button onClick={()=>browse(0)}>Consultar contrato</button>
 {page&&<><h3>{page.edition} · {page.version}</h3>
 {page.items.map(x=><article key={x.key}>{x.title} · {x.source} · {provider.endsWith('Ads')?'Cliques ':''}{String(x.value)}
 {data.canImport&&['Trello','GLPI'].includes(provider)&&<button onClick={()=>send('sync',{provider,key:x.key})}>Sincronizar {x.key}</button>}</article>)}
 {page.next!==null&&<button onClick={()=>browse(page.next)}>Próxima página</button>}</>}
 {['GitHub','Forgejo'].includes(provider)&&<form onSubmit={e=>{
   e.preventDefault()
   const d=Object.fromEntries(new FormData(e.currentTarget))
   send('link',{...d,provider,branch:'tarefa/'+d.code})
 }}><label>Demanda<input name="code" required/></label><label>SHA do ensaio<input name="sha" required/></label>
 <button>Propor PR local</button></form>}
 {records.map(x=><article key={x.id}>{x.external||x.sha} · {x.code} · {x.status}
 {x.external&&<><button onClick={()=>send('sync',{provider,key:x.external,revision:2})}>Buscar revisão 2</button>
 {x.comment?<p>{x.comment.path} · retorno local registrado</p>:<button onClick={()=>send('comment',{provider,key:x.external})}>Registrar retorno</button>}
 {x.status==='Conflito'&&['local','externo'].map(choice=><button key={choice} onClick={()=>send('resolve',{provider,key:x.external,choice})}>Manter {choice}</button>)}</>}
 </article>)}
 </section>
}
