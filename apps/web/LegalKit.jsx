import React,{useState} from 'react'
import {AreaKit} from './AreaKit.jsx'
function Review({d,controls,send}){
  const [files,show]=useState()
  return <article>
    <h3>{d.id} · {d.stage}</h3>
    <h4>Matriz de riscos · probabilidade × impacto</h4>
    {d.lines.map(x=><section key={x.number}>
      <p>{x.number}. {x.text}</p>
      <p>{x.reason} · {x.probability} × {x.impact} = {x.score}</p>
      {!!x.score&&<p>Sugestão · {x.suggestion}</p>}
    </section>)}
    <h4>Confidencialidade</h4>
    <p>Exclusividade gera alerta vermelho. Acima de {d.limit} meses, amarelo. Demais casos, verde.</p>
    {d.ndas.map(n=><p key={n.id}>NDA {n.id} · {n.months} meses · {n.exclusive?'exclusivo':'sem exclusividade'} · {n.colour}</p>)}
    <button onClick={async()=>show(await send('files',{id:d.id}))}>Abrir documentos</button>
    {files&&Object.entries(files).map(([ext,item])=><p key={ext}><a download={'revisao.'+ext.toLowerCase()} href={'data:application/octet-stream;base64,'+item.content}>Baixar {ext}</a></p>)}
    <h4>Controles de lançamento · v{d.version}</h4>
    <p>Responsável pela aprovação · {d.designated}</p>
    <form onSubmit={e=>{e.preventDefault();send('check',{id:d.id,checked:new FormData(e.currentTarget).getAll('control')})}}>
      {Object.entries(controls).map(([k,v])=><label key={k}><input type="checkbox" name="control" value={k} defaultChecked={!d.pending.includes(k)} disabled={d.approved}/>{k} · {v}</label>)}
      {!d.approved&&<button>Registrar conferência</button>}
    </form>
    {!!d.pending.length&&<p>Lançamento bloqueado · {d.pending.join(', ')}</p>}
    {!d.pending.length&&!d.approved&&<button onClick={()=>send('approve',{id:d.id})}>Aprovar em simulação</button>}
  </article>
}
export default function LegalKit({data,send}){
  return <AreaKit title="Kit Jurídico" data={data} send={send}>
    <p>{data.label}</p>
    <form onSubmit={e=>{e.preventDefault();send('review',{limit:Number(new FormData(e.currentTarget).get('limit'))})}}>
      <label>Prazo de alerta em meses<input type="number" min="1" max="60" name="limit" defaultValue="24" required/></label>
      <button>Revisar contrato fictício</button>
    </form>
    {data.cases.map(d=><Review key={d.id} d={d} controls={data.controls} send={send}/>)}
  </AreaKit>
}
