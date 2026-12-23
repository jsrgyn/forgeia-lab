import React,{useState} from 'react'
import {AreaKit} from './AreaKit.jsx'

function Case({d,send}){
  const steps={'Triagem humana':['communicate','Revisar comunicado'],'Comunicação revisada':['execute','Simular POP e retorno com Ivo'],'Contenção simulada':['report','Produzir pós-mortem'],'Pós-mortem':['approve','Aprovar pós-mortem']}
  const next=steps[d.stage]
  const [file,set]=useState()
  return <article>
    <h3>{d.id} · {d.stage}</h3>
    <p>{d.analysis.summary} Sem correção automática.</p>
    <ol>{d.timeline.map(t=><li key={t.at}>{t.at} · {t.actor} · {t.stage}</li>)}</ol>
    <details><summary>Procedimento e roteiro de retorno</summary>
      <p>{d.pop.owner} · {d.pop.input} → {d.pop.output} · {d.pop.control}</p>
      <ol>{[...d.pop.steps,...d.run.steps].map(s=><li key={s}>{s}</li>)}</ol>
      <p>{d.run.rollback}</p>
    </details>
    {d.notice&&<><p>Prioridade {d.severity.priority} · {d.notice}</p><p>{d.faq}</p></>}
    {d.checks?.map(c=><p key={c.step}>{c.step} · fila {c.state}</p>)}
    {d.metrics&&<>
      <h4>Indicadores na geração do relatório</h4>
      <p>Incidentes simulados · {d.metrics.total} · {d.metrics.approved} aprovados · {d.metrics.hours} horas estimadas a duas por ocorrência</p>
      <p>{d.metrics.risk} · {d.decision}</p><p>{d.lessons}</p>
      <button onClick={async()=>set(await send('files',{id:d.id}))}>Abrir controle</button>
      {file&&<a download="controle.xlsx" href={'data:application/octet-stream;base64,'+file.content}>Baixar controle</a>}
    </>}
    {next&&<button onClick={()=>send(next[0],{id:d.id})}>{next[1]}</button>}
  </article>
}
export default function OpsKit({data,send}){
  return <AreaKit title="Kit de Operações" data={data} send={send}>
    <button onClick={()=>send('open')}>Simular incidente na fila</button>
    {data.cases.map(d=><Case key={d.id} d={d} send={send}/>)}
  </AreaKit>
}
