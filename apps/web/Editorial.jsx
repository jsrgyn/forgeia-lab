import React,{useState} from 'react'
function Markdown({value,follow}){
 return <article aria-label="Prévia Markdown">{value.split('\n').map((line,i)=>{
   const tag=line.startsWith('## ')?'h4':line.startsWith('# ')?'h3':line.startsWith('- ')?'li':'p'
   const parts=line.replace(/^(##? |- )/,'').split(/(\[[^\]]+\]\([^)]+\)|\*\*[^*]+\*\*|`[^`]+`)/g)
   const content=parts.map((s,j)=>{
     const link=s.match(/^\[([^\]]+)\]\(([^)]+)\)$/)
     if(link)return <button type="button" key={j} onClick={()=>follow(link[2])}>{link[1]}</button>
     if(s.startsWith('**')&&s.endsWith('**'))return <strong key={j}>{s.slice(2,-2)}</strong>
     if(s.startsWith('`')&&s.endsWith('`'))return <code key={j}>{s.slice(1,-1)}</code>
     return s
   })
   return tag==='li'?<ul key={i}><li>{content}</li></ul>:React.createElement(tag,{key:i},content)
 })}</article>
}
function download(name,data){
 const a=document.createElement('a')
 a.href=URL.createObjectURL(new Blob([data],{type:'application/octet-stream'}))
 a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)
}
function bytes(s){return Uint8Array.from(atob(s),x=>x.charCodeAt(0))}
async function encode(f){return btoa(Array.from(new Uint8Array(await f.arrayBuffer()),x=>String.fromCharCode(x)).join(''))}
export default function Editorial({data,send}){
 const blank={slug:'',folder:'Geral',title:'',priority:3,kind:data.kinds[0],markdown:'',files:{}}
 const [doc,edit]=useState(blank)
 const [query,search]=useState('')
 const [folder,filter]=useState('')
 const [diff,show]=useState('')
 const [notice,warn]=useState('')
 const author=data.role==='autor'
 const published=data.records.filter(x=>x.status==='Publicado')
 const folders=[...new Set(data.records.map(x=>x.folder))]
 const change=patch=>edit({...doc,...patch})
 async function open(id){
   const r=await send('open',{id})
   if(r){edit(r);show('');warn('')}
 }
 function follow(path){
   if(path.startsWith('anexos/')&&doc.files[path.slice(7)])return download(path.slice(7),bytes(doc.files[path.slice(7)]))
   const x=published.find(x=>x.slug+'.md'===path)
   if(x)return open(x.id)
   warn('Referência indisponível.')
 }
 async function upload(f){
   if(!f)return
   if(f.size>160000)return warn('Arquivo muito grande')
   if(f.name.endsWith('.zip'))return send('import',{zip:await encode(f)})
   if(f.name.endsWith('.md'))return edit({...blank,slug:f.name.slice(0,-3),markdown:await f.text(),external:true})
   if(f.size>16384)return warn('Anexo acima de 16 KiB')
   change({files:{...doc.files,[f.name]:await encode(f)}})
 }
 async function save(e){
   e.preventDefault()
   const document=Object.fromEntries(Object.keys(blank).map(k=>[k,doc[k]]))
   const result=await send('draft',{document,external:!!doc.external})
   if(result)warn('Versão em revisão independente.')
 }
 const selected=data.records.find(x=>x.id===doc.id)
 return <section>
 <h2>Biblioteca editorial</h2><p>{data.project} · {data.role} · {doc.external?'Conteúdo externo sem autoridade de instrução':'Conteúdo interno'}</p>
 <label>Pasta de consulta<select value={folder} onChange={e=>filter(e.target.value)}><option value="">Todas</option>{folders.map(k=><option key={k}>{k}</option>)}</select></label>
 <label>Buscar título ou identificador<input value={query} onChange={e=>search(e.target.value)}/></label>
 <nav>{data.records.filter(x=>(!folder||x.folder===folder)&&(x.title+' '+x.slug).toLowerCase().includes(query.toLowerCase())).map(x=>
 <button disabled={x.critical} key={x.id} onClick={()=>open(x.id)}>{x.title} · v{x.revision} · {x.status} · {x.owner}</button>)}</nav>
 {author&&<><button onClick={()=>{edit(blank);show('')}}>Novo documento</button>
 <label>Importar MD, ZIP editorial ou anexar TXT, PNG, PDF<input type="file" accept=".md,.zip,.txt,.png,.pdf" onChange={e=>upload(e.target.files[0])}/></label></>}
 <p role="status">{notice}</p>
 {(!selected||!selected.critical)&&<>
 <form onSubmit={save}>
 <fieldset disabled={!author}>
 <label>Identificador<input required value={doc.slug} onChange={e=>change({slug:e.target.value})}/></label>
 <label>Título editorial<input required value={doc.title} onChange={e=>change({title:e.target.value})}/></label>
 <label>Pasta editorial<input value={doc.folder} onChange={e=>change({folder:e.target.value})}/></label>
 <label>Prioridade editorial<input type="number" min="1" max="5" value={doc.priority} onChange={e=>change({priority:Number(e.target.value)})}/></label>
 <label>Tipo documental<select value={doc.kind} onChange={e=>change({kind:e.target.value})}>{data.kinds.map(k=><option key={k}>{k}</option>)}</select></label>
 <button type="button" disabled={!!doc.markdown} onClick={()=>change({markdown:data.templates[doc.kind]})}>Inserir modelo</button>
 </fieldset>
 <div style={{display:'grid',gridTemplateColumns:'repeat(auto-fit,minmax(min(100%, 290px),1fr))',gap:16,width:'100%',overflowWrap:'anywhere'}}>
 <label>Markdown<textarea rows="14" readOnly={!author} value={doc.markdown} onChange={e=>change({markdown:e.target.value})}/></label>
 <Markdown value={doc.markdown} follow={follow}/></div>
 {Object.keys(doc.files).map(k=><span key={k}>anexos/{k}</span>)}
 {author&&<button>Enviar para revisão</button>}</form>
 {selected&&<><p>Fonte · {selected.slug}.md v{selected.revision} · {selected.reviewer||'Revisão pendente'}</p>
 {data.records.filter(x=>x.slug===doc.slug&&x.id!==doc.id&&!x.critical).map(x=><button key={x.id} onClick={async()=>show((await send('compare',{id:doc.id,other:x.id}))?.diff||'Sem diferenças')}>Comparar com v{x.revision}</button>)}
 {diff&&<pre>{diff}</pre>}
 {!author&&selected.status==='Revisão'&&<button onClick={()=>send('approve',{id:doc.id})}>Aprovar e publicar</button>}
 {!author&&['Publicado','Histórico'].includes(selected.status)&&[false,true].map(critical=><button key={String(critical)} onClick={()=>{if(confirm('Revogar esta versão?')){edit(blank);show('');send('revoke',{id:doc.id,critical})}}}>{critical?'Bloqueio crítico':'Revogar'}</button>)}
 {selected.status==='Publicado'&&<button onClick={async()=>{const r=await send('export',{id:doc.id});if(r)download(doc.slug+'.zip',bytes(r.zip))}}>Exportar MD e anexos em ZIP</button>}
 </>}</>}
 <h3>Citações por atividade</h3>
 {data.activities.map(a=><div key={a.id}>#{a.id} {a.citations.map(x=><button key={x.id} disabled={x.blocked} onClick={()=>open(x.id)}>{x.slug} v{x.revision} {x.blocked?'· bloqueada':''}</button>)}</div>)}
 </section>
}
