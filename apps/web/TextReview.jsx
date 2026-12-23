import React,{useState} from 'react'
const submit=fn=>e=>{e.preventDefault();fn(Object.fromEntries(new FormData(e.currentTarget)))}
export default function TextReview({data,send,navigate}){
  const [id,select]=useState('')
  const [error,warn]=useState('')
  const doc=data.documents.find(x=>x.id===id)||data.documents.at(-1)
  const g=data.guide
  async function review(f){
    const r=await send('review',f)
    if(r)select(r.id)
  }
  function guide(f){
    try{
      warn('')
      send('guide',{language:f.language,glossary:JSON.parse(f.glossary),forbidden:f.forbidden.split(',').map(x=>x.trim()).filter(Boolean)})
    }catch{warn('Informe um glossário JSON válido.')}
  }
  return <section style={{overflowWrap:'anywhere'}}>
    <h2>Revisão de texto</h2>
    <p>Corretor local por regras · {g.language} · guia v{g.version}. Confira cada sugestão antes de usar.</p>
    <details><summary>Guia de estilo da organização</summary>
      <form className="decision" onSubmit={submit(guide)}>
        <label>Idioma<select name="language" defaultValue={g.language}>{data.languages.map(x=><option key={x}>{x}</option>)}</select></label>
        <label>Glossário (JSON)<textarea name="glossary" defaultValue={JSON.stringify(g.glossary)}/></label>
        <label>Termos proibidos separados por vírgula<input name="forbidden" defaultValue={g.forbidden.join(', ')}/></label>
        <button>Salvar versão</button>
      </form>
      {error&&<p role="alert">{error}</p>}
    </details>
    <button onClick={()=>navigate('Gateway de IA')}>Gerar no gateway</button>
    <form className="decision" onSubmit={submit(review)}>
      <label>Origem<select name="source"><option value="">Texto digitado</option>{Object.entries(data.sources).map(([k,v])=><option key={k} value={k}>{v.slice(0,45)}</option>)}</select></label>
      <label>Texto fictício<textarea name="text" maxLength={512}/></label>
      <button>Revisar texto</button>
    </form>
    {doc&&<article key={doc.id}>
      <label>Revisão<select name="document" value={doc.id} onChange={e=>select(e.target.value)}>{data.documents.map(x=><option key={x.id} value={x.id}>{x.original.slice(0,45)}</option>)}</select></label>
      <h3>Texto atual · guia v{doc.guide}</h3>
      <p>{doc.current}</p><p>{doc.label}</p>
      {doc.suggestions.length===0&&<p>Sem ocorrências nas regras configuradas.</p>}
      {doc.suggestions.map((x,index)=><section key={index}>
        <h4>{x.category}</h4><p><del>{x.before}</del> → <ins>{x.after}</ins> · {x.why}</p>
        {x.decision?<p>{x.decision} · {x.reason}</p>:<form className="decision" onSubmit={submit(f=>send('decide',{...f,id:doc.id,index}))}>
          <label>Decisão<select name="decision"><option>aceitar</option><option>rejeitar</option></select></label>
          <label>Justificativa<input name="reason" required/></label><button>Registrar decisão</button>
        </form>}
      </section>)}
      <form className="decision" onSubmit={submit(f=>send('rewrite',{...f,id:doc.id}))}>
        <label>Tom<select name="tone">{data.tones.map(t=><option key={t}>{t}</option>)}</select></label>
        <label>Canal<select name="channel">{data.channels.map(t=><option key={t}>{t}</option>)}</select></label>
        <button>Gerar versão</button>
      </form>
      {doc.variants.map((v,i)=><blockquote key={i} style={{whiteSpace:'pre-wrap'}}>{v.text}</blockquote>)}
      <details><summary>Histórico de decisões</summary>{doc.history.map(h=><p key={h.index}>{h.actor} · {h.decision} · {h.reason}</p>)}</details>
    </article>}
  </section>
}
