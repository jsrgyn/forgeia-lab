import React,{useState} from 'react'

export default function Portable({data,send,navigate}){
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
 return <section><button onClick={()=>navigate("Biblioteca editorial")}>Assistente ZIP editorial</button><ImportPanel send={send}/><h2>Portabilidade · Exportar</h2>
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

function ImportPanel({send}){
 const [zip,file]=useState('')
 const [choices,choose]=useState({})
 const [bindings,bind]=useState({})
 const [plan,set]=useState()
 const [stale,invalidate]=useState(true)
 const [history,list]=useState([])
 const [status,notice]=useState('')
 const call=(op,extra={})=>send('promote',{op,...extra})
 async function read(e){
   const f=e.target.files[0]
   set(null);choose({});bind({});file('');invalidate(true)
   if(!f||f.size>2000000)return notice('Selecione um ZIP de até 2 MB.')
   const reader=new FileReader()
   reader.onload=()=>file(reader.result.split(',')[1])
   reader.readAsDataURL(f)
 }
 async function preview(){
   const r=await call('preview',{zip,choices,bindings})
   if(r){set(r);invalidate(false);notice('Confira o plano e o destino.')}
 }
 function change(id,attrs){
   choose({...choices,[id]:{...choices[id],...attrs}});invalidate(true)
 }
 async function apply(){
   if(!confirm('Aprovar plano '+plan.approval+' para '+plan.destination+' na revisão '+plan.revision+'?'))return
   const result=await call('apply',{zip,choices,bindings,approval:plan.approval,confirm:true})
   if(result){notice(result.repeated?'Versão já registrada':'Versão armazenada · '+result.count+' objetos inativos');invalidate(true)}
 }
 async function restore(item){
   if(!confirm('Restaurar a configuração importada da versão '+item.seq+'?'))return
   const r=await call('restore',{seq:item.seq,approval:item.approval})
   if(r){list([]);invalidate(true);notice('Versão restaurada · '+r.count+' objetos')}
 }
 async function reexport(){
   const r=await call('export')
   if(!r)return
   const a=document.createElement('a')
   a.href=URL.createObjectURL(new Blob([Uint8Array.from(atob(r.zip),x=>x.charCodeAt(0))],{type:'application/zip'}))
   a.download='reexportacao.zip';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),10000)
   invalidate(true)
 }
 return <details><summary>Importar e comparar ZIP</summary>
   <p>Configurações ficam inativas até revisão local. Mapeie cada referência sensível com um alias local sem credenciais.</p>
   <label>Pacote assinado<input type="file" accept=".zip" onChange={read}/></label>
   <button disabled={!zip} onClick={preview}>Prévia sem aplicação</button>
   {plan&&<><p>{plan.origin.environment} / {plan.origin.project} → {plan.destination} · revisão {plan.revision}</p><code>{plan.hash}</code>
    {plan.records.map(x=>{
      const a=choices[x.id]?.action||x.action
      return <details key={x.id}><summary>{x.type} · {x.label} · {x.exists?(x.changed?'Diferente':'Igual'):'Novo'} · {a}</summary>
        <label>Ação<select value={a} onChange={e=>change(x.id,{action:e.target.value})}>
        {['criar','ignorar','atualizar','duplicar','remapear'].map(t=><option key={t}>{t}</option>)}</select></label>
        {a==='duplicar'&&<label>Novo nome<input onChange={e=>change(x.id,{name:e.target.value})}/></label>}
        {a==='remapear'&&<label>Objeto receptor<select onChange={e=>change(x.id,{to:e.target.value})}><option value="">Escolha</option>
          {plan.targets.filter(t=>t.type===x.type).map(t=><option key={t.id} value={t.id}>{t.label}</option>)}</select></label>}
        {x.sensitive&&<label>Referência local<input value={bindings[x.id]||''} onChange={e=>{bind({...bindings,[x.id]:e.target.value});invalidate(true)}}/></label>}
      </details>
    })}
    <p>{stale?'Refaça a prévia':plan.missing.length+' mapeamentos pendentes'}</p>
    <button disabled={stale||!!plan.missing.length} onClick={apply}>Aprovar e registrar versão</button></>}
   <nav><button onClick={async()=>list((await call('history'))?.history||[])}>Histórico de importações</button>
   <button onClick={reexport}>Reexportar versão higienizada</button></nav>
   {history.map(x=><p key={x.seq}>{x.date} · {x.count} itens <button onClick={()=>restore(x)}>Restaurar versão {x.seq}</button></p>)}
   <p role="status">{status}</p>
 </details>
}
