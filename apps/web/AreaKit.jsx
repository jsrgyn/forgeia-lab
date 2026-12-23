import React,{useState} from 'react'


export function Status({title,s,send}){
  return <article aria-label={title}>
    <h3>{title}</h3>
    <p>Kit: {s.kit?`${s.kit.name} v${s.kit.version} · ${s.kit.status}`:'não preparado'} · Agente: {s.agent?.name||'—'} · Persona efetiva: {s.agent?.effective?.persona_name||'nenhuma'}</p>
    {s.skills.length>0&&<ul aria-label={'Skills de '+title}>{s.skills.map(k=><li key={k.id}>
      {k.name} v{k.version} · {k.status} · avaliação {k.evaluation?`${Math.round(k.evaluation.score*100)}% (${k.evaluation.tests} testes, ${k.evaluation.ms} ms)`:'pendente'}
      {' '}<button type="button" onClick={()=>send('evaluate',{id:k.id})}>Avaliar {k.name}</button></li>)}</ul>}
    {s.tools.length>0&&<p>Ferramentas: {s.tools.map(t=>`${t.name} (${t.risk}, ${t.status})`).join(' · ')}</p>}
  </article>
}
export function AreaKit({title,data,send,children}){
  return <section style={{overflowWrap:'anywhere'}}>
    <h2>{title}</h2>
    <p>Simulação com dados fictícios. Conteúdo gerado por IA exige revisão humana. Nenhum envio externo.</p>
    <button onClick={()=>send('setup')}>Preparar rascunhos</button>
    <button onClick={()=>send('agents')}>Criar agente</button>
    <Status title={data.status.persona?.name||'Persona'} s={data.status} send={send}/>
    {data.operator&&<p>Verificação independente · {data.operator.agent?.effective?.persona_name||"aguardando atribuição"}</p>}
    <p>Para ativar, avalie as habilidades e conclua revisão, aprovação e atribuição em Personas e kits.</p>
    {data.adapters.map(name=><p key={name}>{name} · desativado</p>)}
    {children}
  </section>
}
