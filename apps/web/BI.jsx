import React,{useState} from 'react'
const fmt=v=>v===null||v===undefined?'indefinido':String(v)
export default function BI({data,send}){
 const [result,show]=useState(null)
 const [args,keep]=useState(null)
 const [contract,explain]=useState(null)
 function read(e){
  e.preventDefault()
  const f=e.currentTarget
  const v=Object.fromEntries(new FormData(f))
  return {alias:v.alias,start:v.start,end:v.end,sectors:[...f.querySelectorAll('input[name=sector]:checked')].map(x=>x.value)}
 }
 const download=r=>URL.createObjectURL(new Blob([r.markdown],{type:'text/markdown'}))
 return <section><h2>Analistas e BI</h2>
  <p>Perfil {data.role} · setores de dados permitidos {data.sectors.join(', ')||'nenhum'} · linhas nunca enviadas a modelos externos.</p>
  <details><summary>Catálogo de métricas</summary>{Object.entries(data.metrics).map(([k,m])=><article key={k}><h3>{k}</h3>
   <p>Numerador · {m.numerator}</p><p>Denominador · {m.denominator}</p><p>Filtro · {m.filter}</p><p>Período · {m.period}</p><p>{m.zero}</p></article>)}
   <p>Proveniência · {data.provenance.source} · {data.provenance.refresh} · linhas {data.provenance.rows} · colunas {data.provenance.columns}</p></details>
  {data.sectors.length>0&&<form onSubmit={async e=>{const a=read(e);keep(a);explain(null);const r=await send('compute',a);if(r)show(r)}}><h3>Calcular métricas</h3>
   <label>Alias PostgreSQL do setor<input name="alias" required/></label>
   <label>Início<input name="start" type="date" required defaultValue="2026-11-01"/></label>
   <label>Fim (exclusivo)<input name="end" type="date" required defaultValue="2026-12-01"/></label>
   <fieldset><legend>Setores</legend>{data.sectors.map(s=><label key={s}><input type="checkbox" name="sector" value={s} defaultChecked/>{s}</label>)}</fieldset>
   <button>Calcular</button></form>}
  {result&&<article aria-label="Resultado">
   <div style={{overflowX:'auto'}}><table><caption>SQL × cálculo independente</caption><thead><tr><th>Setor</th><th>Retrabalho SQL</th><th>Retrabalho Python</th><th>Aprovação SQL (h)</th><th>Aprovação Python (h)</th><th>Confere</th></tr></thead>
    <tbody>{result.comparison.map(x=><tr key={x.sector}><td>{x.sector}</td><td>{fmt(x.sql.rate)}</td><td>{fmt(x.python.rate)}</td><td>{fmt(x.sql.hours)}</td><td>{fmt(x.python.hours)}</td><td>{x.match?'sim':'não'}</td></tr>)}</tbody></table></div>
   <p>Qualidade · {result.quality.rows} linhas · {result.quality.duplicates} duplicadas · {result.quality.null_returns} devoluções nulas · {result.quality.null_approved} sem aprovação</p>
   <img alt="Taxa de retrabalho por setor" style={{maxWidth:'100%',background:'#fff'}} src={'data:image/svg+xml;charset=utf-8,'+encodeURIComponent(result.svg)}/>
   <p>Conjunto {result.dataset.slice(0,12)} · {result.provenance.source}</p>
   {['Produto','Operações','Autoria','Engenharia'].includes(data.role)&&<button onClick={()=>send('report',args)}>Gerar relatório reprodutível</button>}
   <button onClick={async()=>explain(await send('ai',{metric:'Taxa de retrabalho',aggregates:Object.fromEntries(result.comparison.map(x=>[x.sector,x.sql.rate]))}))}>Enviar somente agregados ao modelo</button>
  </article>}
  <h3>Relatórios</h3>
  {data.reports.length?data.reports.map(r=>{const review=data.reviews.find(x=>x.report===r.id);return <article key={r.id}>
   <p>{r.sectors.join(', ')} · {r.period.start} a {r.period.end} · autoria {r.author} · {review?review.decision+' por '+review.actor:'sem revisão'}</p>
   <a href={download(r)} download={'relatorio-'+r.id.slice(0,8)+'.md'}>Baixar relatório Markdown</a>
   {data.role==='QA'&&!review&&r.author!==data.self&&<><button onClick={()=>send('review',{id:r.id,decision:'Aprovado'})}>Aprovar relatório</button><button onClick={()=>send('review',{id:r.id,decision:'Devolvido'})}>Devolver relatório</button></>}
   {data.role==='Produto'&&<button onClick={()=>send('consent',{platform:'Power BI',operation:'publish',report:r.id})}>Consentir publicação no Power BI</button>}
   <button onClick={async()=>explain(await send('bi',{platform:'Power BI',operation:'publish',report:r.id}))}>Montar publicação Power BI</button>
  </article>}):<p>Nenhum relatório gerado.</p>}
  {contract&&<pre role="status">{JSON.stringify(contract)}</pre>}
  <h3>Matriz de capacidades</h3>
  <div style={{overflowX:'auto'}} tabIndex={0} aria-label="Matriz de capacidades, role horizontalmente"><table style={{minWidth:900}}><thead><tr><th>Plataforma</th><th>Edição</th><th>Ler</th><th>Atualizar</th><th>Publicar</th><th>Alternativa</th></tr></thead>
   <tbody>{Object.entries(data.platforms).map(([k,p])=><tr key={k}><td>{k}</td><td>{p.edition}</td><td>{p.read}</td><td>{p.refresh}</td><td>{p.publish}</td><td>{p.alternative}</td></tr>)}</tbody></table></div>
  <p>Todas as plataformas · contrato local, integração externa não verificada. Ler exige {data.operations.read}, atualizar {data.operations.refresh} e consentimento, publicar {data.operations.publish}, consentimento e revisão.</p>
  <p>{Object.entries(data.runtimes).map(([k,v])=>k+' · '+v).join(' · ')}</p>
  <p>Equipe de dados · {data.team.map(x=>x.name+' ('+x.function+')').join(', ')||'nenhum agente cadastrado'}</p>
 </section>
}
