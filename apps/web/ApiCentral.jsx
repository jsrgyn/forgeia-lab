import React,{useState} from 'react'

const numbers={timeout:['Tempo limite (s)',5],rate:['Chamadas por minuto',30],retries:['Tentativas adicionais',2],backoff:['Espera (s)',0.2],cache:['Cache (s)',0],max_pages:['Máximo de páginas',3]}
export default function ApiCentral({data,send}){
  const [selected,select]=useState('')
  const [result,show]=useState(null)
  const [pending,confirm]=useState(null)
  const [error,fail]=useState('')
  const conn=data.connections.find(c=>c.id===selected)
  const id=conn?.id
  async function run(op,args={}){
    fail('');show(null);confirm(null)
    const r=await send(op,{id,...args})
    if(!r)return
    if(op==='create')select(r.id)
    if(r.confirm)confirm({...args,confirm:r.confirm})
    show(r.operations&&r.id?{nome:r.name,versão:r.version,estado:r.status}:r)
  }
  const submit=fn=>e=>{
    e.preventDefault()
    const form=new FormData(e.currentTarget)
    try{fn(Object.fromEntries(form),form)}catch{fail('Confira a sintaxe dos campos JSON.')}
  }
  function configure(f,form){
    const config={...f,headers:JSON.parse(f.headers||'{}'),mock:true,base_url:'http://mock',
      private:!!f.private,scopes:form.getAll('scopes'),idempotency:!!f.idempotency,pagination:{type:f.pagination}}
    for(const key of Object.keys(numbers))config[key]=Number(f[key])
    run(id?'edit':'create',id?{data:config}:config)
  }
  return <section style={{overflowWrap:'anywhere'}}>
    <h2>Central de APIs</h2>
    <p>Somente a loja fictícia local aceita chamadas. Use dados inventados. Cadastre apenas nomes de referência, nunca credenciais.</p>
    <button onClick={()=>run('flag',{enabled:!data.enabled})}>{data.enabled?'Desativar':'Ativar'} central</button>
    {data.enabled&&<>
      <details><summary>Referências do cofre</summary>
        <form className="decision" onSubmit={submit(f=>run('vault_add',f))}><label>Nome da referência<input name="name" required/></label><button>Criar referência</button></form>
        {data.vault.map(v=><p key={v.id}>{v.name} · {v.status} {v.status==='Ativa'&&<button onClick={()=>run('vault_revoke',{id:v.id})}>Revogar referência {v.name}</button>}</p>)}
      </details>
      <label>Conexão<select value={selected} onChange={e=>{select(e.target.value);show(null);confirm(null);fail('')}}>
        <option value="">Nova conexão</option>{data.connections.map(c=><option key={c.id} value={c.id}>{c.name} · v{c.version} · {c.status}</option>)}
      </select></label>
      <details key={id||'new'} open={!id}><summary>Configurar conexão</summary>
        <form className="decision" onSubmit={submit(configure)}>
          <label>Nome da conexão<input required name="name" defaultValue={conn?.name} pattern="[a-z][a-z0-9\-]{1,39}"/></label>
          <label>Tipo<select name="type" defaultValue={conn?.type}>{data.kinds.map(k=><option key={k}>{k}</option>)}</select></label>
          <label>Autenticação<select name="auth" defaultValue={conn?.auth}>{data.auth.map(k=><option key={k} disabled={k==='mtls'}>{k}</option>)}</select></label>
          <label>Referência<select name="vault" defaultValue={conn?.vault}><option value="">Sem referência</option>{data.vault.filter(v=>v.status==='Ativa').map(v=><option key={v.id} value={v.id}>{v.name}</option>)}</select></label>
          <label>Endereço permitido<input readOnly value="http://mock (loja local)"/></label>
          <label><input type="checkbox" name="private" required defaultChecked={conn?.private}/>Autorizar rede local</label>
          <label>Motivo do acesso local<input name="private_reason" required defaultValue={conn?.private_reason}/></label>
          <label>Cabeçalhos públicos (JSON)<textarea name="headers" defaultValue={JSON.stringify(conn?.headers||{})}/></label>
          {Object.entries(numbers).map(([key,[label,value]])=><label key={key}>{label}<input required name={key} type="number" step={key==='backoff'?0.1:1} defaultValue={conn?.[key]??value}/></label>)}
          <label>Paginação<select name="pagination" defaultValue={conn?.pagination.type}><option>nenhuma</option><option>cursor</option></select></label>
          <label><input type="checkbox" name="idempotency" defaultChecked={conn?.idempotency??true}/>Idempotência</label>
          {['read','write'].map((k,i)=><label key={k}><input type="checkbox" name="scopes" value={k} defaultChecked={conn?.scopes.includes(k)??!i}/>{i?'Escrita':'Leitura'}</label>)}
          <button>{id?'Salvar nova versão':'Criar conexão'}</button>
        </form>
      </details>
      {id&&<article key={id}>
        <h3>{conn.name} · v{conn.version} · {conn.status}</h3>
        <details><summary>Histórico de versões</summary>{data.history[id].map(v=><p key={v.seq}>v{v.version} · {v.status} · {v.actor} · {v.reason}</p>)}</details>
        {conn.status!=='Revogada'&&<>
          <button onClick={()=>run('test')}>Testar conexão</button>
          <form className="decision" onSubmit={submit(f=>run('import',f.doc.trim()?{document:JSON.parse(f.doc)}:{}))}>
            <label>Contrato ou coleção em JSON (vazio importa OpenAPI da loja)<textarea name="doc"/></label><button>Importar contrato</button>
          </form>
          {conn.status==='Rascunho'&&<button onClick={()=>run('activate')}>Ativar como revisor</button>}
          <form className="decision" onSubmit={submit(f=>run(f.action,{reason:f.reason}))}>
            <label>Ação<select name="action">{conn.status==='Ativa'&&<option value="suspend">Suspender</option>}{conn.status==='Suspensa'&&<option value="resume">Retomar</option>}<option value="revoke">Revogar</option></select></label>
            <label>Motivo da ação<input required name="reason"/></label><button>Aplicar ação</button>
          </form>
          {Object.keys(conn.operations).length>0&&<form onSubmit={submit((_,f)=>run('generate',{operations:f.getAll('op')}))}>
            <h4>Operações de {conn.contract.title}</h4>
            {Object.entries(conn.operations).map(([k,o])=><label key={k}><input name="op" type="checkbox" value={k}/>{o.method} {o.path} · {k}</label>)}
            <button>Gerar ferramentas em rascunho</button><p>Em Personas e kits, aprove e ative as ferramentas e atribua os kits às personas.</p>
          </form>}
          {conn.status==='Ativa'&&<form className="decision" onChange={()=>{confirm(null);show(null)}} onSubmit={submit(f=>run('call',{...f,input:JSON.parse(f.input)}))}>
            <label>Agente<select name="agent" required>{Object.entries(data.agents).map(([k,n])=><option key={k} value={k}>{n}</option>)}</select></label>
            <label>Ferramenta<select name="tool" required>{data.tools.filter(t=>t.api.connection===id).map(t=><option key={t.id} value={t.id}>{t.name} · {t.risk} · {t.status}</option>)}</select></label>
            <label>Entrada JSON<textarea name="input" defaultValue="{}"/></label><button>Executar leitura ou pré-visualizar escrita</button>
          </form>}
        </>}
      </article>}
    </>}
    {error&&<p role="alert">{error}</p>}
    {result&&<pre style={{whiteSpace:'pre-wrap'}}>{JSON.stringify(result,null,2)}</pre>}
    {pending&&data.enabled&&conn?.status==='Ativa'&&<button onClick={()=>run('call',pending)}>Confirmar escrita</button>}
  </section>
}
