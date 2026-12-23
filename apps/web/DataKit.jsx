import React from 'react'
import {AreaKit} from './AreaKit.jsx'

function Report({r}){
  const ref='#q'+r.id
  return <article style={{overflowWrap:'anywhere'}}>
    <h3>Experimento · semente {r.seed} · {r.distribution}</h3>
    <p>Origem com {r.quality.total} linhas, {r.quality.nulls} nula e {r.quality.duplicates} duplicada. <a href={ref}>Conferir origem</a></p>
    <h4>Médias sem anomalias</h4>
    {['A','B'].map(g=>{
      const v=r.metrics['Média '+g+' sem anomalias']
      return <p key={g}>Grupo {g} <meter aria-label={'Média '+g} value={v} min="0" max="120"/> <a href={ref}>{v}</a></p>
    })}
    <p>Anomalias com desvio superior a seis desvios absolutos medianos · <a href={ref}>{r.anomalies.join(', ')}</a></p>
    <dl>{Object.entries(r.metrics).map(([k,v])=><React.Fragment key={k}><dt>{k}</dt><dd><a href={ref}>{v}</a></dd></React.Fragment>)}</dl>
    <p>Teste bilateral por 999 permutações da diferença de médias sem anomalias. Ao nível de 5%, {r.metrics['Valor p bilateral']<=0.05?'rejeita-se':'não se rejeita'} a hipótese de grupos intercambiáveis. O resultado se limita à simulação.</p>
    <section id={ref}>
      <h4>Rastreabilidade</h4>
      <p>Conjunto {r.dataset}</p><p>Consulta {r.id} · {r.origin.alias}</p>
      <pre style={{whiteSpace:'pre-wrap'}}>{r.origin.sql}</pre>
      <a download="relatorio.json" href={'data:application/json;charset=utf-8,'+encodeURIComponent(JSON.stringify(r,null,2))}>Baixar relatório rastreável</a>
    </section>
  </article>
}

export default function DataKit({data,send}){
  return <AreaKit title="Kit de Dados" data={data} send={send}>
    <h3>Dados sintéticos</h3>
    <p>Esquema fechado com identificador sequencial, grupo A ou B e valor inteiro ou nulo. A distribuição normal é limitada a dez unidades da média.</p>
    <form onSubmit={e=>{e.preventDefault();const a=Object.fromEntries(new FormData(e.currentTarget));send('analyze',{...a,n:Number(a.n),seed:Number(a.seed)})}}>
      <label>Alias PostgreSQL somente leitura<input name="alias" required defaultValue="dados73"/></label>
      <label>Semente<input name="seed" type="number" min="0" max="999999" required defaultValue="42"/></label>
      <label>Tamanho antes da duplicação<input type="number" name="n" required min="100" max="500" defaultValue="120"/></label>
      <label>Distribuição<select name="distribution"><option>Uniforme</option><option>Normal</option></select></label>
      <button>Gerar e analisar</button>
    </form>
    {data.reports.map(r=><Report key={r.id} r={r}/>)}
  </AreaKit>
}
