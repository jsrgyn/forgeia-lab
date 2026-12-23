import React,{useState} from 'react'
const submit=fn=>e=>{e.preventDefault();fn(Object.fromEntries(new FormData(e.currentTarget)))}
function download(bytes,name){
  const a=document.createElement('a')
  a.href=URL.createObjectURL(new Blob([bytes]))
  a.download=name
  a.click()
  setTimeout(()=>URL.revokeObjectURL(a.href),1000)
}
export default function Studio({data,send}){
  const [id,select]=useState('')
  const [preview,show]=useState(null)
  const p=data.pieces.find(x=>x.id===id)||data.pieces.at(-1)
  async function change(op,args){
    const r=await send(op,args)
    if(r){select(r.id);show(null)}
  }
  async function output(op,args){
    const r=await send(op,{...args,id:p.id})
    if(r?.html)download(r.html,args.target+'.html')
    if(r?.content)download(Uint8Array.from(atob(r.content),c=>c.charCodeAt(0)),'arte-'+r.hash.slice(0,10)+'.'+r.format.toLowerCase())
  }
  return <section style={{overflowWrap:'anywhere'}}>
    <h2>Estúdio de imagem</h2>
    <p>Composição geométrica local em simulação. Canva e Nano Banana desativados, sem verificação externa.</p>
    <details><summary>Contratos locais</summary><pre style={{whiteSpace:'pre-wrap'}}>{JSON.stringify(data.vendors,null,2)}</pre></details>
    <form className="decision" onSubmit={submit(f=>change('create',{brief:f.brief,rights:f.rights,person:!f.noPerson}))}>
      <label>Briefing da peça<textarea name="brief" required maxLength={512}/></label>
      <label><input type="checkbox" name="noPerson" required/>Sem pessoas identificáveis</label>
      <label><input type="checkbox" name="rights" value="Própria" required/>Criação própria sem marcas de terceiros</label>
      <button>Gerar peça</button>
    </form>
    {p&&<article>
      <label>Peça<select name="piece" value={p.id} onChange={e=>{select(e.target.value);show(null)}}>{data.pieces.map(x=><option key={x.id} value={x.id}>{x.spec.brief.slice(0,40)} · {x.author}</option>)}</select></label>
      <h3>{p.spec.size} · {p.approved?'Aprovada':'Em revisão'}</h3>
      <p>{p.label} · {p.spec.palette} · marca {p.spec.brand||'ausente'}</p>
      <button onClick={async()=>show(await send('preview',{id:p.id}))}>Ver imagem</button>
      {preview?.hash===p.hash&&<img style={{display:'block',maxWidth:'100%',maxHeight:440}} src={'data:image/png;base64,'+preview.content} alt={p.spec.brief}/>}
      <form className="decision" onSubmit={submit(f=>change('edit',{...f,id:p.id}))}>
        <label>Instrução<select name="instruction">{data.edits.map(x=><option key={x}>{x}</option>)}</select></label>
        <label>Tamanho para redimensionar<select name="size">{data.sizes.map(x=><option key={x}>{x}</option>)}</select></label>
        <button>Aplicar edição</button>
      </form>
      {!p.approved?<button onClick={()=>send('approve',{id:p.id})}>Aprovar peça</button>:<>
        <form className="decision" onSubmit={submit(f=>output('export',f))}>
          <label>Formato<select name="format">{data.formats.map(x=><option key={x}>{x}</option>)}</select></label><button>Exportar peça</button>
        </form>
        <form className="decision" onSubmit={submit(f=>output('apply',f))}>
          <label>Aplicação<select name="target"><option>post</option><option>documento</option><option>protótipo</option></select></label>
          <label>Design para protótipo<select name="design">{Object.entries(data.designs).map(([k,v])=><option key={k} value={k}>{v}</option>)}</select></label>
          <button>Inserir imagem</button>
        </form>
      </>}
      <details><summary>Direitos e proveniência</summary><pre style={{whiteSpace:'pre-wrap'}}>{JSON.stringify(p,null,2)}</pre></details>
    </article>}
  </section>
}
