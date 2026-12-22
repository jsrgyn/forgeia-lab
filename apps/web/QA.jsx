import React,{useState} from 'react'
const values=e=>{e.preventDefault();return Object.fromEntries(new FormData(e.currentTarget))}
export default function QA({data,send}){
 const [contract,show]=useState(null)
 const qa=data.role==='QA'
 const dev=['Autoria','Engenharia'].includes(data.role)
 return <section><h2>QA e evidências</h2>
  <p>Perfil {data.role} · casos e resultados mantidos pela Qualidade · QA humano obrigatório antes da janela semanal.</p>
  <details><summary>Ferramentas, edições e limites</summary>
   <h3>Gestão de testes</h3>
   {Object.entries(data.management).map(([k,v])=><article key={k}><p>{k} · {v.api} · {v.level} · integração externa não verificada</p>
    {v.level==='Contrato local'&&<button onClick={async()=>show(await send('contract',{edition:k}))}>Montar requisição {k}</button>}</article>)}
   {contract&&<pre role="status">{JSON.stringify(contract.request)}</pre>}
   <h3>Execução e formatos</h3>
   {Object.entries(data.runners).map(([k,v])=><p key={k}>{k} · {v.level} · {v.format} · {v.installed?'disponível':'não instalado'}</p>)}
  </details>
  {qa&&<form onSubmit={e=>{const v=values(e);send('case',{...v,mandatory:v.mandatory==='on'})}}><h3>Caso de teste</h3>
   <label>Nome do caso<input name="name" required/></label><label>Requisito (demanda)<input name="requirement" required/></label>
   <label>Plano<input name="plan" defaultValue="Regressão"/></label>
   <label>Tipo<select name="type"><option>Funcional</option><option>API</option><option>Desempenho</option></select></label>
   <label><input type="checkbox" name="mandatory" defaultChecked/>Evidência obrigatória</label><button>Salvar caso</button></form>}
  <h3>Casos</h3>
  {data.cases.length?<ul>{data.cases.map(c=><li key={c.id}>{c.name} · {c.requirement} · {c.kind} · {c.mandatory?'obrigatório':'opcional'} · autoria {c.author}</li>)}</ul>:<p>Nenhum caso cadastrado. Sem teste.</p>}
  {qa&&<form onSubmit={async e=>{e.preventDefault();const f=e.currentTarget;const file=f.file.files[0];if(!file)return
    const v=Object.fromEntries(new FormData(f));delete v.file
    const text=await file.text()
    let extra={}
    if(v.format==='runner'){const r=JSON.parse(text);extra={format:'junit',content:r.content,performance:r.performance,sha:r.sha,artifact:r.artifact,environment:r.environment,tests:r.runner,pipeline:r.pipeline,fixture:r.fixture,tool:'Runner isolado'}}
    send('import',{...v,content:text,synthetic:v.synthetic==='on',...extra})}}><h3>Importar resultado</h3>
   <label>Arquivo<input name="file" type="file" required/></label>
   <label>Formato<select name="format"><option value="runner">Runner isolado (JSON)</option><option value="junit">JUnit XML</option><option value="k6">k6 resumo JSON</option><option value="jtl">JMeter JTL CSV</option><option value="jenkins">Jenkins testReport JSON</option><option value="collection">Coleção Postman ou Insomnia</option></select></label>
   <label>Ferramenta<select name="tool">{Object.keys(data.runners).map(x=><option key={x}>{x}</option>)}</select></label>
   <label>SHA<input name="sha" pattern="[0-9a-f]{40}"/></label><label>Artefato<input name="artifact"/></label>
   <label>Ambiente<input name="environment" defaultValue="simulação"/></label><label>Versão dos testes<input name="tests"/></label>
   <label>Pipeline<select name="pipeline"><option value="">Externo</option>{Object.keys(data.pipelines).map(x=><option key={x}>{x}</option>)}</select></label>
   <label><input type="checkbox" name="synthetic"/>Resultado sintético</label><button>Importar resultado</button></form>}
  <h3>Execuções</h3>
  {data.executions.length?data.executions.map(e=><article key={e.id}><p>{e.tool} · {e.pipeline||'externo'} · {e.synthetic?'sintético':'real'} · SHA {e.sha.slice(0,12)} · {e.environment}{e.fixture&&' · fixture '+e.fixture}</p>
   <ul>{e.results.map((r,i)=><li key={i}>{r.status} · {r.name}{r.detail&&' · '+r.detail}</li>)}</ul>
   {e.performance&&<p>Desempenho · {e.performance.requests} requisições · p95 {e.performance.p95} ms · erros {e.performance.errors??e.performance.failed_rate}</p>}</article>):<p>Nenhuma execução.</p>}
  <h3>Defeitos</h3>
  {data.defects.length?data.defects.map(d=><article key={d.id}><p>{d.title} · {d.status} · SHA {d.sha.slice(0,12)}</p>
   <ol>{d.history.map((h,i)=><li key={i}>{h.status} · {h.actor}</li>)}</ol>
   {dev&&d.status==='Aberto'&&<form onSubmit={e=>send('fix',{id:d.id,sha:values(e).sha})}><label>SHA da correção<input name="sha" required pattern="[0-9a-f]{40}"/></label><button>Marcar corrigido</button></form>}
   {qa&&d.status==='Corrigido'&&<form onSubmit={e=>send('retest',{id:d.id,execution:values(e).execution})}><label>Execução do reteste<select name="execution">{data.executions.filter(x=>x.sha===d.fix&&!x.synthetic).map(x=><option key={x.id} value={x.id}>{x.tool} · {x.fixture} · {x.at}</option>)}</select></label><button>Registrar reteste</button></form>}
  </article>):<p>Nenhum defeito.</p>}
  <h3>Liberação por SHA</h3>
  {data.gates.map(g=><article key={g.sha}><p>{g.sha.slice(0,12)} · evidência {g.evidence} · {g.release}</p>
   <ul aria-label="Pendências">{g.reasons.map(r=><li key={r}>{r}</li>)}</ul>
   {qa&&g.evidence==='Completa'&&!g.human&&<button onClick={()=>send('signoff',{sha:g.sha})}>Aprovar como QA humano</button>}</article>)}
  {data.role==='Produto'&&<form onSubmit={e=>{const v=values(e);send('grant',{agent:v.agent,tools:[...e.currentTarget.querySelectorAll('input[name=tool]:checked')].map(x=>x.value)})}}><h3>Ferramentas por agente</h3>
   <label>Agente<select name="agent">{Object.entries(data.agents).map(([k,v])=><option key={k} value={k}>{v}</option>)}</select></label>
   {data.tools.map(t=><label key={t}><input type="checkbox" name="tool" value={t}/>{t}</label>)}<button>Autorizar ferramentas</button></form>}
  {data.grants.map(g=><p key={g.id}>{g.name} · {g.tools.join(', ')}</p>)}
 </section>
}
