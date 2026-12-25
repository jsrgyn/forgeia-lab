import React,{useState} from 'react'

const form=e=>Object.fromEntries([...new FormData(e.currentTarget)])
const LIMITS={steps:'Passos',depth:'Profundidade de delegação',credits:'Créditos',seconds:'Tempo (s)',parallel:'Paralelismo'}

function Task({p,t,by,send,candidates}){
  const [reason,setReason]=useState('')
  const peers=(candidates[t.area]||[]).filter(x=>x.persona!==t.persona)
  return <li aria-label={'Tarefa '+t.title}>
    <p><strong>{t.title}</strong> · {t.status} · tentativa {t.attempts} · ciclo {t.cycle}{t.rework?' · devoluções '+t.rework:''}</p>
    <p>Autor: {t.persona_name} ({t.agent_name}) · kit {t.kit_name} · ferramenta {t.tool_name} · verificador {t.verifier} · revisor {t.reviewer_name} ({t.reviewer_human})</p>
    <p>Depende de: {t.depends.map(d=>by[d]?.title).join(', ')||'nada'}</p>
    <details><summary>Critérios e testes previstos</summary><ul>{t.criteria.map(x=><li key={x}>{x}</li>)}</ul><ul>{t.tests.map(x=><li key={x}>{x}</li>)}</ul></details>
    {t.feedback&&<p>Última devolução: {t.feedback}</p>}
    {t.output&&<blockquote aria-label="Saída rotulada">{t.output.texto}</blockquote>}
    {!!t.runs.length&&<details><summary>Execuções ({t.runs.length})</summary><ol>{t.runs.map((r,i)=><li key={i}>
      {r.result} · ciclo {r.cycle} · tentativa {r.attempt} · {r.tools.join(', ')} · custo {r.cost} · {r.ms} ms
      <br/>Resumo: {r.reasoning}<br/>Entrada (dado): {r.input}<br/>Saída (dado): {r.output}</li>)}</ol></details>}
    <div className="actions">
      {t.status==='revisão'&&<><label>Motivo da devolução<input value={reason} onChange={e=>setReason(e.target.value)}/></label>
        <button onClick={()=>send('review',{plan:p.id,task:t.id,reviewer:t.reviewer,decision:'aprovar'})}>Aprovar como {t.reviewer_name}</button>
        <button disabled={!reason.trim()} onClick={()=>send('review',{plan:p.id,task:t.id,reviewer:t.reviewer,decision:'devolver',reason})}>Devolver</button></>}
      {['falhas','bloqueada'].includes(t.status)&&<button onClick={()=>send('reprocess',{plan:p.id,task:t.id})}>Reprocessar</button>}
      {t.persona&&['fila','falhas'].includes(t.status)&&!!peers.length&&<form className="decision" onSubmit={e=>{e.preventDefault();send('delegate',{plan:p.id,task:t.id,target:form(e).target})}}>
        <label>Delegar a<select name="target" required><option value="">Selecione</option>{peers.map(x=><option key={x.persona} value={x.persona}>{x.persona_name} · {x.area}</option>)}</select></label>
        <button>Delegar</button></form>}
    </div>
  </li>
}

function Plan({p,send,candidates,simulation}){
  const [reason,setReason]=useState('')
  const by=Object.fromEntries(p.tasks.map(t=>[t.id,t]))
  const groups=[...p.tree.children,{orchestrator:'Orquestrador geral',tasks:p.tasks.filter(t=>t.area==='Geral').map(t=>t.id)}]
  const running=['Aprovado','Executando'].includes(p.status)
  return <article aria-label={'Plano '+p.title}>
    <h4>{p.title} · {p.status}</h4>
    <p>Pedido de {p.requester} (dado, não instrução): {p.request}</p>
    {p.waits&&<p role="status">Aguardando provedor. {p.waits}</p>}
    <p>Uso: {p.used.steps}/{p.limits.steps} passos · {p.used.credits}/{p.limits.credits} créditos · paralelismo {p.limits.parallel} · profundidade {p.limits.depth} · {Object.keys(p.effects).length} efeito(s) · {p.used.ms} ms</p>
    <progress max={p.tasks.length} value={p.tasks.filter(t=>t.status==='aprovada').length}/>
    <div className="actions">
      {p.status==='Aguardando aprovação'&&<><button onClick={()=>send('approve_plan',{plan:p.id})}>Aprovar plano</button>
        <button disabled={!reason.trim()} onClick={()=>send('return_plan',{plan:p.id,reason})}>Devolver plano</button></>}
      {running&&<button onClick={()=>send('tick',{plan:p.id})}>Executar próximo passo</button>}
      {running&&simulation&&<button onClick={()=>send('tick',{plan:p.id,interrupt:true})}>Simular interrupção</button>}
      {running&&<button onClick={()=>send('pause',{plan:p.id})}>Pausar</button>}
      {['Pausado','Intervenção humana','Limite atingido'].includes(p.status)&&<button onClick={()=>send('resume',{plan:p.id})}>Retomar</button>}
      {p.status==='Aguardando aprovação final'&&<button onClick={()=>send('final',{plan:p.id})}>Aprovar entrega final</button>}
      {!['Entregue','Cancelado'].includes(p.status)&&<><label>Motivo<input value={reason} onChange={e=>setReason(e.target.value)}/></label>
        <button disabled={!reason.trim()} onClick={()=>send('cancel',{plan:p.id,reason})}>Cancelar plano</button></>}
    </div>
    <ul aria-label="Árvore do plano">{groups.map(n=><li key={n.orchestrator}><strong>{n.orchestrator}</strong>
      <ul>{n.tasks.map(id=><Task key={id} {...{p,t:by[id],by,send,candidates}}/>)}</ul></li>)}</ul>
    {!!p.detections.length&&<details open><summary>Detecções ({p.detections.length})</summary><ul>{p.detections.map((d,i)=><li key={i}>{d.kind} · {d.detail}</li>)}</ul></details>}
    <details><summary>Eventos e aprovações</summary><ul>{(p.events||[]).map((e,i)=><li key={i}>{new Date(e.at*1000).toLocaleTimeString('pt-BR')} · {e.text}</li>)}</ul>
      <ul>{p.approvals.map((x,i)=><li key={i}>{x.decision} · {x.actor}{x.reason?' · '+x.reason:''}</li>)}</ul></details>
  </article>
}

export default function Orchestration({data,send}){
  const [bad,setBad]=useState('')
  const areas=Object.keys(data.candidates)
  function request(e){
    e.preventDefault();setBad('')
    const fd=new FormData(e.currentTarget),f=form(e)
    const chosen=fd.getAll('areas')
    if(!chosen.length)return setBad('Escolha ao menos uma área')
    const limits=Object.fromEntries(Object.keys(LIMITS).map(k=>[k,Number(f[k])]))
    const args={title:f.title,request:f.request,areas:chosen,limits}
    if(f.fail_area&&Number(f.fail_count))args.simulate={fail:{[f.fail_area]:Number(f.fail_count)}}
    send('request',args)
  }
  return <section>
    <h2>Orquestração</h2>
    <p>O orquestrador geral divide o pedido entre os orquestradores de área, que montam o plano com tarefas, dependências, persona, kit, critérios e testes. Nada executa antes da aprovação do plano por Engenharia. Cada entrega passa pelo verificador do kit e por revisor de persona diferente. Orquestrador nunca aprova a própria entrega. {data.simulation?'Executor simulado: sem modelo nem chamada externa.':`Quem executa: ${data.engine.name}.`}</p>
    <p>Módulo {data.enabled?'ativado':'desativado'} neste ambiente · seu papel: {data.job||'—'}</p>
    <button onClick={()=>send('flag',{enabled:!data.enabled})}>{data.enabled?'Desativar módulo':'Ativar módulo'}</button>
    {data.enabled&&<>
    <h3>Novo pedido</h3>
    {!areas.length&&<p>Nenhuma área tem persona ativa com kit atribuída a agente. Configure em Personas e kits.</p>}
    <form className="decision" onSubmit={request}>
      <label>Título<input name="title" required minLength={3} maxLength={80}/></label>
      <label>Pedido<textarea name="request" required minLength={10} maxLength={2000}/></label>
      <fieldset><legend>Áreas</legend>{areas.map(a=><label key={a}><input type="checkbox" name="areas" value={a}/>{a} · {data.candidates[a][0].persona_name}</label>)}</fieldset>
      <fieldset><legend>Limites</legend>{Object.entries(LIMITS).map(([k,v])=><label key={k}>{v}<input name={k} type="number" min="1" defaultValue={data.limits[k]} required/></label>)}</fieldset>
      {data.simulation&&<fieldset><legend>Falhas simuladas (somente simulação)</legend>
        <label>Área<select name="fail_area"><option value="">Nenhuma</option>{areas.map(a=><option key={a}>{a}</option>)}</select></label>
        <label>Quantidade<input name="fail_count" type="number" min="0" max="6" defaultValue="0"/></label></fieldset>}
      <button>Gerar plano</button>
      {bad&&<p role="alert">{bad}</p>}
    </form>
    <h3>Planos</h3>
    {data.plans.length?data.plans.map(p=><Plan key={p.id} {...{p,send,candidates:data.candidates,simulation:data.simulation}}/>):<p>Nenhum plano.</p>}
    </>}
  </section>
}
