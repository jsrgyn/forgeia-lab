import React from 'react'
import {AreaKit} from './AreaKit.jsx'
const brl=n=>(n/100).toLocaleString('pt-BR',{style:'currency',currency:'BRL'})
function Plan({p,send}){
  return <article>
    <h3>Plano {p.quarter} · {brl(p.budget)}</h3>
    <p>Helena sugere · {p.suggestion}</p>
    <p>Metas cumulativas sobre a base registrada na criação do plano.</p>
    <ol>{p.okrs.map(o=><li key={o.area}>{o.title} · de {o.base} para {o.target} (+{o.increment})</li>)}</ol>
    <details><summary>Base do plano e metas</summary><p>{p.provenance}</p>
      {p.okrs.map(o=><p key={o.area}>{o.area} · registros verificados {p.snapshot.indicators[o.area].evidence.filter(x=>x.quality).map(x=>'#'+x.seq).join(', ')||'nenhum'}</p>)}
    </details>
    {Object.entries(p.scenarios).map(([k,v])=><p key={k}>{k} · {v.rate}% do orçamento · {brl(v.allocation)} comprometidos · {brl(v.reserve)} de reserva</p>)}
    <a download={p.quarter+'.json'} href={'data:application/json;charset=utf-8,'+encodeURIComponent(JSON.stringify(p,null,2))}>Baixar relatório de diretoria</a>
    {p.decision?<p>{p.decision.person} decidiu por {p.decision.scenario} · {p.decision.reason}</p>:
      <form onSubmit={e=>{e.preventDefault();send('decide',{id:p.id,...Object.fromEntries(new FormData(e.currentTarget))})}}>
        <label>Cenário<select name="scenario">{Object.keys(p.scenarios).map(k=><option key={k}>{k}</option>)}</select></label>
        <label>Motivo da decisão humana<textarea name="reason" required minLength={10} maxLength={300}/></label>
        <button>Registrar decisão</button>
      </form>}
  </article>
}
export default function DirectionKit({data,send}){
  const b=data.board
  return <AreaKit title="Kit de Direção" data={data} send={send}>
    <h3>Prioridades por pendências de aprovação</h3>
    <p>Risco de atraso cresce com o número de pendências. A qualidade considera aprovações e verificações técnicas de dados e planilhas.</p>
    {b.priorities.map(k=>{
      const v=b.indicators[k]
      return <details key={k}>
        <summary>{k} · {v.count} registros · {v.verified} verificados · {v.pending} pendentes</summary>
        {v.evidence.map(x=><p key={x.seq}>#{x.seq} · {x.id} · {x.stage||x.action} · {x.quality?'verificado':'sem validação final'}</p>)}
      </details>
    })}
    <details><summary>Capacidade configurada · {b.capacity}</summary>
      {b.agents.map(x=><p key={x.id}>{x.name} · {x.capacity}</p>)}</details>
    <details><summary>Consumo de IA · {b.spent} créditos simulados</summary>
      {b.jobs.map(x=><p key={x.id}>{x.id} · {x.cost}</p>)}</details>
    <form onSubmit={e=>{e.preventDefault();const a=Object.fromEntries(new FormData(e.currentTarget));send('plan',{...a,budget:Math.round(Number(a.budget)*100)})}}>
      <label>Trimestre<select name="quarter">{[1,2,3,4].map(i=><option key={i}>2027-T{i}</option>)}</select></label>
      <label>Orçamento em reais<input type="number" name="budget" defaultValue="25000" min="1" max="1000000" required/></label>
      <button>Planejar trimestre</button>
    </form>
    {data.plans.map(p=><Plan key={p.id} p={p} send={send}/>)}
  </AreaKit>
}
