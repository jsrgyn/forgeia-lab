import React,{useState} from 'react'
import {saveLocal} from './Video.jsx'
export default function AudioLab({data,send,navigate}){
  const [id,select]=useState('')
  const job=data.jobs.find(x=>x.id===id)||data.jobs[0]
  async function create(e){
    e.preventDefault()
    const f=Object.fromEntries(new FormData(e.currentTarget))
    const r=await send('submit',{...f,start:+f.start,end:+f.end,voice:'tonal'})
    if(r)select(r.id)
  }
  return <section style={{overflowWrap:'anywhere'}}>
    <h2>Áudio local</h2>
    <p>Simulador tonal sem fala humana. Transcrição limitada aos tons gerados aqui. Clonagem e provedores externos desativados.</p>
    <form className="decision" onSubmit={create}>
      <label>Roteiro curto<textarea name="text" required maxLength={150}/></label>
      <label>Idioma<select name="language"><option>pt-BR</option><option>en</option><option>es</option></select></label>
      <label>Cortar a partir do caractere<input name="start" type="number" min="0" defaultValue="0"/></label>
      <label>Até o caractere (exclusivo, vazio usa o fim)<input name="end" type="number" min="1"/></label>
      <button>Gerar áudio</button>
    </form>
    {job&&<article>
      <label>Narração<select value={job.id} onChange={e=>select(e.target.value)}>{data.jobs.map(j=><option key={j.id} value={j.id}>{j.id.slice(0,8)} · {j.status}</option>)}</select></label>
      <h3>{job.status} · {job.voice}</h3>
      <p>{job.label} · {job.excerpt}</p>
      <button onClick={()=>send()}>Atualizar narração</button>
      {job.status==='Na fila'&&<button onClick={()=>send('cancel',{id:job.id})}>Cancelar narração</button>}
      {['Na fila','Cancelado','Falha'].includes(job.status)&&<button onClick={()=>send('resume',{id:job.id})}>Retomar narração</button>}
      {job.checks&&<>
        <p>Transcrição · {job.checks.transcript}</p>
        <p>Erro por palavra · {job.checks.wer*100}%</p>
        <p>Pico PCM · {job.checks.before} → {job.checks.after} · {job.checks.seconds} s</p>
      </>}
      {job.status==='Concluído'&&<button onClick={()=>send('approve',{id:job.id})}>Aprovar áudio</button>}
      {job.status==='Aprovado'&&<>
        <button onClick={async()=>{const r=await send('download',{id:job.id});if(r)saveLocal(r.content,job.id+'.wav',true)}}>Baixar WAV</button>
        <button onClick={async()=>{if(await send('video',{id:job.id,profile:'16:9'}))navigate('Vídeo local')}}>Usar no vídeo 16:9</button>
      </>}
      <details><summary>Proveniência</summary><pre style={{whiteSpace:'pre-wrap'}}>{JSON.stringify(job,null,2)}</pre></details>
    </article>}
  </section>
}
