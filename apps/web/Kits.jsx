import React,{useState} from 'react'

const TYPES={area:'Área',persona:'Persona',skill:'Skill',tool:'Ferramenta',kit:'Kit'}
const ACTIONS={Rascunho:[['submit','Enviar para revisão']],'Em revisão':[['approve','Aprovar']],Aprovado:[['activate','Ativar']],
  Ativo:[['suspend','Suspender']],Suspenso:[['resume','Retomar']]}
const form=e=>Object.fromEntries([...new FormData(e.currentTarget)])
const json=(text,fallback)=>{try{return text?JSON.parse(text):fallback}catch{return null}}

function Item({type,x,send,names}){
  const [reason,setReason]=useState('')
  return <article aria-label={TYPES[type]+' '+x.name}>
    <p><strong>{x.name}</strong> · {x.status} · versão {x.version}{x.area?' · '+x.area:''} · autor {x.author}{x.approver?' · aprovado por '+x.approver:''}</p>
    {type==='persona'&&<p>{x.role} · tom {x.tone} · responsável humano {x.human} · revisor: {x.reviewer}</p>}
    {type==='tool'&&<p>Risco {x.risk} · executor {x.executor} · {x.limits?.calls_per_minute}/min · {x.limits?.timeout_s}s · custo {x.cost} · origem {x.origin} · licença {x.license}</p>}
    {type==='kit'&&<p>Skills: {x.skills.map(s=>names[s]).join(', ')||'nenhuma'} · Ferramentas: {x.tools.map(t=>names[t]).join(', ')||'nenhuma'}</p>}
    {type==='skill'&&x.test_results&&<p>Testes: {x.test_results.filter(t=>t.passed).length}/{x.test_results.length} aprovados</p>}
    {type!=='area'&&<div className="actions">
      {(ACTIONS[x.status]||[]).map(([op,label])=><button key={op} disabled={op==='suspend'&&!reason.trim()} onClick={()=>send(op,{type,id:x.id,reason})}>{label}</button>)}
      {x.status!=='Revogado'&&<><label>Motivo (suspender ou revogar)<input value={reason} onChange={e=>setReason(e.target.value)}/></label>
        <button disabled={!reason.trim()} onClick={()=>send('revoke',{type,id:x.id,reason})}>Revogar</button></>}
    </div>}
  </article>
}

export default function Kits({data,send}){
  const [type,setType]=useState('persona')
  const [agent,setAgent]=useState('')
  const [bad,setBad]=useState('')
  const it=data.items
  const names=Object.fromEntries(Object.values(it).flat().map(x=>[x.id,x.name]))
  const active=k=>it[k].filter(x=>x.status==='Ativo')
  const areas=it.area.filter(x=>x.status!=='Revogado').map(x=>x.name)
  const agents=Object.entries(data.agents).filter(([,v])=>v.status==='Ativo')
  const eff=agent&&data.effective[agent]
  function create(e){
    e.preventDefault();setBad('')
    const f=form(e),d={name:f.name,area:f.area}
    if(type==='persona')Object.assign(d,{role:f.role,tone:f.tone,responsibilities:f.responsibilities,limits:f.limits,excellence:f.excellence,reviewer:f.reviewer,human:f.human})
    if(type==='skill')Object.assign(d,{instructions:f.instructions,inputs:[f.input_name],outputs:[f.output_name],
      examples:[{input:f.test_input,output:f.example_output}],tests:[{input:f.test_input,expect:f.expect}]})
    if(type==='tool'){
      const input=json(f.input_schema),output=json(f.output_schema)
      if(!input||!output)return setBad('Esquema JSON inválido')
      Object.assign(d,{risk:f.risk,executor:f.executor,input,output,scopes:f.scopes?f.scopes.split(',').map(s=>s.trim()).filter(Boolean):[],
        limits:{calls_per_minute:Number(f.calls),timeout_s:Number(f.timeout)},cost:f.cost,origin:f.origin,license:f.license})
    }
    if(type==='kit'){const fd=new FormData(e.currentTarget);Object.assign(d,{skills:fd.getAll('skills'),tools:fd.getAll('tools')})}
    send('create',{type,data:d})
  }
  return <section>
    <h2>Personas e kits</h2>
    <p>Persona é o papel; skill é instrução versionada; ferramenta é contrato tipado com risco e executor; kit reúne skills e ferramentas. Um agente só usa o que o kit ativo da sua persona concede. Aprovação e ativação exigem pessoa diferente do autor.</p>
    <p>Módulo {data.enabled?'ativado':'desativado'} neste ambiente · migração {data.migration?data.migration.state:'não aplicada'}</p>
    <div className="actions">
      <button onClick={()=>send('flag',{enabled:!data.enabled})}>{data.enabled?'Desativar módulo':'Ativar módulo'}</button>
      <button onClick={()=>send('migrate',{})}>Aplicar migração do catálogo</button>
      <button onClick={()=>send('rollback',{})}>Reverter migração</button>
    </div>

    <h3>Novo item</h3>
    <label>Tipo<select value={type} onChange={e=>setType(e.target.value)}>{Object.entries(TYPES).map(([k,v])=><option key={k} value={k}>{v}</option>)}</select></label>
    <form key={type} className="decision" onSubmit={create}>
      <label>Nome<input name="name" required/></label>
      {type!=='area'&&type!=='tool'&&<label>Área<select name="area" required><option value="">Selecione</option>{areas.map(a=><option key={a}>{a}</option>)}</select></label>}
      {type==='persona'&&<>
        <label>Papel<input name="role" required/></label><label>Tom<input name="tone" required/></label>
        <label>Responsabilidades<input name="responsibilities" required/></label><label>Limites<input name="limits" required/></label>
        <label>Critério de excelência<input name="excellence" required/></label><label>Revisor obrigatório (outra persona)<input name="reviewer" required/></label>
        <label>Responsável humano<select name="human" required><option value="">Selecione</option>{data.people.map(p=><option key={p}>{p}</option>)}</select></label></>}
      {type==='skill'&&<>
        <label>Instruções<textarea name="instructions" required minLength={10}/></label>
        <label>Nome da entrada<input name="input_name" required/></label><label>Nome da saída<input name="output_name" required/></label>
        <label>Entrada de teste<input name="test_input" required/></label><label>Saída do exemplo<input name="example_output" required/></label>
        <label>Resultado esperado no teste<input name="expect" required/></label></>}
      {type==='tool'&&<>
        <label>Classe de risco<select name="risk" required>{data.risks.map(r=><option key={r}>{r}</option>)}</select></label>
        <label>Executor<select name="executor" required>{data.executors.map(r=><option key={r}>{r}</option>)}</select></label>
        <label>Esquema de entrada (JSON)<textarea name="input_schema" required defaultValue={'{"type":"object","properties":{"texto":{"type":"string"}},"required":["texto"]}'}/></label>
        <label>Esquema de saída (JSON)<textarea name="output_schema" required defaultValue={'{"type":"object","properties":{"resultado":{"type":"string"}}}'}/></label>
        <label>Escopos (separados por vírgula)<input name="scopes"/></label>
        <label>Chamadas por minuto<input name="calls" type="number" min="1" max="600" defaultValue="30" required/></label>
        <label>Tempo limite (s)<input name="timeout" type="number" min="1" max="120" defaultValue="10" required/></label>
        <label>Custo<input name="cost" required defaultValue="sem custo"/></label><label>Origem<input name="origin" required/></label>
        <label>Licença<input name="license" required/></label></>}
      {type==='kit'&&<>
        <fieldset><legend>Skills ativas</legend>{active('skill').map(x=><label key={x.id}><input type="checkbox" name="skills" value={x.id}/>{x.name}</label>)}</fieldset>
        <fieldset><legend>Ferramentas ativas</legend>{active('tool').map(x=><label key={x.id}><input type="checkbox" name="tools" value={x.id}/>{x.name}</label>)}</fieldset></>}
      <button>Criar {TYPES[type].toLowerCase()}</button>
      {bad&&<p role="alert">{bad}</p>}
    </form>

    {Object.keys(TYPES).map(k=><details key={k} open={k==='persona'||k==='kit'}><summary>{TYPES[k]} ({it[k].length})</summary>
      {it[k].map(x=><Item key={x.id} type={k} x={x} send={send} names={names}/>)}</details>)}

    <h3>Atribuições</h3>
    <form className="decision" onSubmit={e=>{e.preventDefault();const f=form(e);send('assign',{type:'agent',agent:f.agent,persona:f.persona})}}>
      <label>Agente<select name="agent" required><option value="">Selecione</option>{agents.map(([k,v])=><option key={k} value={k}>{v.name}</option>)}</select></label>
      <label>Persona<select name="persona" required><option value="">Selecione</option>{active('persona').map(x=><option key={x.id} value={x.id}>{x.name} · {x.area}</option>)}</select></label>
      <button>Atribuir persona ao agente</button>
    </form>
    <form className="decision" onSubmit={e=>{e.preventDefault();const f=form(e);send('assign',{type:'kit',persona:f.persona,kit:f.kit,scope:f.scope,sector:f.sector||'',mode:f.mode})}}>
      <label>Persona<select name="persona" required><option value="">Selecione</option>{active('persona').map(x=><option key={x.id} value={x.id}>{x.name} · {x.area}</option>)}</select></label>
      <label>Kit<select name="kit" required><option value="">Selecione</option>{active('kit').map(x=><option key={x.id} value={x.id}>{x.name}</option>)}</select></label>
      <label>Escopo<select name="scope" required>{data.scopes.map(s=><option key={s}>{s}</option>)}</select></label>
      <label>Setor (se escopo setor)<input name="sector"/></label>
      <label>Modo<select name="mode" required><option value="conceder">conceder</option><option value="negar">negar</option></select></label>
      <button>Atribuir kit à persona</button>
    </form>
    <ul aria-label="Atribuições ativas">{data.bindings.map(b=><li key={b.id}>{b.type==='agent'?`${data.agents[b.agent]?.name} → ${names[b.persona]}`:`${names[b.persona]} ← ${names[b.kit]} · ${b.scope}${b.sector?' '+b.sector:''} · ${b.mode}`}
      <button onClick={()=>send('unassign',{id:b.id})}>Remover</button></li>)}</ul>

    <h3>Permissões efetivas</h3>
    <label>Agente<select value={agent} onChange={e=>setAgent(e.target.value)}><option value="">Selecione</option>{agents.map(([k,v])=><option key={k} value={k}>{v.name}</option>)}</select></label>
    {eff&&<div aria-label="Permissões efetivas">
      <p>Persona: {eff.persona_name||'nenhuma'}{eff.reason?' · '+eff.reason:''}</p>
      <p>Kits: {eff.kits.map(k=>names[k]).join(', ')||'nenhum'}</p>
      <ul aria-label="Ferramentas permitidas">{eff.tool_names?.map(n=><li key={n}>{n}</li>)}</ul>
      <p>Skills: {eff.skills.map(k=>names[k]).join(', ')||'nenhuma'}</p>
    </div>}

    <h3>Simular chamada sem efeito</h3>
    <form className="decision" onSubmit={e=>{e.preventDefault();const f=form(e);const input=json(f.input,{});if(input===null)return setBad('Entrada JSON inválida');send('simulate',{agent:f.agent,tool:f.tool,input})}}>
      <label>Agente<select name="agent" required><option value="">Selecione</option>{agents.map(([k,v])=><option key={k} value={k}>{v.name}</option>)}</select></label>
      <label>Ferramenta<select name="tool" required><option value="">Selecione</option>{it.tool.filter(x=>x.status!=='Revogado').map(x=><option key={x.id} value={x.id}>{x.name} · {x.status}</option>)}</select></label>
      <label>Entrada (JSON)<textarea name="input" defaultValue='{"texto":"exemplo"}'/></label>
      <button>Simular</button>
    </form>

    <h3>Comparar versões</h3>
    <form className="decision" onSubmit={e=>{e.preventDefault();const f=form(e);send('compare',{id:f.id,a:Number(f.a),b:Number(f.b)})}}>
      <label>Item<select name="id" required><option value="">Selecione</option>{Object.values(it).flat().filter(x=>x.version>1).map(x=><option key={x.id} value={x.id}>{x.name} · v{x.version}</option>)}</select></label>
      <label>Versão A<input name="a" type="number" min="1" defaultValue="1" required/></label>
      <label>Versão B<input name="b" type="number" min="1" defaultValue="2" required/></label>
      <button>Comparar</button>
    </form>
  </section>
}
