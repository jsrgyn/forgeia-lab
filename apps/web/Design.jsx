import React,{useState} from 'react'
async function encode(f){return btoa(Array.from(new Uint8Array(await f.arrayBuffer()),x=>String.fromCharCode(x)).join(''))}
const values=e=>{e.preventDefault();return Object.fromEntries(new FormData(e.currentTarget))}
function Preview({d}){
 const [state,pick]=useState('principal')
 const t=k=>d.tokens[k]?.value
 const screen=d.screens.find(s=>s.state===state)
 const svg=Object.values(d.assets).map(v=>v[v.length-1]).find(a=>a.kind==='svg')
 return <figure aria-label="Protótipo local">
  <div role="tablist">{d.screens.map(s=><button key={s.state} role="tab" aria-selected={s.state===state} onClick={()=>pick(s.state)}>{s.state}</button>)}</div>
  <div style={{background:t('color.background'),color:t('color.text'),padding:16,maxWidth:'100%'}}>
   <h4>{screen.title}</h4>
   {state==='principal'&&svg&&<img alt={svg.alt} style={{maxWidth:'100%'}} src={'data:image/svg+xml;charset=utf-8,'+encodeURIComponent(svg.content)}/>}
   {screen.message&&<p role={state==='erro'?'alert':'status'} style={{color:t('color.text'),fontWeight:600}}>{screen.message}</p>}
   <button style={{minHeight:t('size.target'),outlineColor:t('color.focus')}}>Ação principal</button>
  </div>
  <figcaption>Protótipo local revisável · versão {d.version} · sem publicação externa</figcaption>
 </figure>
}
function Card({d,data,send}){
 const id=d.id
 const own=d.author===data.self
 return <article>
  <h3>{d.briefing.title} · {d.stage} · v{d.version}</h3>
  <p>Autoria {d.author}{d.demand&&' · demanda '+d.demand} · {d.briefing.goal}</p>
  <ol aria-label="Fluxo">{data.stages.map(s=><li key={s} aria-current={s===d.stage?'step':undefined}>{s}</li>)}</ol>
  {own&&data.role==='Autoria'&&<details><summary>Editar etapas</summary>
   <form onSubmit={e=>send('journey',{id,steps:values(e).steps.split('\n').map(x=>x.trim()).filter(Boolean)})}>
    <label>Jornada, um passo por linha<textarea name="steps" required defaultValue={d.journey.join('\n')}/></label><button>Salvar jornada</button></form>
   <form onSubmit={e=>{const v=values(e);send('wireframe',{id,screens:['principal','vazio','erro'].map(s=>({state:s,title:v['t_'+s],message:v['m_'+s]||''}))})}}>
    {['principal','vazio','erro'].map(s=><fieldset key={s}><legend>Estado {s}</legend>
     <label>Título {s}<input name={'t_'+s} required/></label><label>Mensagem {s}<input name={'m_'+s} required={s!=='principal'}/></label></fieldset>)}
    <button>Salvar wireframe</button></form>
   <form onSubmit={async e=>{e.preventDefault();const f=e.currentTarget.file.files[0];if(f)send('tokens',{id,tokens:JSON.parse(await f.text())})}}>
    <label>Tokens de design (JSON W3C)<input name="file" type="file" accept=".json,application/json" required/></label><button>Importar tokens</button></form>
   <form onSubmit={async e=>{e.preventDefault();const f=e.currentTarget;const file=f.file.files[0];if(!file)return
     const v=Object.fromEntries(new FormData(f));delete v.file
     send('asset',{...v,id,name:file.name.toLowerCase(),data:await encode(file)})}}>
    <label>Ativo SVG ou PNG<input name="file" type="file" accept=".svg,.png" required/></label>
    <label>Ferramenta de origem<select name="adapter">{Object.keys(data.adapters).map(x=><option key={x}>{x}</option>)}</select></label>
    <label>Origem ou link<input name="origin" required/></label>
    <label>Licença<select name="license">{data.licenses.map(x=><option key={x}>{x}</option>)}</select></label>
    <label>Texto alternativo<input name="alt"/></label><button>Importar ativo</button></form>
   <form onSubmit={e=>{const v=values(e);e.preventDefault();send('responsive',{id,layout:v.layout,breakpoints:[...e.currentTarget.querySelectorAll('input[name=bp]:checked')].map(x=>Number(x.value))})}}>
    <fieldset><legend>Pontos de quebra</legend>{data.breakpoints.map(b=><label key={b}><input type="checkbox" name="bp" value={b} defaultChecked={d.responsive.breakpoints?.includes(b)}/>{b} px</label>)}</fieldset>
    <label>Especificação responsiva<input name="layout" required defaultValue={d.responsive.layout}/></label><button>Salvar especificação</button></form>
   <button onClick={()=>send('prototype',{id})}>Gerar protótipo local</button>
   <button onClick={()=>send('review',{id})}>Executar revisão automática</button>
  </details>}
  {Object.entries(d.assets).map(([n,v])=><p key={n}>Ativo {n} · v{v.length} · {v[v.length-1].adapter} · {v[v.length-1].license} · {v[v.length-1].hash.slice(0,12)}{v[v.length-1].removed?' · '+v[v.length-1].removed+' itens removidos na sanitização':''}</p>)}
  {d.prototype&&<Preview d={d}/>}
  {d.review&&<section aria-label="Revisão automática"><h4>{d.review.kind} · {d.review.passed?'aprovada':'reprovada'} · contraste {d.review.ratio}:1</h4>
   <ul>{Object.entries(d.review.checks).map(([k,v])=><li key={k}>WCAG {k} {v.name} · {v.ok?'atende':'não atende'}</li>)}</ul>
   <p>Heurística sobre a especificação. Não substitui teste de usabilidade com pessoas.</p></section>}
  <p>Teste com pessoas · {d.usability?`${d.usability.participants} participantes, registrado por ${d.usability.actor}`:'não realizado'}</p>
  {data.role==='QA'&&d.review?.passed&&!d.usability&&<form onSubmit={e=>{const v=values(e);send('usability',{id,participants:Number(v.participants),tasks:v.tasks,findings:v.findings,consent:v.consent==='on'})}}>
   <label>Participantes<input name="participants" type="number" min="1" max="20" required/></label>
   <label>Tarefas<input name="tasks" required/></label><label>Achados<input name="findings" required/></label>
   <label><input type="checkbox" name="consent" required/>Consentimento registrado</label><button>Registrar teste com pessoas</button></form>}
  {data.role==='Produto'&&d.stage==='Aprovação'&&!d.approval&&<form onSubmit={e=>send('approve',{id,reason:values(e).reason})}>
   <label>Motivo da aprovação<input name="reason" required/></label><button>Aprovar design</button></form>}
  {d.approval&&<p>Aprovado por {d.approval.actor} na versão {d.approval.version}</p>}
  {data.role==='Engenharia'&&d.approval&&!d.handoff&&<button onClick={()=>send('deliver',{id})}>Receber entrega para desenvolvimento</button>}
  {d.handoff&&<p>Entrega recebida por {d.handoff.receiver} · pacote {d.handoff.hash.slice(0,12)} · {d.handoff.package.publication}</p>}
 </article>
}
export default function Design({data,send}){
 const [contract,show]=useState(null)
 return <section><h2>Design e UX</h2>
  <p>Perfil {data.role} · fluxo local · nenhuma publicação externa automática.</p>
  <details><summary>Perfis da equipe de design</summary>
   {Object.entries(data.profiles).map(([k,v])=><p key={k}>{k} · {v.stages.join(', ')} · {v.limits}</p>)}
   <p>Agentes cadastrados · {data.team.map(x=>x.name+' ('+x.function+')').join(', ')||'nenhum'}</p></details>
  <details><summary>Ferramentas e limites</summary>
   {Object.entries(data.adapters).map(([k,v])=><article key={k}><h3>{k} · {v.level}</h3><p>{v.limit}</p><p>Integração externa não verificada · {v.source}</p>
    {v.requests.length>0&&<button onClick={async()=>show(await send('contract',{adapter:k}))}>Validar contrato {k}</button>}</article>)}
   {contract&&<pre role="status">{JSON.stringify(contract.projection)}</pre>}</details>
  {data.role==='Autoria'&&<form onSubmit={e=>send('create',values(e))}><h3>Novo briefing</h3>
   <label>Título<input name="title" required/></label><label>Objetivo<input name="goal" required/></label>
   <label>Público<input name="audience" required/></label><label>Restrições<input name="constraints" required/></label>
   <label>Demanda (opcional)<input name="demand"/></label><button>Criar briefing</button></form>}
  {data.records.length?data.records.map(d=><Card key={d.id} d={d} data={data} send={send}/>):<p>Nenhum design registrado.</p>}
 </section>
}
