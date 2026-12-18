import React from 'react'
export default function CodeAgent({data}){
 return <>
  <h2>Programação · D01</h2>
  <p>Simulação local. OpenHands não verificado. Sem integração ou implantação automática.</p>
  <p>{data.profile?.model?'Perfil sintético vinculado':'Aguardando perfil de programação'} · {data.profile?.tools.join(' · ')}</p>
  {!data.records.length&&<p>Sem propostas. O ensaio isolado é iniciado pelo laboratório.</p>}
  {data.records.map(r=><details key={r.run}><summary>{r.run} · {r.author} · {r.sha}</summary>
   <p>Responsável {r.owner} · Base {r.base} · Plano {r.plan}</p>
   <pre>{r.diff}</pre><pre>{r.tests}</pre>
  </details>)}
 </>
}
