// Etapas 85+ · tela descrita pelo servidor: seções, cartões, tabelas e formulários acessíveis, sem HTML bruto.
import React,{useState} from 'react'
import {widgets} from './Widgets.jsx'
// Áreas atendidas por este componente (a ordem define o menu).
// Chave de dados vira rótulo legível: sem_mudanca → Sem mudanca.
const nice=k=>{const t=String(k).replaceAll('_',' ');return t.charAt(0).toUpperCase()+t.slice(1)}
export const EVO_AREAS=['Biblioteca de personas','Central de atendimento','Segurança e operação','Engenharia e tecnologias','Produto e planejamento','Integração e entrega contínuas','Pipelines','Ambientes temporários','Central de qualidade','Segurança e privacidade','Artefatos e versões','Infraestrutura','Publicações','Incidentes e problemas','Prazos, serviços e mudanças','Observabilidade de IA','Avaliações de IA','Engenharia de prompts','Comparação e roteamento','Memória e provas','Grafo de conhecimento','Impacto no ERP','Conversas','Agentes externos (A2A)','Custos e orçamento','Métricas e capacidade','Relatórios e painéis','Portal do solicitante','Catálogo de recursos','Governança e emergência','Transferência de conhecimento','Trilha de registros']

async function collect(form,fields){
 const f=new FormData(form),out={}
 for(const x of fields){
  if(x.type==='checkbox')out[x.name]=f.has(x.name)
  else if(['file','textfile'].includes(x.type)){
   const file=f.get(x.name)
   if(!file?.size)continue
   if(file.size>1200000)throw Error('Arquivo acima de 1,2 MB')
   if(x.type==='textfile')out[x.name]=await file.text()
   else{const b=new Uint8Array(await file.arrayBuffer());let s='';for(let i=0;i<b.length;i+=8192)s+=String.fromCharCode(...b.subarray(i,i+8192));out[x.name]=btoa(s);out[x.name+'_name']=file.name}
  }
  else if(x.type==='multi')out[x.name]=f.getAll(x.name)
  else{
   const v=f.get(x.name)
   if(v===''||v===null){if(!x.optional&&x.type!=='textarea')out[x.name]='';continue}
   out[x.name]=x.type==='number'?Number(v):x.type==='json'?JSON.parse(v):v
  }
 }
 return out
}
function Input({x}){
 const label=x.options&&x.type!=='multi'?<select name={x.name} defaultValue={x.value} required={!x.optional}><option value="">Selecione</option>
   {x.options.map(o=>typeof o==='string'?<option key={o}>{o}</option>:<option key={o.id} value={o.id}>{o.name}</option>)}</select>
  :['textarea','json'].includes(x.type)?<textarea name={x.name} rows={x.rows||4} defaultValue={x.value} required={!x.optional}/>
  :<input name={x.name} type={x.type==='textfile'?'file':x.type||'text'} defaultValue={x.value} required={!x.optional} min={x.min} max={x.max} step={x.step||(x.type==='number'?'any':undefined)}/>
 if(x.type==='checkbox')return <label><input type="checkbox" name={x.name} defaultChecked={!!x.value}/> {x.label}</label>
 if(x.type==='multi')return <fieldset><legend>{x.label}</legend>{x.options.map(o=>{const id=o.id??o,name=o.name??o;return <label key={id} style={{marginRight:12}}><input type="checkbox" name={x.name} value={id} defaultChecked={(x.value||[]).includes(id)}/> {name}</label>})}</fieldset>
 return <label>{x.label}{label}</label>
}
export function EvoForm({f,run}){
 const [error,fail]=useState('')
 return <form className="decision" aria-label={f.title} onSubmit={async e=>{
  e.preventDefault();fail('')
  if(f.confirm&&!confirm(f.title+' · confirmar no laboratório?'))return
  let args;try{args=await collect(e.currentTarget,f.fields)}catch(x){return fail(x instanceof SyntaxError?'JSON inválido':x.message)}
  await run(f.op,{...f.extra,...args})
 }}>{f.fields.map(x=><Input key={x.name} x={x}/>)}{error&&<p role="alert">{error}</p>}<button>{f.title}</button></form>
}
export function EvoTable({t}){
 return <div style={{overflowX:'auto'}} tabIndex={0} role="region" aria-label={t.caption||'Tabela'}><table className="evo-table">{t.caption&&<caption>{t.caption}</caption>}
  <thead><tr>{t.columns.map(c=><th key={c} scope="col">{nice(c)}</th>)}</tr></thead>
  <tbody>{t.rows.length?t.rows.map((r,i)=><tr key={i}>{r.map((v,j)=><td key={j}>{v===null||v===undefined?'sem dado':typeof v==='object'?JSON.stringify(v):String(v)}</td>)}</tr>):<tr><td colSpan={t.columns.length}>Sem registros.</td></tr>}</tbody></table></div>
}
export function Value({v}){
 if(v===null||v===undefined)return <em>sem dado</em>
 if(Array.isArray(v)){
  if(v.length&&v.every(x=>x&&typeof x==='object'&&!Array.isArray(x))){const columns=[...new Set(v.flatMap(Object.keys))].slice(0,12);return <EvoTable t={{columns,rows:v.map(x=>columns.map(k=>x[k]))}}/>}
  return <ul>{v.map((x,i)=><li key={i}><Value v={x}/></li>)}</ul>
 }
 if(typeof v==='object')return <dl>{Object.entries(v).map(([k,x])=><div key={k}><dt><b>{nice(k)}</b></dt><dd><Value v={x}/></dd></div>)}</dl>
 const s=String(v)
 return s.includes('\n')?<pre>{s}</pre>:<>{v===true?'sim':v===false?'não':s}</>
}
export function saveFile(name,content){
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([Uint8Array.from(atob(content),x=>x.charCodeAt(0))]))
 a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)
}
function Card({c,run}){
 return <article className="evo-card" aria-label={c.title}><div style={{width:'100%',minWidth:0}}><h4>{c.title}{c.badge&&<small> {c.badge}</small>}</h4>
  {c.lines.map((l,i)=><p key={i}>{l}</p>)}{c.table&&<EvoTable t={c.table}/>}{c.widget&&<Widget w={c.widget} run={run}/>}
  {c.code&&<pre aria-label={'Conteúdo · '+c.title}>{c.code}</pre>}
  {c.actions.length>0&&<nav>{c.actions.map((a,i)=><button type="button" key={i} aria-label={a.title+' · '+c.title} onClick={()=>{if(!a.confirm||confirm(a.title+' · confirmar no laboratório?'))run(a.op,a.extra)}}>{a.title}</button>)}</nav>}
  {c.forms.map((f,i)=><details key={i}><summary>{f.title}</summary><EvoForm f={f} run={run}/></details>)}</div></article>
}
function Widget({w,run}){const W=widgets[w.name];return W?<W {...w} run={run}/>:<p>Componente {w.name} indisponível.</p>}
export default function Evo({data,send}){
 const [result,show]=useState(null)
 async function run(op,args={}){
  const r=await send(op,args)
  if(!r)return null
  if(r.content&&r.name)saveFile(r.name,r.content)
  show({op,r});return r
 }
 return <section className="evo" style={{overflowWrap:'anywhere'}}><h2>{data.title}</h2>{data.intro&&<p>{data.intro}</p>}
  {result&&<section aria-label="Resultado" role="status"><h3>Resultado</h3><Value v={result.r.content?{arquivo:result.r.name,...(result.r.info||{})}:Object.keys(result.r).length?result.r:'Registrado.'}/><button type="button" onClick={()=>show(null)}>Fechar resultado</button></section>}
  {data.sections.map(s=><details key={s.title} open={s.open!==false}><summary><strong>{s.title}</strong></summary>{s.text&&<p>{s.text}</p>}
   {s.widget&&<Widget w={s.widget} run={run}/>}{s.table&&<EvoTable t={s.table}/>}
   {s.forms.map((f,i)=><details key={i} open={!!f.open}><summary>{f.title}</summary><EvoForm f={f} run={run}/></details>)}
   {s.empty&&<p>Nenhum registro.</p>}
   <div className="evo-cards">{s.cards.map((c,i)=><Card key={c.key||c.title+i} c={c} run={run}/>)}</div></details>)}
 </section>
}
