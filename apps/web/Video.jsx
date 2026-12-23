import React,{useState} from 'react'
export function saveLocal(value,name,binary=false){
  const a=document.createElement('a')
  a.href=URL.createObjectURL(new Blob([binary?Uint8Array.from(atob(value),c=>c.charCodeAt(0)):value]))
  a.download=name
  a.click()
  setTimeout(()=>URL.revokeObjectURL(a.href),1000)
}
export default function Video({data,send}){
  const [id,select]=useState('')
  const [preview,set]=useState()
  const job=data.jobs.find(j=>j.id===id)||data.jobs[0]
  async function create(e){
    e.preventDefault()
    const f=Object.fromEntries(new FormData(e.currentTarget))
    const r=await send('submit',{...f,seconds:+f.seconds,budget:+f.budget,scenes:f.script.split('\n').filter(Boolean)})
    if(r){select(r.id);set(null)}
  }
  async function download(){
    const r=await send('download',{id:job.id})
    if(r)saveLocal(r.content,job.id+'.mp4',true)
  }
  return <section style={{overflowWrap:'anywhere'}}>
    <h2>Vídeo local</h2>
    <p>Cartões de imagem com legendas e narração tonal simulada, sem fala. Até 30 segundos. Sem publicação.</p>
    <form className="decision" onSubmit={create}>
      <label>Roteiro · uma cena por linha, até 65 caracteres<textarea name="script" required/></label>
      <label>Formato<select name="profile">{Object.keys(data.profiles).map(k=><option key={k}>{k}</option>)}</select></label>
      <label>Segundos por cena<input name="seconds" type="number" min="1" max="10" defaultValue="3"/></label>
      <label>Orçamento fictício · um crédito por segundo<input name="budget" type="number" min="1" defaultValue="30"/></label>
      <label>Montagem<select name="adapter"><option value="local">FFmpeg local</option><option value="contrato">Simular contrato Gemini Omni · serviço desativado</option></select></label>
      <button>Montar vídeo</button>
    </form>
    {job&&<article>
      <label>Montagens<select name="montagem" value={job.id} onChange={e=>{select(e.target.value);set(null)}}>{data.jobs.map(j=><option key={j.id} value={j.id}>{j.id.slice(0,7)} · {j.profile} · {j.status}</option>)}</select></label>
      <h3>{job.status} · {job.duration} s</h3>
      <p>{job.label} · {job.profile} · {job.author}</p>
      <ol>{job.storyboard.map(s=><li key={s.start}>{s.start}–{s.end} s · {s.text}</li>)}</ol>
      <button onClick={()=>send()}>Atualizar montagem</button>
      {job.status==='Na fila'&&<button onClick={()=>send('cancel',{id:job.id})}>Cancelar montagem</button>}
      {['Cancelado','Falha','Na fila'].includes(job.status)&&<button onClick={()=>send('resume',{id:job.id})}>Retomar montagem</button>}
      {['Concluído','Aprovado'].includes(job.status)&&<button onClick={async()=>set(await send('preview',{id:job.id}))}>Ver miniatura e legendas</button>}
      {preview&&<>
        <img alt={job.scenes[0]} style={{maxWidth:'100%'}} src={'data:image/png;base64,'+preview.thumbnail}/>
        <pre style={{whiteSpace:'pre-wrap'}}>{preview.vtt}</pre>
        <button onClick={()=>saveLocal(preview.srt,'legenda.srt')}>Salvar SRT</button>
        <button onClick={()=>saveLocal(preview.vtt,'legenda.vtt')}>Salvar WebVTT</button>
      </>}
      {job.status==='Concluído'&&<button onClick={()=>send('approve',{id:job.id})}>Aprovar vídeo</button>}
      {job.status==='Aprovado'&&<button onClick={download}>Baixar MP4</button>}
      <details><summary>Acessibilidade e proveniência</summary><pre style={{whiteSpace:'pre-wrap'}}>{JSON.stringify(job,null,2)}</pre></details>
    </article>}
  </section>
}
