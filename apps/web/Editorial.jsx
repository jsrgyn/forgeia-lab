// Etapa 84 · estúdio Markdown sobre a biblioteca editorial da 47 (rascunho → revisão → publicação → índice RAG oficial).
import React,{useEffect,useMemo,useRef,useState} from 'react'
import {CodeEditor,Preview,blocks,frontMatter,wrap,linePrefix,insert,commands} from './Markdown84.jsx'

const MODES=['Editar','Prévia','Lado a lado','Leitura','Apresentação']
const THEMES={Claro:{background:'#fff',color:'#111'},Escuro:{background:'#1d1f21',color:'#e8e8e8'},'Sépia':{background:'#f4ecd8',color:'#3b2f1e'}}
const FIELDS=['slug','folder','title','kind','priority','markdown','files','tags','rag']
const store={get:(k,d)=>{try{return JSON.parse(localStorage.getItem(k))??d}catch{return d}},set:(k,v)=>localStorage.setItem(k,JSON.stringify(v)),del:k=>localStorage.removeItem(k)}
function download(name,data,type='application/octet-stream'){
 const a=document.createElement('a')
 a.href=URL.createObjectURL(new Blob([data],{type}))
 a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)
}
function bytes(s){return Uint8Array.from(atob(s),x=>x.charCodeAt(0))}
async function encode(f){return btoa(Array.from(new Uint8Array(await f.arrayBuffer()),x=>String.fromCharCode(x)).join(''))}
const when=t=>t?new Date(t).toLocaleString('pt-BR'):'—'

export default function Editorial({data,send}){
 const blank={slug:'',folder:'Geral',title:'',priority:3,kind:data.kinds[0],markdown:'',files:{},tags:[],rag:{},base:0}
 const prefix=`forgeia84:${data.project}:${data.person||''}:`
 const author=data.role==='autor'
 const [tabs,setTabs]=useState([{key:'novo',doc:blank,saved:''}])
 const [cur,setCur]=useState('novo')
 const [mode,setMode]=useState('Lado a lado')
 const [theme,setTheme]=useState(()=>store.get(prefix+'tema','Claro'))
 const [width,setWidth]=useState(50)
 const [sync,setSync]=useState(true)
 const [full,setFull]=useState(false)
 const [filters,setFilters]=useState({q:'',status:'',kind:'',tag:''})
 const [found,setFound]=useState(null)
 const [favorites,setFavorites]=useState(()=>store.get(prefix+'favoritos',[]))
 const [recent,setRecent]=useState(()=>store.get(prefix+'recentes',[]))
 const [recover,setRecover]=useState(null)
 const [notice,warn]=useState('')
 const [diff,setDiff]=useState('')
 const [notes,setNotes]=useState(null)
 const [rag,setRag]=useState(null)
 const [slide,setSlide]=useState(0)
 const view=useRef(),preview=useRef(),root=useRef(),cursors=useRef({}),timer=useRef()
 const tab=tabs.find(t=>t.key===cur)||tabs[0]
 const doc=tab.doc
 const dirty=doc.markdown!==tab.saved
 const selected=data.records.find(x=>x.id===doc.id)
 const latest=useMemo(()=>{const m={};for(const x of data.records)if(!m[x.slug]||x.revision>m[x.slug].revision)m[x.slug]=x;return Object.values(m)},[data.records])
 const published=data.records.filter(x=>x.status==='Publicado')
 const tags=[...new Set(data.records.flatMap(x=>x.tags||[]))]
 const suggestions=[...published.map(x=>x.slug+'.md'),...Object.keys(doc.files||{}).map(k=>'anexos/'+k)]

 const patchTab=(patch,key=cur)=>setTabs(ts=>ts.map(t=>t.key===key?{...t,...patch}:t))
 const change=p=>patchTab({doc:{...doc,...p}})
 // Rascunho automático por documento e versão-base; sobrevive a recarga e troca de aba.
 useEffect(()=>{
  clearTimeout(timer.current)
  if(!author||!dirty)return
  timer.current=setTimeout(()=>store.set(prefix+'rascunho:'+(doc.slug||'novo'),{doc:{...doc},base:doc.base||0,at:Date.now()}),500)
 },[doc.markdown,doc.title,doc.slug])
 useEffect(()=>{const f=e=>{if(tabs.some(t=>t.doc.markdown!==t.saved)){e.preventDefault();e.returnValue=''}};addEventListener('beforeunload',f);return()=>removeEventListener('beforeunload',f)},[tabs])
 useEffect(()=>{store.set(prefix+'tema',theme)},[theme])
 useEffect(()=>{const f=()=>setFull(!!document.fullscreenElement);document.addEventListener('fullscreenchange',f);return()=>document.removeEventListener('fullscreenchange',f)},[])
 // Documento novo ainda não salvo: oferece o rascunho local mais recente ao abrir o estúdio.
 useEffect(()=>{
  if(!author||doc.markdown)return
  const drafts=Object.keys(localStorage).filter(k=>k.startsWith(prefix+'rascunho:')).map(k=>store.get(k,null))
   .filter(d=>d?.doc?.markdown&&!data.records.some(r=>r.slug===d.doc.slug)).sort((a,b)=>b.at-a.at)
  if(drafts[0])setRecover(drafts[0])
 },[])

 function remember(x){
  const r=[{id:x.id,slug:x.slug,title:x.title},...recent.filter(y=>y.slug!==x.slug)].slice(0,8)
  setRecent(r);store.set(prefix+'recentes',r)
 }
 function switchTo(key){
  const v=view.current
  if(v)cursors.current[cur]={sel:v.state.selection.main.anchor,top:v.scrollDOM.scrollTop}
  setCur(key);setDiff('');setNotes(null);setRag(null);setSlide(0)
  requestAnimationFrame(()=>{const s=cursors.current[key],v=view.current;if(s&&v){v.dispatch({selection:{anchor:Math.min(s.sel,v.state.doc.length)}});v.scrollDOM.scrollTop=s.top}})
 }
 async function open(id){
  const r=await send('open',{id})
  if(!r)return
  const d={...blank,...r,base:latest.find(x=>x.slug===r.slug)?.revision||r.revision}
  const key=r.slug
  setTabs(ts=>ts.some(t=>t.key===key)?ts.map(t=>t.key===key?{key,doc:d,saved:r.markdown}:t):[...ts,{key,doc:d,saved:r.markdown}])
  switchTo(key);remember(r);warn('')
  const local=store.get(prefix+'rascunho:'+r.slug,null)
  setRecover(author&&local&&local.base===d.base&&local.doc.markdown!==r.markdown?local:null)
 }
 function closeTab(key){
  const t=tabs.find(x=>x.key===key)
  if(t.doc.markdown!==t.saved&&!confirm('Fechar com alterações pendentes? O rascunho local continua salvo.'))return
  const rest=tabs.filter(x=>x.key!==key)
  setTabs(rest.length?rest:[{key:'novo',doc:blank,saved:''}])
  if(cur===key)switchTo(rest[0]?.key||'novo')
 }
 function newDoc(){
  const key='novo'
  setTabs(ts=>ts.some(t=>t.key===key)?ts.map(t=>t.key===key?{key,doc:blank,saved:''}:t):[...ts,{key,doc:blank,saved:''}])
  switchTo(key)
 }
 function follow(path){
  if(path.startsWith('anexos/')&&doc.files[path.slice(7)])return download(path.slice(7),bytes(doc.files[path.slice(7)]))
  const x=published.find(x=>x.slug+'.md'===path.split('#')[0])
  if(x)return open(x.id)
  warn('Referência indisponível.')
 }
 async function upload(list){
  const files=[...(list||[])]
  if(!files.length)return
  if(files.some(f=>f.size>160000))return warn('Arquivo muito grande')
  const mds=files.filter(f=>f.name.endsWith('.md'))
  if(files.length===1&&files[0].name.endsWith('.zip'))return send('import',{zip:await encode(files[0])})
  if(mds.length>1)return warn((await send('import-md',{folder:doc.folder||'Importados',items:await Promise.all(mds.map(async f=>({name:f.name,markdown:await f.text()})))}))?`${mds.length} arquivos em revisão.`:'')
  const f=files[0]
  if(f.name.endsWith('.md'))return change({slug:f.name.slice(0,-3).toLowerCase().replace(/[^a-z0-9-]/g,'-'),markdown:await f.text(),external:true})
  if(f.size>16384)return warn('Anexo acima de 16 KiB')
  change({files:{...doc.files,[f.name]:await encode(f)}})
 }
 async function save(e){
  e?.preventDefault()
  const document=Object.fromEntries(FIELDS.map(k=>[k,doc[k]]))
  const args={document,external:!!doc.external,base:doc.base||0}
  if(doc.restored)args.restored=doc.restored
  const r=await send('draft',args)
  if(r){
   store.del(prefix+'rascunho:'+(doc.slug||'novo'));store.del(prefix+'rascunho:novo')
   const key=doc.slug
   setTabs(ts=>[...ts.filter(t=>t.key!==key&&t.key!==cur),{key,doc:{...doc,id:r.id,base:r.revision,restored:undefined},saved:doc.markdown}])
   setCur(key);warn(`Versão v${r.revision} enviada para revisão independente.`)
  }else warn('Não salvo: confira a mensagem acima. Seu rascunho local foi preservado.')
 }
 function onScroll(v){
  if(!sync||mode!=='Lado a lado'||!preview.current)return
  const r=v.scrollDOM.scrollTop/Math.max(1,v.scrollDOM.scrollHeight-v.scrollDOM.clientHeight)
  preview.current.scrollTop=r*(preview.current.scrollHeight-preview.current.clientHeight)
 }
 async function exportAs(kind){
  if(kind==='MD')return download(doc.slug+'.md',doc.markdown,'text/markdown')
  const r=await send(kind==='HTML'?'export-html':kind==='PDF'?'export-pdf':kind==='Pasta'?'export-folder':'export',{id:doc.id})
  if(!r)return
  if(kind==='HTML')download(r.name,r.html,'text/html')
  else if(kind==='PDF')download(r.name,bytes(r.pdf),'application/pdf')
  else download((kind==='Pasta'?r.folder:doc.slug)+'.zip',bytes(r.zip))
 }
 const toggleFull=()=>{if(document.fullscreenElement)document.exitFullscreen();else if(root.current?.requestFullscreen)root.current.requestFullscreen().catch(()=>setFull(f=>!f));else setFull(f=>!f)}
 const fav=slug=>{const f=favorites.includes(slug)?favorites.filter(x=>x!==slug):[...favorites,slug];setFavorites(f);store.set(prefix+'favoritos',f)}
 const visible=latest.filter(x=>(!filters.status||x.status===filters.status)&&(!filters.kind||x.kind===filters.kind)&&(!filters.tag||(x.tags||[]).includes(filters.tag))&&
  (x.title+' '+x.slug+' '+(x.tags||[]).join(' ')).toLowerCase().includes(filters.q.toLowerCase()))
 const folders=[...new Set(visible.map(x=>x.folder))].sort()
 const slides=useMemo(()=>{const [,body]=frontMatter(doc.markdown||'');return body.split(/\n(?=#{1,2}\s)/).filter(x=>x.trim())},[doc.markdown])
 const editing=['Editar','Lado a lado'].includes(mode)
 const palette=THEMES[theme]
 const history=data.records.filter(x=>x.slug===doc.slug&&doc.slug).sort((a,b)=>b.revision-a.revision)
 const fx=(label,run,key)=><button type="button" key={label} aria-keyshortcuts={key} title={key} onClick={()=>run(view.current)}>{label}</button>
 const ragOf=doc.rag||{}
 const setRag84=p=>change({rag:{...ragOf,...p}})
 return <section ref={root} style={{...palette,padding:full?12:0,...(full&&!document.fullscreenElement?{position:'fixed',inset:0,zIndex:50,overflow:'auto'}:{})}}>
 <h2>Biblioteca editorial · Markdown</h2>
 <p>{data.project} · {data.role} · {doc.external?'Conteúdo externo sem autoridade de instrução':'Conteúdo interno'}</p>
 <nav aria-label="Caminho">Biblioteca › {doc.folder||'—'} › {doc.title||'Novo documento'}{selected?` · v${selected.revision} · ${selected.status}`:''}{dirty&&<strong role="status"> · ● Alterações pendentes</strong>}</nav>
 <div style={{display:'flex',flexWrap:'wrap',gap:8,alignItems:'end'}}>
  <span role="group" aria-label="Modo de exibição">{MODES.map(m=><button key={m} type="button" aria-pressed={mode===m} onClick={()=>{setMode(m);setSlide(0)}}>{m}</button>)}</span>
  <label>Tema<select value={theme} onChange={e=>setTheme(e.target.value)}>{Object.keys(THEMES).map(k=><option key={k}>{k}</option>)}</select></label>
  <label>Largura do editor (%)<input type="range" min="25" max="75" value={width} onChange={e=>setWidth(+e.target.value)}/></label>
  <label><input type="checkbox" checked={sync} onChange={e=>setSync(e.target.checked)}/> Rolagem sincronizada</label>
  <button type="button" onClick={toggleFull} aria-pressed={full}>{full?'Sair da tela cheia':'Tela cheia'}</button>
 </div>
 <div style={{display:'grid',gridTemplateColumns:'repeat(auto-fit,minmax(min(100%,260px),1fr))',gap:12}}>
 <aside aria-label="Navegação de documentos" style={{minWidth:0}}>
  <form onSubmit={async e=>{e.preventDefault();const r=await send('find',{q:filters.q});setFound(r?.found||[])}}>
   <label>Buscar título, etiqueta ou conteúdo<input value={filters.q} onChange={e=>setFilters({...filters,q:e.target.value})}/></label>
   <button disabled={filters.q.length<2}>Busca global no conteúdo</button></form>
  {found&&<ul aria-label="Resultados da busca">{found.length?found.map(x=><li key={x.id}><button type="button" onClick={()=>open(x.id)}>{x.title} v{x.revision} · {x.status}</button><small> {x.snippet}</small></li>):<li>Nada encontrado.</li>}</ul>}
  <label>Estado<select value={filters.status} onChange={e=>setFilters({...filters,status:e.target.value})}><option value="">Todos</option>{['Revisão','Publicado','Histórico','Arquivado','Revogado'].map(k=><option key={k}>{k}</option>)}</select></label>
  <label>Tipo<select value={filters.kind} onChange={e=>setFilters({...filters,kind:e.target.value})}><option value="">Todos</option>{data.kinds.map(k=><option key={k}>{k}</option>)}</select></label>
  <label>Etiqueta<select value={filters.tag} onChange={e=>setFilters({...filters,tag:e.target.value})}><option value="">Todas</option>{tags.map(k=><option key={k}>{k}</option>)}</select></label>
  {favorites.length>0&&<details open><summary>Favoritos</summary>{favorites.map(s=>{const x=latest.find(y=>y.slug===s);return x&&<button type="button" key={s} onClick={()=>open(x.id)}>★ {x.title}</button>})}</details>}
  {recent.length>0&&<details><summary>Recentes</summary>{recent.map(x=>{const y=latest.find(z=>z.slug===x.slug);return y&&<button type="button" key={x.slug} onClick={()=>open(y.id)}>{y.title}</button>})}</details>}
  <div role="tree" aria-label="Pastas">{folders.map(f=><details key={f} open role="treeitem" aria-expanded="true"><summary>📁 {f}</summary>
   <ul role="group">{visible.filter(x=>x.folder===f).map(x=><li key={x.id} role="treeitem" aria-selected={x.slug===doc.slug}>
    <button type="button" disabled={x.critical} onClick={()=>open(x.id)}>{x.title} · v{x.revision} · {x.status}{x.comments?` · 💬${x.comments}`:''}</button>
    <button type="button" aria-label={(favorites.includes(x.slug)?'Desfavoritar ':'Favoritar ')+x.title} aria-pressed={favorites.includes(x.slug)} onClick={()=>fav(x.slug)}>{favorites.includes(x.slug)?'★':'☆'}</button></li>)}</ul></details>)}</div>
  {author&&<><button type="button" onClick={newDoc}>Novo documento</button>
  <label>Importar MD (um ou lote), ZIP editorial ou anexar TXT, PNG, PDF<input type="file" multiple accept=".md,.zip,.txt,.png,.pdf" onChange={e=>upload(e.target.files)}/></label></>}
 </aside>
 <div style={{minWidth:0,gridColumn:'span 2'}}>
  <div role="tablist" aria-label="Documentos abertos" style={{display:'flex',flexWrap:'wrap',gap:4}}>{tabs.map(t=><span key={t.key}>
   <button type="button" role="tab" aria-selected={t.key===cur} onClick={()=>switchTo(t.key)}>{t.doc.title||'Novo'}{t.doc.markdown!==t.saved?' ●':''}</button>
   <button type="button" aria-label={'Fechar '+(t.doc.title||'Novo')} onClick={()=>closeTab(t.key)}>×</button></span>)}</div>
  <p role="status">{notice}</p>
  {recover&&<div role="alert">Rascunho local de {when(recover.at)} encontrado.
   <button type="button" onClick={()=>{patchTab({doc:{...doc,...recover.doc,id:doc.id,base:recover.base}});setRecover(null);warn('Rascunho recuperado.')}}>Recuperar rascunho</button>
   <button type="button" onClick={()=>{store.del(prefix+'rascunho:'+(recover.doc.slug||'novo'));setRecover(null)}}>Descartar rascunho</button></div>}
  {(!selected||!selected.critical)&&<form onSubmit={save}>
  <details open={!doc.id}><summary>Metadados</summary>
  <fieldset disabled={!author}>
   <label>Identificador<input required value={doc.slug} onChange={e=>change({slug:e.target.value})}/></label>
   <label>Título editorial<input required value={doc.title} onChange={e=>change({title:e.target.value})}/></label>
   <label>Pasta editorial<input value={doc.folder} onChange={e=>change({folder:e.target.value})}/></label>
   <label>Prioridade editorial<input type="number" min="1" max="5" value={doc.priority} onChange={e=>change({priority:Number(e.target.value)})}/></label>
   <label>Tipo documental<select value={doc.kind} onChange={e=>change({kind:e.target.value})}>{data.kinds.map(k=><option key={k}>{k}</option>)}</select></label>
   <label>Etiquetas (vírgula)<input value={(doc.tags||[]).join(', ')} onChange={e=>change({tags:e.target.value.split(',').map(x=>x.trim()).filter(Boolean)})}/></label>
   <button type="button" disabled={!!doc.markdown} onClick={()=>change({markdown:data.templates[doc.kind]})}>Inserir modelo</button>
  </fieldset></details>
  <details><summary>RAG e uso por agentes</summary><fieldset disabled={!author}>
   <label>Base de conhecimento<select value={ragOf.base||''} onChange={e=>setRag84({base:e.target.value})}><option value="">Sem indexação</option>{data.bases.map(b=><option key={b.alias} value={b.alias}>{b.alias}{b.active?'':' (inativa)'}</option>)}</select></label>
   <label>Agentes (vírgula)<input value={(ragOf.agents||[]).join(', ')} onChange={e=>setRag84({agents:e.target.value.split(',').map(x=>x.trim()).filter(Boolean)})}/></label>
   <label>Setores (vírgula)<input value={(ragOf.sectors||[]).join(', ')} onChange={e=>setRag84({sectors:e.target.value.split(',').map(x=>x.trim()).filter(Boolean)})}/></label>
   <label><input type="checkbox" checked={!!ragOf.mandatory} onChange={e=>setRag84({mandatory:e.target.checked})}/> Obrigatório</label>
   <label>Classificação<select value={ragOf.classification||'Interno'} onChange={e=>setRag84({classification:e.target.value})}>{data.classes.map(k=><option key={k}>{k}</option>)}</select></label>
  </fieldset>
  <p>Só a versão publicada e aprovada entra no índice oficial.</p>
  {selected?.status==='Publicado'&&ragOf.base&&<div>
   <button type="button" onClick={async()=>setRag(await send('fragments',{id:doc.id}))}>Ver fragmentos indexados</button>
   {!author&&<button type="button" onClick={()=>send('reindex',{id:doc.id})}>Reindexar</button>}
   <label>Pergunta de teste<input id="rag84q" defaultValue=""/></label>
   <button type="button" onClick={async()=>setRag(await send('rag-test',{id:doc.id,question:document.getElementById('rag84q').value}))}>Testar recuperação</button>
   {rag&&<div aria-label="Resultado RAG">{'indexed' in rag&&<p>{rag.indexed?`Indexado: md:${doc.slug} v${rag.version} em ${rag.alias}`:'Ainda não indexado ('+(rag.status||'sem job')+')'}</p>}
    {(rag.parts||[]).map((p,i)=><blockquote key={i}><strong>{p.section}</strong> {p.text}</blockquote>)}
    {rag.cited&&<p>{rag.cited.length?rag.cited.map((h,i)=><span key={i}>Citação: {h.source} v{h.version} · {h.section} · {h.score}<br/></span>):'Este documento não foi citado.'}</p>}</div>}
  </div>}</details>
  {editing&&author&&<div role="toolbar" aria-label="Formatação" style={{display:'flex',flexWrap:'wrap',gap:4}}>
   {fx('Negrito',v=>wrap(v,'**'),'Control+B')}{fx('Itálico',v=>wrap(v,'*'),'Control+I')}{fx('Título',v=>linePrefix(v,'## '))}{fx('Lista',v=>linePrefix(v,'- '))}
   {fx('Tarefa',v=>linePrefix(v,'- [ ] '))}{fx('Citação',v=>linePrefix(v,'> '))}{fx('Link',v=>wrap(v,'[','](arquivo.md)'),'Control+K')}{fx('Código',v=>wrap(v,'```sql\n','\n```'))}
   {fx('Tabela',v=>insert(v,'\n| Coluna | Valor |\n|---|---|\n| a | 1 |\n'))}{fx('Mermaid',v=>insert(v,'\n```mermaid\ngraph TD\nA[Início] --> B[Fim]\n```\n'))}
   {fx('Buscar e substituir',commands.search,'Control+F')}{fx('Desfazer',commands.undo,'Control+Z')}{fx('Refazer',commands.redo,'Control+Shift+Z')}
  </div>}
  <div style={{display:'grid',gridTemplateColumns:mode==='Lado a lado'?`repeat(auto-fit,minmax(min(100%,${Math.round(width*6)}px),1fr))`:'1fr',gap:12,width:'100%'}}>
   <CodeEditor hidden={!editing} value={doc.markdown} onChange={markdown=>change({markdown})} readOnly={!author} dark={theme==='Escuro'} viewRef={view} onScroll={onScroll} suggestions={suggestions}/>
   {mode==='Apresentação'?<div aria-label="Apresentação" aria-roledescription="apresentação" tabIndex={0} style={{fontSize:'1.3em',minHeight:'50vh'}}
     onKeyDown={e=>{if(e.key==='ArrowRight')setSlide(s=>Math.min(slides.length-1,s+1));if(e.key==='ArrowLeft')setSlide(s=>Math.max(0,s-1))}}>
     <Preview value={slides[slide]||''} files={doc.files} follow={follow} label={`Slide ${slide+1} de ${slides.length}`}/>
     <button type="button" disabled={slide<=0} onClick={()=>setSlide(slide-1)}>Anterior</button> {slide+1}/{slides.length} <button type="button" disabled={slide>=slides.length-1} onClick={()=>setSlide(slide+1)}>Próximo</button></div>
   :mode!=='Editar'&&<Preview value={doc.markdown} files={doc.files} follow={follow} innerRef={preview} style={mode==='Lado a lado'?{maxHeight:'65vh',overflow:'auto'}:{maxWidth:mode==='Leitura'?'72ch':undefined,margin:mode==='Leitura'?'auto':undefined}}/>}
  </div>
  {Object.keys(doc.files||{}).map(k=><span key={k}>anexos/{k} </span>)}
  {author&&<button>Enviar para revisão</button>}
  </form>}
  {selected&&<>
  <p>Fonte · {selected.slug}.md v{selected.revision} · autoria {selected.owner} · {when(selected.created)} · {selected.reviewer?'revisão '+selected.reviewer:'Revisão pendente'}</p>
  <div role="group" aria-label="Exportar">{['MD','HTML','PDF','ZIP','Pasta'].map(k=><button type="button" key={k} disabled={k!=='MD'&&selected.status!=='Publicado'} onClick={()=>exportAs(k)}>{k==='Pasta'?'Exportar pasta em ZIP':'Exportar '+k}</button>)}</div>
  {!author&&selected.status==='Revisão'&&<button type="button" onClick={()=>send('approve',{id:doc.id})}>Aprovar e publicar</button>}
  {!author&&selected.status==='Publicado'&&<button type="button" onClick={()=>{if(confirm('Arquivar esta versão? Ela sai do índice oficial.'))send('archive',{id:doc.id})}}>Arquivar</button>}
  {!author&&['Publicado','Histórico'].includes(selected.status)&&[false,true].map(critical=><button type="button" key={String(critical)} onClick={()=>{if(confirm('Revogar esta versão?')){closeTab(cur);send('revoke',{id:doc.id,critical})}}}>{critical?'Bloqueio crítico':'Revogar'}</button>)}
  <details><summary>Histórico ({history.length})</summary><ul>{history.map(x=><li key={x.id}>v{x.revision} · {x.status} · {x.owner} · {when(x.created)}{x.restored?` · recuperada de v${x.restored}`:''}
   {x.id!==doc.id&&!x.critical&&<button type="button" onClick={async()=>setDiff((await send('compare',{id:doc.id,other:x.id}))?.diff||'Sem diferenças')}>Comparar com v{x.revision}</button>}
   {author&&x.id!==doc.id&&!x.critical&&<button type="button" onClick={async()=>{const r=await send('open',{id:x.id});if(r){change({markdown:r.markdown,restored:x.revision});warn(`Conteúdo da v${x.revision} carregado; salve para criar nova versão.`)}}}>Recuperar como nova versão</button>}</li>)}</ul>
   {diff&&<pre aria-label="Comparação">{diff}</pre>}</details>
  <details onToggle={async e=>{if(e.currentTarget.open)setNotes((await send('comments',{id:doc.id}))?.comments||[])}}><summary>Comentários ({selected.comments||0})</summary>
   {(notes||[]).map(n=><p key={n.id}><strong>{n.author}</strong> · v{n.revision} · {when(n.created)}: {n.comment}</p>)}
   <form onSubmit={async e=>{e.preventDefault();const t=e.currentTarget.elements.texto;if(await send('comment',{id:doc.id,text:t.value})){t.value='';setNotes((await send('comments',{id:doc.id}))?.comments||[])}}}>
    <label>Novo comentário<textarea name="texto" maxLength="500" required/></label><button>Comentar</button></form></details>
  </>}
 </div></div>
 <h3>Citações por atividade</h3>
 {data.activities.map(a=><div key={a.id}>#{a.id} {a.citations.map(x=><button type="button" key={x.id} disabled={x.blocked} onClick={()=>open(x.id)}>{x.slug} v{x.revision} {x.blocked?'· bloqueada':''}</button>)}</div>)}
 </section>
}
