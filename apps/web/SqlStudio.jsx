// Etapa 85 · biblioteca, editor e prévias SQL. Só os botões de execução, amostra e plano acionam o banco.
import React,{useEffect,useMemo,useRef,useState} from 'react'
import {CodeEditor,Preview} from './Markdown84.jsx'
import {EvoTable,Value,saveFile} from './Evo.jsx'
const MODES=['Editor','Código formatado','Documentação','Amostra','Resultados','Plano estimado','Diagrama']
const TEMPLATES={'Listagem paginada':'SELECT id, label\nFROM sample\nWHERE id > :minimo\nORDER BY id','Contagem por grupo':'SELECT state, count(*) AS total\nFROM work_items\nGROUP BY state\nORDER BY state','Últimos registros':'SELECT id, demand, state\nFROM work_items\nORDER BY id DESC'}
const store={get:(k,d)=>{try{return JSON.parse(localStorage.getItem(k))??d}catch{return d}},set:(k,v)=>localStorage.setItem(k,JSON.stringify(v))}
const list=s=>s.split(',').map(x=>x.trim()).filter(Boolean)
const used=sql=>[...new Set([...sql.replace(/'(?:[^']|'')*'|--[^\n]*|\/\*[\s\S]*?\*\//g,' ').matchAll(/(^|[^:\w]):([A-Za-z_]\w*)/g)].map(m=>m[2]))]
export default function SqlStudio({data,send,ask}){
 const prefix=`forgeia85:${data.project}:${data.person}:`
 const blank={name:'',slug:'',folder:'Consultas',description:'',goal:'',category:'Consulta',module:data.module,alias:data.aliases[0]?.alias||'',dialect:data.dialects.includes(data.aliases[0]?.engine)?data.aliases[0].engine:'PostgreSQL',sql:'',params:{},columns:[],masked:[],entities:[],tags:[],sectors:[],rag:true,base:0}
 const [tabs,setTabs]=useState([{key:'novo',q:blank,saved:''}]),[cur,setCur]=useState('novo')
 const [mode,setMode]=useState('Editor'),[theme,setTheme]=useState(()=>store.get(prefix+'tema','Escuro')),[pane,setPane]=useState(420),[full,setFull]=useState(false)
 const [search,setSearch]=useState(''),[tag,setTag]=useState(''),[fav,setFav]=useState(()=>store.get(prefix+'fav',[])),[recent,setRecent]=useState(()=>store.get(prefix+'rec',[]))
 const [meta,setMeta]=useState(null),[text,setText]=useState(null),[res,setRes]=useState(null),[values,setValues]=useState({}),[page,setPage]=useState({limit:50,offset:0,order:'',desc:false,filter:'',filter_column:''})
 const [widths,setWidths]=useState(160),[wide,setWide]=useState(null),[notice,warn]=useState(''),[diff,setDiff]=useState('')
 const view=useRef(),ticket=useRef(null)
 const tab=tabs.find(t=>t.key===cur)||tabs[0],q=tab.q,alias=data.aliases.find(a=>a.alias===q.alias),saved=data.records.find(r=>r.id===q.id)
 const names=used(q.sql),dirty=q.sql!==tab.saved
 const set=p=>{setTabs(ts=>ts.map(t=>t.key===tab.key?{...t,q:{...t.q,...p}}:t));if('sql' in p)store.set(prefix+'rascunho',{...q,...p})}
 const latest=useMemo(()=>{const m={};for(const r of data.records)if(!m[r.slug]||r.revision>m[r.slug].revision)m[r.slug]=r;return Object.values(m)},[data.records])
 const visible=latest.filter(r=>(!tag||r.tags.includes(tag))&&(r.name+r.slug+r.description+r.tags.join(' ')+r.sql).toLowerCase().includes(search.toLowerCase()))
 const words=[...Object.entries(meta?.physical||{}).flatMap(([t,v])=>[t,...v.columns.map(c=>c.name)])]
 useEffect(()=>{setText(null);setRes(null);setDiff('')},[cur])
 function open(r){
  const top=latest.find(x=>x.slug===r.slug),doc={...blank,...r,base:top.revision}
  setTabs(ts=>[...ts.filter(t=>t.key!==r.slug),{key:r.slug,q:doc,saved:r.sql}]);setCur(r.slug)
  const n=[r.slug,...recent.filter(x=>x!==r.slug)].slice(0,8);setRecent(n);store.set(prefix+'rec',n)
 }
 function close(key){const t=tabs.find(x=>x.key===key);if(t.q.sql!==t.saved&&!confirm('Fechar com alterações pendentes?'))return
  const rest=tabs.filter(x=>x.key!==key);setTabs(rest.length?rest:[{key:'novo',q:blank,saved:''}]);if(cur===key)setCur(rest[0]?.key||'novo')}
 const fields=()=>({name:q.name,slug:q.slug,folder:q.folder,description:q.description,goal:q.goal,category:q.category,module:q.module,alias:q.alias,dialect:q.dialect,sql:q.sql,
  params:Object.fromEntries(names.map(n=>[n,q.params[n]||'texto'])),columns:q.columns,masked:q.masked,entities:q.entities,tags:q.tags,sectors:q.sectors,rag:q.rag})
 async function save(e){e.preventDefault();const r=await send('save',{...fields(),base:q.base});if(r){setTabs(ts=>[...ts.filter(t=>t.key!==tab.key&&t.key!==r.slug),{key:r.slug,q:{...blank,...r,base:r.revision},saved:r.sql}]);setCur(r.slug);warn(`v${r.revision} · ${r.status}${r.report.problems.length?' · '+r.report.problems.join('; '):''}`)}}
 async function show(m){setMode(m);setText(null)
  if(m==='Código formatado')setText((await ask('format',{sql:q.sql}))?.sql)
  if(m==='Documentação')setText(saved&&!dirty?(await ask('document',{id:q.id}))?.markdown:'# Documentação\n\nSalve a versão para gerar a documentação.')
  if(m==='Diagrama'&&!meta&&alias?.real)setMeta(await ask('metadata',{alias:q.alias}))}
 async function start(op,extra={}){
  setRes({state:'Executando'});const p={...page,...extra};setPage(p)
  const body=saved&&!dirty?{id:q.id,alias:q.alias}:fields()
  const r=await ask(op,{...body,values:Object.fromEntries(names.map(n=>[n,values[n]??''])),...p})
  if(!r)return setRes(null)
  ticket.current=r.ticket
  for(let i=0;i<60;i++){await new Promise(f=>setTimeout(f,150));const v=await ask('result',{ticket:r.ticket});if(!v)break;setRes(v);if(v.state!=='Executando')break}
 }
 async function download(format){const r=await ask('export',{ticket:ticket.current,format});if(r)saveFile(r.name,r.content)}
 const current=()=>{const v=view.current;if(!v)return;const p=v.state.selection.main.head,s=v.state.doc.toString();let a=s.lastIndexOf(';',p-1)+1,b=s.indexOf(';',p);if(b<0)b=s.length;while(/\s/.test(s[a])&&a<b)a++;v.dispatch({selection:{anchor:a,head:b}});v.focus()}
 const comment=()=>{const v=view.current;if(!v)return;const l=v.state.doc.lineAt(v.state.selection.main.head);v.dispatch({changes:l.text.startsWith('-- ')?{from:l.from,to:l.from+3}:{from:l.from,insert:'-- '}});v.focus()}
 const execute=['Amostra','Resultados','Plano estimado'].includes(mode)
 const box=(l,k,props={})=><label>{l}<input required value={q[k]} onChange={e=>set({[k]:e.target.value})} {...props}/></label>
 const csv=(l,k)=><label>{l}<input value={q[k].join(', ')} onChange={e=>set({[k]:list(e.target.value)})}/></label>
 return <section className="sql85" style={{overflowWrap:'anywhere',...(full?{position:'fixed',inset:0,zIndex:50,overflow:'auto',background:'#101723',padding:12,margin:0}:{})}}>
 <h2>Biblioteca SQL</h2>
 <p role="note"><strong>Ambiente simulação · alias {q.alias||'não definido'} {alias?`(${alias.engine}${alias.real?'':' · somente contrato'})`:''} · dialeto {q.dialect}</strong>{dirty&&' · ● Alterações pendentes'}</p>
 <p>Abrir, formatar e ler documentação não executam SQL. Banco executado neste laboratório: {data.executed.join(' e ')}. Os demais dialetos têm validação estática.</p>
 <nav><label>Tema<select value={theme} onChange={e=>{setTheme(e.target.value);store.set(prefix+'tema',e.target.value)}}><option>Escuro</option><option>Claro</option></select></label>
 <label>Largura do painel<input type="range" min="280" max="900" value={pane} onChange={e=>setPane(+e.target.value)}/></label>
 <button type="button" aria-pressed={full} onClick={()=>setFull(!full)}>{full?'Sair da tela cheia':'Tela cheia'}</button></nav>
 <div className="panes" style={{'--pane':pane+'px'}}>
 <aside aria-label="Consultas" style={{minWidth:0}}>
  <label>Pesquisar nome, etiqueta ou SQL<input value={search} onChange={e=>setSearch(e.target.value)}/></label>
  <label>Etiqueta<select value={tag} onChange={e=>setTag(e.target.value)}><option value="">Todas</option>{[...new Set(latest.flatMap(r=>r.tags))].map(t=><option key={t}>{t}</option>)}</select></label>
  {[['Favoritos',fav],['Recentes',recent]].map(([n,l])=>l.length>0&&<details key={n}><summary>{n}</summary>{l.map(s=>{const r=latest.find(x=>x.slug===s);return r&&<button key={s} type="button" onClick={()=>open(r)}>{r.name}</button>})}</details>)}
  <div role="tree" aria-label="Pastas de consultas">{[...new Set(visible.map(r=>r.folder))].sort().map(f=><details open key={f} role="treeitem" aria-expanded="true"><summary>📁 {f}</summary><ul role="group">{visible.filter(r=>r.folder===f).map(r=><li key={r.id} role="treeitem" aria-selected={r.slug===q.slug}>
   <button type="button" onClick={()=>open(r)}>{r.name} · v{r.revision} · {r.status}</button>
   <button type="button" aria-label={(fav.includes(r.slug)?'Desfavoritar ':'Favoritar ')+r.name} aria-pressed={fav.includes(r.slug)} onClick={()=>{const n=fav.includes(r.slug)?fav.filter(x=>x!==r.slug):[...fav,r.slug];setFav(n);store.set(prefix+'fav',n)}}>{fav.includes(r.slug)?'★':'☆'}</button></li>)}</ul></details>)}</div>
  {store.get(prefix+'rascunho',null)?.sql&&cur==='novo'&&!q.sql&&<button type="button" onClick={()=>set({...blank,...store.get(prefix+'rascunho',{}),id:undefined,base:0})}>Recuperar rascunho</button>}
  <details onToggle={async e=>{if(e.currentTarget.open&&!meta&&alias?.real)setMeta(await ask('metadata',{alias:q.alias}))}}><summary>Metadados autorizados</summary>
   {meta?Object.entries(meta.physical).map(([t,v])=><details key={t}><summary>{t}</summary><ul>{v.columns.map(c=><li key={c.name}>{c.name} · {c.type}{c.pk?' · chave':''}</li>)}</ul><p>Índices: {v.indexes.join(', ')||'nenhum'}</p></details>):<p>Escolha um alias com conexão local.</p>}
   {data.concept.origin?<h4>Dicionário conceitual · {data.concept.origin}</h4>:<p>Nenhum dicionário conceitual cadastrado.</p>}{Object.entries(data.concept.entities).map(([k,v])=><p key={k}>{k}: {v.join(' · ')}</p>)}<p>Funções: {data.concept.functions.join(', ')}</p>{Object.entries(data.concept.helps).map(([k,v])=><p key={k}>Help {k}: {v}</p>)}</details>
 </aside>
 <div style={{minWidth:0}}>
  <div role="tablist" aria-label="Abas SQL">{tabs.map(t=><span key={t.key} style={{display:'inline-block'}}><button type="button" role="tab" aria-selected={t.key===cur} onClick={()=>setCur(t.key)}>{t.q.name||'Nova consulta'}{t.q.sql!==t.saved?' ●':''}</button><button type="button" aria-label={'Fechar '+(t.q.name||'Nova consulta')} onClick={()=>close(t.key)}>×</button></span>)}
   <button type="button" onClick={()=>{setTabs(ts=>[...ts.filter(t=>t.key!=='novo'),{key:'novo',q:blank,saved:''}]);setCur('novo')}}>Nova</button></div>
  <nav role="group" aria-label="Modo SQL">{MODES.map(m=><button type="button" key={m} aria-pressed={mode===m} onClick={()=>show(m)}>{m}</button>)}</nav>
  <p role="status">{notice}</p>
  <label>Alias da execução<select value={q.alias} onChange={e=>{const a=data.aliases.find(x=>x.alias===e.target.value);set({alias:e.target.value,...(a?{dialect:a.engine}:{})});setMeta(null)}}><option value="">Sem conexão (edição offline)</option>{data.aliases.map(a=><option key={a.alias} value={a.alias}>{a.alias} · {a.engine}</option>)}</select></label>
  <label>Dialeto<select value={q.dialect} disabled={!!alias} onChange={e=>set({dialect:e.target.value})}>{data.dialects.map(d=><option key={d}>{d}</option>)}</select></label>
  {mode==='Editor'&&<div role="toolbar" aria-label="Ferramentas SQL"><button type="button" onClick={async()=>{const r=await ask('format',{sql:q.sql});if(r)set({sql:r.sql})}}>Formatar</button>
   <button type="button" onClick={async()=>{const r=await ask('validate',{sql:q.sql,dialect:q.dialect});if(r)warn(r.ok?`Validação estática ${q.dialect}: sem problemas. ${r.warnings.join('. ')}`:r.problems.join('; '))}}>Validar dialeto</button>
   <button type="button" onClick={current}>Selecionar instrução atual</button><button type="button" onClick={comment}>Comentar linha</button>
   <label>Modelo<select value="" onChange={e=>set({sql:TEMPLATES[e.target.value]})}><option value="">Inserir</option>{Object.keys(TEMPLATES).map(t=><option key={t}>{t}</option>)}</select></label></div>}
  <CodeEditor key={cur} label="SQL" lang="sql" hidden={mode!=='Editor'} value={q.sql} onChange={sql=>set({sql})} dark={theme==='Escuro'} viewRef={view} words={words}/>
  {mode==='Código formatado'&&<CodeEditor label="Código formatado (somente leitura)" lang="sql" readOnly value={text||''} onChange={()=>{}} dark={theme==='Escuro'}/>}
  {mode==='Documentação'&&<Preview value={text||''} files={{}} label="Documentação da consulta"/>}
  {mode==='Diagrama'&&<div aria-label="Diagrama"><h4>Relações físicas</h4><div className="evo-cards">{Object.entries(meta?.physical||{}).map(([t,v])=><article className="evo-card" key={t}><div><b>{t}</b>{v.columns.map(c=><p key={c.name}>{c.pk?'🔑 ':''}{c.name}: {c.type}</p>)}{v.links.map(l=><p key={l}>{l}</p>)}</div></article>)}</div>{!meta&&<p>Sem conexão para metadados.</p>}<p>{Object.values(meta?.physical||{}).some(v=>v.links.length)?'':'Nenhuma chave estrangeira declarada.'}</p><h4>Entidades conceituais associadas</h4><p>{q.entities.join(', ')||'Nenhuma'}</p></div>}
  {execute&&<div>
   {names.map(n=><label key={n}>:{n} ({q.params[n]||'texto'})<input value={values[n]??''} onChange={e=>setValues({...values,[n]:e.target.value})}/></label>)}
   {mode==='Resultados'&&<><label>Linhas<input type="number" min="1" max="200" value={page.limit} onChange={e=>setPage({...page,limit:+e.target.value})}/></label>
    <label>Ordenar por<select value={page.order} onChange={e=>setPage({...page,order:e.target.value})}><option value="">Ordem da consulta</option>{q.columns.map(c=><option key={c}>{c}</option>)}</select></label>
    <label><input type="checkbox" checked={page.desc} onChange={e=>setPage({...page,desc:e.target.checked})}/> Decrescente</label>
    <label>Filtrar coluna<select value={page.filter_column} onChange={e=>setPage({...page,filter_column:e.target.value})}><option value="">Sem filtro</option>{q.columns.filter(c=>!q.masked.includes(c)).map(c=><option key={c}>{c}</option>)}</select></label>
    <label>Contém<input value={page.filter} onChange={e=>setPage({...page,filter:e.target.value})}/></label></>}
   <button type="button" disabled={!alias?.real||!data.can.Executar} onClick={()=>start(mode==='Amostra'?'sample':mode==='Plano estimado'?'plan':'run',{offset:0})}>{mode==='Amostra'?'Buscar amostra':mode==='Plano estimado'?'Estimar plano':'Executar consulta'}</button>
   {res?.state==='Executando'&&<button type="button" onClick={()=>ask('cancel',{ticket:ticket.current})}>Cancelar execução</button>}
   {res&&<div aria-label="Resultado SQL" role="status"><p>{res.state}{res.ms!==undefined&&` · ${res.ms} ms`}{res.count!==undefined&&` · ${res.count} linhas${res.more?' (há mais)':''}`}{res.error&&` · ${res.error}`}</p>
    {res.plan&&<Value v={res.plan}/>}
    {res.rows&&<><label>Largura das colunas<input type="range" min="80" max="500" value={widths} onChange={e=>setWidths(+e.target.value)}/></label>
     <div style={{overflowX:'auto'}} tabIndex={0} role="region" aria-label="Linhas"><table className="evo-table"><thead><tr>{res.columns.map(c=><th key={c}>{c}{q.masked.includes(c)?' 🔒':''}</th>)}</tr></thead><tbody>{res.rows.map((r,i)=><tr key={i}>{r.map((v,j)=>{const s=v===null?'∅':typeof v==='object'?JSON.stringify(v,null,1):String(v);return <td key={j} style={{maxWidth:widths}}>{s.length>60?<button type="button" onClick={()=>setWide(s)}>{s.slice(0,60)}…</button>:s}</td>})}</tr>)}</tbody></table></div>
     {wide&&<pre aria-label="Campo completo">{wide}</pre>}
     <button type="button" onClick={()=>navigator.clipboard?.writeText(res.rows.map(r=>r.join('\t')).join('\n'))}>Copiar linhas</button>
     <button type="button" disabled={!page.offset} onClick={()=>start('run',{offset:Math.max(0,page.offset-page.limit)})}>Página anterior</button><button type="button" disabled={!res.more} onClick={()=>start('run',{offset:page.offset+page.limit})}>Próxima página</button>
     {data.can.Exportar&&['CSV','JSON','XLSX'].map(f=><button type="button" key={f} onClick={()=>download(f)}>Exportar {f}</button>)}</>}</div>}
  </div>}
  <details open={!q.id}><summary>Cadastro da consulta</summary><form className="decision" onSubmit={save}>
   {box('Nome','name')}{box('Alias da consulta (identificador)','slug',{pattern:'[a-z0-9-]{3,40}'})}{box('Pasta','folder')}{box('Descrição','description')}{box('Objetivo','goal')}{box('Categoria','category')}{box('Módulo','module')}
   {names.map(n=><label key={n}>Tipo de :{n}<select value={q.params[n]||'texto'} onChange={e=>set({params:{...q.params,[n]:e.target.value}})}>{data.types.map(t=><option key={t}>{t}</option>)}</select></label>)}
   {csv('Colunas esperadas (vírgula)','columns')}{csv('Colunas mascaradas (vírgula)','masked')}{csv('Etiquetas SQL (vírgula)','tags')}{csv('Setores (vírgula)','sectors')}
   <label>Entidades do metamodelo<select multiple value={q.entities} onChange={e=>set({entities:[...e.target.selectedOptions].map(o=>o.value)})}>{Object.keys(data.concept.entities).map(k=><option key={k}>{k}</option>)}</select></label>
   <label><input type="checkbox" checked={q.rag} onChange={e=>set({rag:e.target.checked})}/> Elegível para RAG após aprovação (sem resultados)</label>
   <button disabled={!data.can.Editar}>Salvar versão e enviar à revisão</button></form></details>
  {saved&&<><p>v{saved.revision} · {saved.status} · autoria {saved.author}{saved.reviewer?` · revisão ${saved.reviewer}`:''} · validação {saved.report.ok?'sem problemas':saved.report.problems.join('; ')}</p>
   {data.reviewer&&saved.author!==data.person&&saved.status==='Em revisão'&&<button type="button" onClick={()=>send('approve',{id:q.id})}>Aprovar e publicar consulta</button>}
   {data.reviewer&&saved.author!==data.person&&saved.status==='Publicada'&&<button type="button" onClick={()=>{if(confirm('Revogar consulta?'))send('status',{id:q.id,to:'Revogada'})}}>Revogar consulta</button>}
   {saved.status==='Publicada'&&data.can['Autorizar ferramenta']&&<form onSubmit={e=>{e.preventDefault();send('grant',{id:q.id,agent:new FormData(e.currentTarget).get('agent')})}}><label>Liberar ao agente<select name="agent" required><option value="">Selecione</option>{Object.entries(data.agents).map(([k,v])=><option key={k} value={k}>{v}</option>)}</select></label><button>Liberar versão {saved.revision}</button></form>}
   {Object.entries(saved.grants).map(([k,g])=><p key={k}>Agente {g.name} · v{g.version} · por {g.by} {data.can['Autorizar ferramenta']&&<button type="button" onClick={()=>send('grant',{id:q.id,agent:k,revoke:true})}>Retirar</button>}</p>)}
   <details><summary>Histórico da consulta</summary>{data.records.filter(r=>r.slug===q.slug).map(r=><p key={r.id}>v{r.revision} · {r.status} · {r.author} · {r.at} {r.id!==q.id&&<><button type="button" onClick={()=>open(r)}>Abrir v{r.revision}</button><button type="button" onClick={async()=>setDiff((await ask('compare',{id:q.id,other:r.id}))?.diff||'')}>Comparar com v{r.revision}</button></>}</p>)}{diff&&<pre aria-label="Comparação SQL">{diff}</pre>}</details></>}
  {data.bases.length>0&&<details><summary>Indexação no RAG</summary><p>Bases ativas para SQL aprovado: {data.indexes.join(', ')||'nenhuma'}</p><form onSubmit={e=>{e.preventDefault();send('index',{alias:new FormData(e.currentTarget).get('alias')})}}><label>Base de conhecimento SQL<select name="alias">{data.bases.map(b=><option key={b}>{b}</option>)}</select></label><button>Usar esta base</button></form></details>}
 </div></div></section>
}
