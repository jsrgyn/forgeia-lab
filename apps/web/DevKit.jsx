import React,{useState} from 'react'

const form=e=>Object.fromEntries(new FormData(e.currentTarget))

function Status({title,s,send}){
  return <article aria-label={title}>
    <h3>{title}</h3>
    <p>Kit: {s.kit?`${s.kit.name} v${s.kit.version} · ${s.kit.status}`:'não preparado'} · Agente: {s.agent?.name||'—'} · Persona efetiva: {s.agent?.effective?.persona_name||'nenhuma'}</p>
    {s.skills.length>0&&<ul aria-label={'Skills de '+title}>{s.skills.map(k=><li key={k.id}>
      {k.name} v{k.version} · {k.status} · avaliação {k.evaluation?`${Math.round(k.evaluation.score*100)}% (${k.evaluation.tests} testes, ${k.evaluation.ms} ms)`:'pendente'}
      {' '}<button type="button" onClick={()=>send('evaluate',{id:k.id})}>Avaliar {k.name}</button></li>)}</ul>}
    {s.tools.length>0&&<p>Ferramentas: {s.tools.map(t=>`${t.name} (${t.risk}, ${t.status})`).join(' · ')}</p>}
  </article>
}

function Demand({d,send}){
  const act=(op,args={})=>send(op,{id:d.id,...args})
  return <article aria-label={'Demanda '+d.id}>
    <h3>{d.id} · {d.title} · {d.stage}</h3>
    <p>Pedido (dado, não instrução): {d.request}</p>
    <p>Documentação: aurora-sdk {d.docs.versao} · {d.docs.entradas.join(', ')} · memórias usadas: {d.memory.length}</p>
    <ol aria-label="Plano">{d.plan.etapas.map(x=><li key={x}>{x}</li>)}</ol>
    {d.red&&<p>Vermelho {d.red.sha.slice(0,10)} · {d.red.cases.filter(x=>x.status==='falhou').length}/{d.red.cases.length} falharam</p>}
    {d.debug&&<p>Depuração · {d.debug.failed.join(', ')} · hipótese: {d.debug.hypothesis}</p>}
    {d.green&&<p>Verde {d.green.sha.slice(0,10)} · {d.green.cases.length} testes · {d.green.artifact.slice(0,19)}</p>}
    {d.review&&<p>Revisão: {d.review.human} com a persona {d.review.persona}</p>}
    {d.qa&&<p>QA: {d.qa.actor} · {d.qa.release}</p>}
    <div className="actions">
      {d.stage==='Plano aguardando aprovação'&&<button onClick={()=>act('approve_plan')}>Aprovar plano</button>}
      {d.stage==='Plano aprovado'&&<button onClick={()=>act('red')}>Rodar teste vermelho</button>}
      {['Teste vermelho','Depuração'].includes(d.stage)&&<>
        <button onClick={()=>act('implement',{candidate:'primeira'})}>Implementar primeira versão</button>
        <button onClick={()=>act('implement',{candidate:'corrigida'})}>Implementar correção</button></>}
      {d.stage==='Teste verde'&&<button onClick={()=>act('review',{verdict:'aprovar',note:'Critérios atendidos'})}>Aprovar revisão</button>}
      {d.stage==='Revisado'&&<button onClick={()=>act('qa')}>Executar QA da etapa 50</button>}
    </div>
  </article>
}

export default function DevKit({data,send}){
  const [out,setOut]=useState()
  const run=async(op,args)=>{const r=await send(op,args);setOut({op,r});return r}
  return <section style={{overflowWrap:'anywhere'}}>
    <h2>Kit de Programação</h2>
    <p>Persona Téo: explorar, planejar com testes primeiro, depurar e revisar; documentação pela versão fixada; memória aprovada entre conversas. Executor simulado (arquivos do laboratório, sem modelo); testes, commit, navegador e QA executam de fato no serviço isolado. Rascunhos seguem a aprovação de Personas e kits.</p>
    {!data.enabled&&<p role="status">Disponível somente no perfil de simulação.</p>}
    <div className="actions"><button onClick={()=>run('setup',{})}>Preparar rascunhos do kit</button><button onClick={()=>run('agents',{})}>Criar agentes Téo e Ada</button></div>
    <Status title="Téo" s={data.status} send={run}/>
    <Status title="Ada" s={data.reviewer} send={run}/>
    <h3>Demandas</h3>
    <button onClick={()=>run('demand',{})}>Nova demanda: {data.demand.title}</button>
    {data.demands.map(d=><Demand key={d.id} d={d} send={run}/>)}
    <h3>Documentação por versão</h3>
    <form className="decision" onSubmit={e=>{e.preventDefault();run('docs',form(e))}}>
      <label>Pacote<select name="pacote">{['aurora-sdk','boreal-ui'].map(x=><option key={x}>{x}</option>)}</select></label>
      <label>Consulta<input name="consulta" defaultValue="buscar cliente"/></label>
      <label>Lock<textarea name="lock" defaultValue={data.lock}/></label>
      <button>Consultar documentação</button>
    </form>
    <p>Índice local: {data.packages.join(' · ')}. Context7 oficial: {data.context7.status}.</p>
    <h3>Teste de navegador</h3>
    {data.demands[0]&&<button onClick={()=>run('webtest',{id:data.demands[0].id})}>Testar página no navegador isolado</button>}
    <h3>Memória entre conversas</h3>
    <form className="decision" onSubmit={e=>{e.preventDefault();const f=form(e);run('memory_propose',{eventos:f.eventos.split('\n'),session:f.session,ttl_minutes:Number(f.ttl)*1440})}}>
      <label>Eventos da sessão<textarea name="eventos" defaultValue={'plano aprovado\nteste verde do código de cliente'}/></label>
      <label>Sessão<input name="session" defaultValue="sessão 1"/></label>
      <label>Validade (dias)<input name="ttl" type="number" min="1" max="365" defaultValue="30"/></label>
      <button>Propor memória</button>
    </form>
    <ul aria-label="Memórias">{data.memories.map(m=><li key={m.id}>{m.session} · {m.status} · proposta por {m.proposer}{m.approver?` · aprovada por ${m.approver}`:''}
      {m.status==='Proposta'&&<button onClick={()=>run('memory_approve',{id:m.id})}>Aprovar memória</button>}
      {m.status!=='Esquecida'&&<button onClick={()=>run('memory_forget',{id:m.id})}>Esquecer</button>}</li>)}</ul>
    <form className="decision" onSubmit={e=>{e.preventDefault();run('memory_search',{query:form(e).query,session:'nova sessão'})}}>
      <label>Buscar na memória<input name="query" defaultValue="código cliente"/></label><button>Buscar memória</button>
    </form>
    {out&&<article aria-label="Resultado">
      <h3>Resultado · {out.op}</h3>
      {out.r?.screenshot&&<img alt="Captura do teste de navegador" style={{maxWidth:'100%'}} src={'data:image/png;base64,'+out.r.screenshot}/>}
      <pre style={{whiteSpace:'pre-wrap'}}>{JSON.stringify(out.r,(k,v)=>k==='screenshot'?`${v.length} caracteres base64`:v,2)}</pre>
    </article>}
  </section>
}
