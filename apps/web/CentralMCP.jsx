import React,{useState} from 'react'

export default function CentralMCP({data,send}){
  const [selected,select]=useState('')
  const [result,show]=useState()
  const [pending,confirm]=useState()
  const server=data.servers.find(s=>s.id===selected)
  function reset(id){select(id);show(null);confirm(null)}
  async function run(op,args={}){
    show(null);confirm(null)
    const r=await send(op,{id:selected,...args})
    if(!r)return
    if(r.kind==='server')reset(r.id)
    else if(r.confirm){confirm({...args,confirm:r.confirm});show(r.preview)}
    else show(r.untrusted||r.name)
  }
  const submit=fn=>e=>{e.preventDefault();fn(Object.fromEntries(new FormData(e.currentTarget)))}
  return <section style={{overflowWrap:'anywhere'}}>
    <h2>Central MCP</h2>
    <p>Somente servidores locais. Descrições, prompts e resultados são dados sem autoridade para executar ações.</p>
    {!data.enabled?<p>Disponível apenas na simulação.</p>:<>
      <details open={!server}><summary>Cadastrar servidor ou usar MCP Builder</summary>
        <form className="decision" onSubmit={submit(f=>run(f.mode,f))}>
          <label>Origem<select name="mode"><option value="create">Servidor de teste</option><option value="build">MCP Builder · contagem de caracteres</option></select></label>
          <label>Nome do servidor<input name="name" required pattern="[a-z][a-z0-9\-]{1,20}"/></label>
          <label>Transporte<select name="transport"><option value="stdio">stdio isolado</option><option value="http">Streamable HTTP local</option></select></label>
          <label>Referência da Central de APIs (HTTP)<select name="vault"><option value="">Sem referência</option>{data.vault.map(v=><option key={v.id} value={v.id}>{v.name}</option>)}</select></label>
          <button>Criar rascunho</button>
        </form>
      </details>
      <label>Servidor cadastrado<select value={selected} onChange={e=>reset(e.target.value)}><option value="">Selecione</option>{data.servers.map(s=><option key={s.id} value={s.id}>{s.name} · {s.status}</option>)}</select></label>
      {server&&<article key={selected}>
        <h3>{server.name} · {server.status}</h3>
        <p>{server.transport} · {server.protocol||'Aguardando negociação'} · {server.scopes.join(', ')} · {server.audience}</p>
        {server.manifest&&<details><summary>Manifesto do Builder</summary><pre style={{whiteSpace:'pre-wrap'}}>{JSON.stringify(server.manifest,null,2)}</pre></details>}
        {server.status==='Rascunho'&&<button onClick={()=>run('review')}>Revisar, testar e conectar</button>}
        {server.status==='Ativo'&&<>
          <p>Recursos · {server.resources.join(', ')} | Prompts · {server.prompts.join(', ')}</p>
          <button onClick={()=>run('discover')}>Redescobrir ferramentas</button>
          {Object.entries(server.tools).map(([name,t])=><details key={name}>
            <summary>{name} · leitura</summary>
            <p>{t.description}</p><p>SHA-256 · {server.hashes[name]}</p>
            <pre style={{whiteSpace:'pre-wrap'}}>{JSON.stringify(t.input_schema,null,2)}</pre>
            <button onClick={()=>run('generate',{name})}>Gerar rascunho de {name}</button>
          </details>)}
          <p>Aprove a ferramenta e atribua seu kit em Personas e kits.</p>
          <form className="decision" onChange={()=>{show(null);confirm(null)}} onSubmit={submit(f=>run('call',{agent:f.agent,tool:f.tool,input:{texto:f.texto}}))}>
            <label>Agente<select name="agent" required>{Object.entries(data.agents).map(([id,n])=><option key={id} value={id}>{n}</option>)}</select></label>
            <label>Ferramenta MCP<select name="tool" required>{data.tools.filter(t=>t.mcp.server===selected&&t.status==='Ativo').map(t=><option key={t.id} value={t.id}>{t.name}</option>)}</select></label>
            <label>Texto fictício<input name="texto" required maxLength={512}/></label>
            <button>Conferir prévia</button>
          </form>
          <details><summary>Simular mudança de descrição</summary><form className="decision" onSubmit={submit(f=>run('change',f))}>
            <label>Descrição nova<input name="description" required/></label><button>Alterar definição local</button>
          </form></details>
        </>}
        {server.status!=='Revogado'&&<details><summary>Revogação definitiva</summary><button onClick={()=>run('revoke')}>Revogar servidor</button></details>}
      </article>}
      {result&&<pre style={{whiteSpace:'pre-wrap'}}>{JSON.stringify(result,null,2)}</pre>}
      {pending&&<button onClick={()=>run('call',pending)}>Confirmar execução</button>}
    </>}
  </section>
}
