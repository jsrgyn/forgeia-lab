import React,{useState} from 'react'

const PROMPT_TESTS=[{variables:{tema:'Aurora',limite:'3'},expected:'Resuma Aurora em português, em até 3 frases.'}]

export default function Technical({data,send}){
  const [kind,pick]=useState('HTML5')
  const [result,show]=useState()
  const tool=data.tools[kind]
  async function analyze(e){
    e.preventDefault()
    const f=Object.fromEntries(new FormData(e.currentTarget))
    let args={type:kind,source:f.source}
    if(kind==='SQL')args.alias=f.alias
    if(kind==='Prompts'){
      try{args={...args,name:f.name,variables:JSON.parse(f.variables),tests:JSON.parse(f.tests)}}
      catch{return show({ok:false,detail:'Confira o JSON das variáveis e da regressão.'})}
    }
    show(await send('lint',args))
  }
  const registered=Object.keys(data.registered||{}).length
  return <section style={{overflowWrap:'anywhere'}}>
    <h2>Ferramentas técnicas</h2>
    <p>Linters abertos e execução no serviço isolado tools67: sem rede, raiz somente leitura, sem capacidades, usuário sem privilégio e limites por processo. SQL só por alias somente leitura da etapa 48. Git só em repositório e bare descartáveis. SSH só no host efêmero com chave nova a cada pedido. A entrada é tratada como dado.</p>
    {!data.enabled&&<p role="status">Disponível somente no perfil de simulação.</p>}
    <p>Catálogo de kits: {registered}/{Object.keys(data.tools).length} ferramentas registradas. {registered<Object.keys(data.tools).length&&<button type="button" onClick={()=>send('register',{})}>Registrar no catálogo de kits</button>}</p>
    <label>Ferramenta<select name="kind" value={kind} onChange={e=>{pick(e.target.value);show(null)}}>{Object.keys(data.tools).map(k=><option key={k}>{k}</option>)}</select></label>
    <p>{tool.linter} · risco {tool.risk} · permissão {tool.scope} · custo zero{tool.executes?' · executa no serviço isolado':''}</p>
    <form key={kind} className="decision" onSubmit={analyze}>
      <label>Entrada<textarea name="source" required rows="8" maxLength={tool.limit} defaultValue={tool.example}/></label>
      {kind==='SQL'&&<label>Alias da etapa 48<input name="alias" required/></label>}
      {kind==='Prompts'&&<>
        <label>Nome na biblioteca<input name="name" defaultValue="Resumo de projeto" maxLength={40}/></label>
        <label>Variáveis<textarea name="variables" defaultValue={JSON.stringify(PROMPT_TESTS[0].variables)}/></label>
        <label>Regressão<textarea name="tests" defaultValue={JSON.stringify(PROMPT_TESTS)}/></label>
      </>}
      <button>Analisar entrada</button>
    </form>
    {result&&<article aria-label="Resultado da análise">
      <h3>{result.ok?'Entrada válida':'Entrada recusada'}</h3>
      <p>{result.linter} · {result.detail}</p>
      {result.findings?.length>0&&<ul aria-label="Apontamentos">{result.findings.map((f,i)=><li key={i}>{f.level} · {f.rule} · linha {f.line} · {f.message}</li>)}</ul>}
      {result.formatted&&<pre style={{whiteSpace:'pre-wrap'}}>{result.formatted}</pre>}
      {result.run&&<p>Execução isolada · código {result.run.exit} · {result.run.seconds} s</p>}
      {result.run?.stdout&&<pre aria-label="Saída padrão" style={{whiteSpace:'pre-wrap'}}>{result.run.stdout}</pre>}
      {result.run?.stderr&&<pre aria-label="Saída de erro" style={{whiteSpace:'pre-wrap'}}>{result.run.stderr}</pre>}
      {result.steps&&<ol aria-label="Passos Git">{result.steps.map((s,i)=><li key={i}>{s.line} · {s.exit}<pre style={{whiteSpace:'pre-wrap'}}>{s.stdout}</pre></li>)}</ol>}
      {result.bare&&<p>Bare descartável · {result.bare.join(' · ')||'vazio'}</p>}
      {result.host_key&&<p>Host efêmero {result.host_key} · chaves removidas: {result.ephemeral_removed?'sim':'não'}</p>}
      {result.plan&&<p>Plano · {result.plan.join(' · ')}</p>}
      {result.rows&&<p>Linhas · {result.rows.map(r=>r.join(', ')).join(' | ')}</p>}
      {result.score!=null&&<p>Regressão · {Math.round(result.score*100)}%{result.version?` · salvo como v${result.version}`:''}</p>}
      <p>{result.label}</p>
    </article>}
    <details><summary>Biblioteca de prompts</summary>{Object.entries(data.prompts).map(([name,vs])=><div key={name}><h4>{name}</h4>{vs.map(v=><p key={v.id}>v{v.version} · {v.actor} · regressão {Math.round(v.score*100)}% · {v.template}</p>)}</div>)}</details>
  </section>
}
