import React,{useState} from 'react'
import {saveLocal} from './Video.jsx'
const form=fn=>e=>{e.preventDefault();fn(Object.fromEntries(new FormData(e.currentTarget)))}
export default function Documents({data,send}){
  const [id,select]=useState('')
  const [check,status]=useState('')
  const doc=data.documents.find(d=>d.id===id)||data.documents[0]
  async function inspect({file}){
    if(!file.size||file.size>300000)return status('Informe até 300 kB.')
    const reader=new FileReader()
    reader.onload=async()=>{
      const r=await send('inspect',{content:reader.result.split(',')[1]})
      status(r?r.format+' · original preservado · '+r.hash:'Arquivo recusado')
    }
    reader.readAsDataURL(file)
  }
  async function generate(f){
    const r=await send('generate',{...f,values:f.values.split(',').map(Number)})
    if(r)select(r.id)
  }
  async function get(split){
    const r=await send('download',{id:doc.id})
    if(r)saveLocal(split?r.checks.split:r.content,(split?'pagina-2-':'documento-')+r.id+'.'+r.format.toLowerCase(),true)
  }
  return <section style={{overflowWrap:'anywhere'}}>
    <h2>Documentos locais</h2>
    <p>Modelo v{data.template.version} · {data.template.title}</p>
    <details><summary>Modelo da organização</summary>
      <form className="decision" onSubmit={form(f=>send('template',f))}>
        <label>Título<input name="title" defaultValue={data.template.title} required/></label>
        <button>Salvar nova versão</button>
      </form>
    </details>
    <details><summary>Inspecionar original Office</summary>
      <form className="decision" onSubmit={form(inspect)}>
        <label>DOCX, XLSX ou PPTX fictício<input type="file" name="file" required/></label>
        <button>Inspecionar sem alterar</button><p>{check}</p>
      </form>
    </details>
    <form className="decision" onSubmit={form(generate)}>
      <label>Formato do documento<select name="format">{data.formats.map(x=><option key={x}>{x}</option>)}</select></label>
      <label>Texto anterior para revisão DOCX<input name="old" required defaultValue="Rascunho inicial"/></label>
      <label>Texto proposto<textarea name="text" required defaultValue="Resumo da entrega fictícia"/></label>
      <label>Quantidades separadas por vírgula · preço unitário 2<input name="values" required defaultValue="10,20"/></label>
      <button>Gerar documento</button>
    </form>
    {doc&&<article>
      <label>Histórico de documentos<select value={doc.id} onChange={e=>select(e.target.value)}>{data.documents.map(d=><option key={d.id} value={d.id}>{d.format} · {d.id.slice(0,8)} · {d.author}</option>)}</select></label>
      <h3>{doc.format} · {doc.approved?'Aprovado':'Aguardando revisão'}</h3>
      <p>SHA-256 · {doc.hash}</p>
      <pre style={{whiteSpace:'pre-wrap'}}>{JSON.stringify(doc.checks,null,2)}</pre>
      {doc.approved?<><button onClick={()=>get(false)}>Baixar arquivo</button>{doc.format==='PDF'&&<button onClick={()=>get(true)}>Baixar segunda página</button>}</>:<button onClick={()=>send('approve',{id:doc.id})}>Aprovar documento</button>}
    </article>}
  </section>
}
