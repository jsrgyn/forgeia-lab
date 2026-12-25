import React,{useState} from 'react'
const opts=xs=>xs.map(x=><option key={x}>{x}</option>)
const STEPS=['Cadastrada','Conectada','Testada','Ativa']
export default function Google({data,send,trial}){
  const [out,show]=useState()
  const [agent,setAgent]=useState('')
  const register=e=>{e.preventDefault();const f=new FormData(e.currentTarget),a=Object.fromEntries(f)
    send('register',{...a,operations:f.getAll('operations'),shared_drives:[],delegation:false})}
  return <section style={{overflowWrap:'anywhere'}}>
   <h2>Google Drive e Workspace</h2>
   <p>Ambiente {data.env}. Tokens ficam cifrados no servidor e nunca aparecem aqui, em logs, exportações, API ou MCP. Sem conta autorizada, a prova externa está pendente{trial?'; em simulação use o servidor simulado.':'.'}</p>
   <details><summary>Nova conexão</summary><form onSubmit={register} className="decision">
    <label>Nome<input name="name" required defaultValue="Drive do laboratório"/></label>
    <label>Alias<input name="alias" required pattern="[a-z][a-z0-9\-]{2,30}"/></label>
    <label>Projeto Google Cloud<input name="gcp_project" placeholder="projeto-ficticio"/></label>
    <label>Autenticação<select name="auth">{opts(['OAuth de usuário','Conta de serviço'])}</select></label>
    <label>Client ID OAuth<input name="client_id" required placeholder="000000-laboratorio.apps.googleusercontent.com"/></label>
    <label>Referência do segredo no cofre<input name="client_secret_ref" required placeholder="cofre/google"/></label>
    <label>URI de retorno (HTTPS)<input name="redirect_uri" required/></label>
    <label>ID da pasta raiz<input name="root" required/></label>
    {trial&&<label>Servidor simulado (somente simulação, loopback)<input name="endpoint" placeholder="http://127.0.0.1:porta"/></label>}
    <fieldset><legend>Operações permitidas</legend>{Object.entries(data.operations).map(([k,v])=>
     <label key={k}><input type="checkbox" name="operations" value={k}/>{k} · {v.risk}{v.authorization?' · exige autorização específica':''}</label>)}</fieldset>
    <p>Delegação administrativa não é habilitada.</p><button>Cadastrar</button></form></details>
   {data.connections.map(c=><article key={c.id} aria-label={'Conexão '+c.alias}>
    <h3>{c.name} · {c.alias} · {c.status}</h3>
    <ol aria-label="Etapas">{STEPS.map(s=><li key={s} aria-current={s===c.status?'step':undefined}>{s}</li>)}</ol>
    <p>APIs {c.apis.join(', ')} · escopos mínimos {c.scopes.map(s=>s.split('/').pop()).join(', ')}{c.missing?.length?' · faltam '+c.missing.join(', '):''}</p>
    {c.capabilities&&<p>Capacidades verificadas: {Object.entries(c.capabilities).map(([k,v])=>k+(v?' ✔':' ✘')).join(' · ')}</p>}
    <div className="actions">
     {['Cadastrada','Desconectada'].includes(c.status)&&<button onClick={async()=>show({...await send('authorize',{connection:c.id}),id:c.id})}>Conectar (consentimento)</button>}
     {['Conectada','Testada','Ativa'].includes(c.status)&&<button onClick={async()=>show(await send('test',{connection:c.id}))}>Testar sem alterar</button>}
     {c.status==='Testada'&&<button onClick={()=>send('activate',{connection:c.id})}>Ativar</button>}
     {c.status!=='Revogada'&&<><button onClick={()=>send('disconnect',{connection:c.id})}>Desconectar</button><button onClick={()=>send('revoke',{connection:c.id})}>Revogar</button></>}
    </div>
    {out?.url&&out.id===c.id&&<p>Abra o consentimento: <a href={out.url} target="_blank" rel="noreferrer">{new URL(out.url).host}</a></p>}
    {['Cadastrada','Desconectada'].includes(c.status)&&<form className="decision" aria-label={'Concluir retorno '+c.alias} onSubmit={async e=>{
      e.preventDefault();const form=e.currentTarget;let q
      try{q=new URL(new FormData(form).get('back')).searchParams}catch{return show({id:c.id,problem:'Cole o endereço completo, começando por http'})}
      if(q.get('error')||!q.get('code'))return show({id:c.id,problem:q.get('error')?'Consentimento recusado: '+q.get('error').slice(0,60):'O endereço não contém o código de autorização'})
      if(await send('callback',{connection:c.id,code:q.get('code'),state:q.get('state')||''})){form.reset();show(null)}
     }}><label>Endereço de retorno após o consentimento<input name="back" required autoComplete="off" placeholder={c.redirect_uri+'?code=…'}/></label><button>Concluir conexão</button>
     {out?.id===c.id&&out.problem&&<p role="alert">{out.problem}</p>}</form>}
    {out?.capabilities&&<p>Teste: {out.ok?'aprovado':'pendente'} · pasta {out.root} · {out.changes} alterações</p>}
    <details><summary>Atribuir a agente, setor, líder, orquestrador, processo, atividade ou sessão</summary>
     <form className="decision" onSubmit={e=>{e.preventDefault();const f=new FormData(e.currentTarget),a=Object.fromEntries(f)
       send('assign',{connection:c.id,target:a.target,value:a.value,mode:a.mode,persona:a.persona,actions:f.getAll('actions'),
         folders:a.folders?a.folders.split(',').map(x=>x.trim()):[],formats:[],skills:a.persona?[a.persona]:[]})}}>
      <label>Destino<select name="target">{opts(data.targets)}</select></label>
      <label>Identificador (agente ou valor)<input name="value" list={'ag-'+c.id} required/></label>
      <datalist id={'ag-'+c.id}>{Object.entries(data.agents).map(([k,v])=><option key={k} value={k}>{v}</option>)}</datalist>
      <label>Modo<select name="mode">{opts(data.modes)}</select></label>
      <label>Persona<select name="persona"><option value="">Nenhuma</option>{data.personas.map(p=><option key={p.alias}>{p.name}</option>)}</select></label>
      <label>Pastas (IDs separados por vírgula)<input name="folders"/></label>
      <fieldset><legend>Ações</legend>{c.operations.map(o=><label key={o}><input type="checkbox" name="actions" value={o}/>{o}</label>)}</fieldset>
      <button>Atribuir</button></form>
     {data.assignments.filter(x=>x.connection===c.id&&x.active).map(x=><p key={x.id}>{x.target} {data.agents[x.value]||x.value} · {x.mode} · {x.persona||'sem persona'} · {x.actions.join(', ')}
      <button onClick={()=>send('unassign',{connection:c.id,assignment:x.id})}>Remover</button></p>)}
     <label>Acesso efetivo do agente<select value={agent} onChange={async e=>{setAgent(e.target.value);show(await send('effective',{connection:c.id,agent:e.target.value}))}}>
      <option value="">Escolha</option>{Object.entries(data.agents).map(([k,v])=><option key={k} value={k}>{v}</option>)}</select></label>
     {out?.allowed&&<p>{out.mode} · {out.allowed.join(', ')||'nenhuma operação'} · origem {out.origins.join(', ')||'—'} {out.reason}</p>}
    </details>
   </article>)}
   <details><summary>Personas sugeridas</summary>{data.personas.map(p=><p key={p.alias}>{p.name} · {p.operations.join(', ')}</p>)}
    <p>Edite-as em Personalidades e especializações. Persona nunca concede acesso.</p></details>
  </section>
}
