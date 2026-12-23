import React,{useState} from 'react'

const submit=fn=>e=>{e.preventDefault();fn(Object.fromEntries(new FormData(e.currentTarget)))}
export default function Gateway({data,send}){
  const [mode,select]=useState('texto')
  const [current,focus]=useState('')
  const job=data.jobs.find(j=>j.id===current)||data.jobs[0]
  const choices=data.providers.map(p=><option key={p.id} value={p.id}>{p.name} · {p.enabled?'ativo':'desativado'}</option>)
  async function download(){
    const r=await send('export',{id:job.id})
    if(!r)return
    const url=URL.createObjectURL(new Blob([Uint8Array.from(atob(r.content),c=>c.charCodeAt(0))],{type:r.metadata.format}))
    const a=document.createElement('a')
    a.href=url
    a.download='ia-'+r.metadata.hash.slice(0,12)+'.'+({texto:'txt',imagem:'svg','vídeo':'svg','áudio':'wav',embeddings:'json'})[r.metadata.mode]
    a.click()
    setTimeout(()=>URL.revokeObjectURL(url),1000)
  }
  return <section style={{overflowWrap:'anywhere'}}>
    <h2>Gateway de IA</h2>
    <p>Simulação determinística · créditos fictícios · sem chamadas externas. Use somente dados inventados.</p>
    {data.enabled&&<>
      <details><summary>Provedores e orçamento</summary>
        <p>Crie a referência em Central de APIs. A cota é compartilhada pela organização para cada provedor.</p>
        <form className="decision" onSubmit={submit(f=>send('register',{...f,budget:+f.budget,quota:+f.quota}))}>
          <label>Nome do provedor<input name="name" required/></label>
          <label>Referência<select name="ref" required>{Object.entries(data.refs).map(([k,n])=><option key={k} value={k}>{n}</option>)}</select></label>
          <label>Orçamento<input name="budget" type="number" min="1" defaultValue="50"/></label>
          <label>Cota de pedidos<input name="quota" type="number" min="1" defaultValue="20"/></label>
          <button>Cadastrar simulador</button>
        </form>
        {data.providers.map(p=><p key={p.id}>{p.name} · v{p.version} · {p.spent} de {p.budget} créditos gastos · {p.reserved} reservados · {p.calls}/{p.quota} pedidos
          <button onClick={()=>send('toggle',{id:p.id})}>{p.enabled?'Desativar':'Ativar'} {p.name}</button></p>)}
      </details>
      <form className="decision" onSubmit={submit(async f=>{
        const r=await send('submit',{mode,prompt:f.prompt,seed:+f.seed,policy:f.policy,choices:[f.primary,f.other].filter(Boolean)})
        if(r)focus(r.id)
      })}>
        <label>Modalidade<select name="mode" value={mode} onChange={e=>select(e.target.value)}>{Object.keys(data.formats).map(k=><option key={k}>{k}</option>)}</select></label>
        <p>{data.formats[mode]} · {data.rates[mode]} crédito(s) · {mode==='vídeo'?'animação SVG':'simulador local'}</p>
        <label>Provedor principal<select name="primary" required>{choices}</select></label>
        <label>Alternativa autorizada<select name="other"><option value="">Nenhuma</option>{choices}</select></label>
        <label>Classificação<select name="policy"><option>Interna</option><option>Restrita</option></select></label>
        <label>Pedido fictício<textarea name="prompt" required maxLength={512}/></label>
        <label>Semente<input name="seed" type="number" min="0" required defaultValue="7"/></label>
        <button>Enfileirar pedido</button>
      </form>
      {job&&<article>
        <label>Histórico<select name="job" value={job.id} onChange={e=>focus(e.target.value)}>{data.jobs.map(j=><option key={j.id} value={j.id}>{j.id.slice(0,7)} · {j.mode} · {j.status}</option>)}</select></label>
        <h3>{job.mode} · {job.status}</h3>
        <p>{job.prompt}</p><p>{job.label} · {job.author} · {job.model} v{job.version}</p>
        {job.status==='Na fila'&&<><button onClick={()=>send()}>Atualizar estado</button><button onClick={()=>send('cancel',{id:job.id})}>Cancelar pedido</button></>}
        {job.status!=='Concluído'&&<button onClick={()=>send('resume',{id:job.id})}>Retomar pedido</button>}
        {job.status==='Concluído'&&(job.approved?<button onClick={download}>Baixar ativo aprovado</button>:<button onClick={()=>send('approve',{id:job.id})}>Aprovar como revisor</button>)}
        <details><summary>Proveniência e custo</summary><pre style={{whiteSpace:'pre-wrap'}}>{JSON.stringify(job,null,2)}</pre></details>
      </article>}
    </>}
  </section>
}
