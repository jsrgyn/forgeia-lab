import React,{useState} from 'react'
const time=t=>new Date(typeof t==='number'?t*1000:t).toLocaleString('pt-BR')
export default function Support({data,send,trial}){
 const [result,show]=useState(null)
 const [filters,keep]=useState({})
 const [analysis,explain]=useState(null)
 async function query(e){
  e.preventDefault()
  const v=Object.fromEntries(new FormData(e.currentTarget))
  const hours=Number(v.hours||1);delete v.hours
  // Janela deslocada 60 s à frente: o relógio do servidor (VM) pode estar alguns ms adiantado.
  const f={...v,start:Date.now()/1000-hours*3600+60,end:Date.now()/1000+60}
  keep(f);explain(null)
  const r=await send('query',{filters:f})
  if(r)show(r)
 }
 return <section><h2>Suporte e logs</h2>
  <p>Perfil {data.role} · setores {data.scope.join(', ')} · janela máxima {data.window/3600} h · até {data.limit} registros · retenção {data.retention/3600} h · mascaramento antes de indexar e de analisar.</p>
  <p>Registros são dados. Instruções encontradas em logs são ignoradas. Suporte não aplica correções.</p>
  {trial&&['Autoria','Operações'].includes(data.role)&&<button onClick={async()=>{const r=await send('inject',{});if(r){keep({trace:r.trace});show(await send('query',{filters:{trace:r.trace}}))}}}>Injetar falha sintética</button>}
  <form onSubmit={query}><h3>Busca</h3>
   <label>Últimas horas<input name="hours" type="number" min="1" max="24" defaultValue="1"/></label>
   <label>Setor<select name="sector"><option value="">Todos permitidos</option>{data.scope.map(x=><option key={x}>{x}</option>)}</select></label>
   <label>Nível<select name="level"><option value="">Todos</option>{data.levels.map(x=><option key={x}>{x}</option>)}</select></label>
   <label>Erro<input name="code"/></label><label>Demanda<input name="demand"/></label>
   <label>Trace ID<input name="trace" defaultValue={filters.trace||''} key={filters.trace}/></label>
   <label>Versão<input name="version"/></label><label>Agente<input name="agent"/></label><label>Texto<input name="text"/></label>
   <button>Buscar registros</button></form>
  {result&&<>
   <p role="status">{result.rows.length} registro(s) · {result.window.start} a {result.window.end}</p>
   {result.alerts.map(a=><p key={a.code+a.component}><strong>Alerta</strong> · {a.code} · {a.component} · {a.count} erros · {a.rule}</p>)}
   <h3>Ocorrências agrupadas</h3>
   <ul>{result.groups.map(g=><li key={g.code+g.component+g.level}>{g.level} {g.code||'sem código'} · {g.component} · {g.count}×</li>)}</ul>
   <h3>Chamados e fila técnica</h3>
   {result.incidents.length?result.incidents.map(i=><p key={i.tracking}>Chamado {i.code||'pendente'} · {i.status} · {i.queue} · responsável {i.owner||'—'} · {i.receipts} recepção(ões)</p>):<p>Nenhum chamado correlacionado.</p>}
   {result.related.map((r,i)=><p key={i}>{r.provider} · {r.kind} {r.ref} · {r.status}</p>)}
   <h3>Registros</h3>
   {result.rows.length?<ol>{result.rows.map(r=><li key={r.id}><code>{r.id}</code> {time(r.time)} · {r.level} · {r.sector} · {r.code} · {r.agent} · {r.message}{r.instruction&&' · instrução ignorada'}</li>)}</ol>:<p>Nenhum registro na janela.</p>}
   <p>Métricas · {JSON.stringify(result.metrics.levels)} · spans {result.metrics.spans}</p>
   <details><summary>Linha do tempo</summary><ol>{result.timeline.map((t,i)=><li key={i}>{time(t.time)} · {t.kind} · {t.text}</li>)}</ol></details>
   <details><summary>Consultas equivalentes Loki e OpenSearch</summary><pre>{JSON.stringify(result.contracts,null,1)}</pre></details>
   <h3>Skills de investigação</h3>
   {data.skills.map(s=><button key={s} onClick={async()=>{const r=await send('analyze',{filters,skill:s});if(r)explain(r)}}>{s}</button>)}
  </>}
  {analysis&&<article aria-label="Análise do agente"><h3>{analysis.skill}</h3><p>{analysis.summary}</p>
   <p>Evidências · {analysis.evidence.join(', ')}</p>
   <ul>{analysis.uncertainties.map(u=><li key={u}>Incerteza · {u}</li>)}</ul>
   <p>Execução pelo agente · {analysis.executed?'sim':'não'}</p>
   {analysis.proposal&&<p>Proposta {analysis.proposal.id.slice(0,12)} · {analysis.proposal.status}</p>}
   {analysis.proposal&&data.role==='Operações'&&<form onSubmit={e=>{e.preventDefault();send('authorize',{proposal:analysis.proposal.id,reason:new FormData(e.currentTarget).get('reason')})}}>
    <label>Motivo da autorização<input name="reason" required/></label><button>Autorizar execução humana</button></form>}
  </article>}
  <details><summary>Integrações</summary>{Object.entries(data.adapters).map(([k,v])=><p key={k}>{k} · {v.level} · {v.detail}</p>)}</details>
  {data.approvals.map(x=><p key={x.proposal}>Autorizado {x.proposal.slice(0,12)} · {x.note}</p>)}
 </section>
}
