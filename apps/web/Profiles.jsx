import React,{useState} from 'react'
import {CodeEditor,Preview} from './Markdown84.jsx'
// Etapa 84: as instruções do perfil usam o mesmo editor Markdown (CodeMirror + prévia segura) da biblioteca editorial.
function MdField({name,label,defaultValue}){
  const [value,setValue]=useState(defaultValue||'')
  const [show,setShow]=useState(false)
  return <fieldset><legend>{label}</legend>
    <input type="hidden" name={name} value={value}/>
    <button type="button" aria-pressed={show} onClick={()=>setShow(!show)}>{show?'Editar Markdown':'Prévia'}</button>
    <CodeEditor hidden={show} value={value} onChange={setValue} label={label}/>
    {show&&<Preview value={value} label={'Prévia · '+label}/>}
  </fieldset>
}
const TABS=['Perfis','Fichas','Matriz','Avaliação e roteamento','Níveis','Catálogo','Coleções DBA','Importar e exportar']
const opts=xs=>xs.map(x=><option key={x}>{x}</option>)
const list=v=>String(v||'').split('\n').map(x=>x.trim()).filter(Boolean)
const when=t=>t?new Date(t*1000).toLocaleString('pt-BR'):'—'

function Editor({data,send,item,done}){
  const levels=data.levels.map(x=>x.name)
  const submit=async e=>{
    e.preventDefault()
    const f=new FormData(e.currentTarget),a=Object.fromEntries(f)
    for(const k of ['responsibilities','required','technical','priorities','skills','tools','rag','documents','quality','criteria'])a[k]=list(a[k])
    a.behaviors=f.getAll('behaviors');a.parents=f.getAll('parents')
    a.competences=item?.competences||[]
    const r=await send(item?'edit':'create',item?{...a,id:item.id,version:item.version}:a)
    if(r)done()
  }
  const v=k=>item?.[k]??''
  const l=k=>(item?.[k]||[]).join('\n')
  return <form onSubmit={submit} className="decision">
   <label>Nome<input name="name" required defaultValue={v('name')}/></label>
   <label>Alias<input name="alias" required pattern="[a-z][a-z0-9\-]{2,39}" defaultValue={v('alias')}/></label>
   <label>Tipo<select name="type" defaultValue={v('type')||'Especialização'}>{opts(['Personalidade','Especialização'])}</select></label>
   <label>Responsável humano<select name="owner" defaultValue={v('owner')||data.people[0]}>{opts(data.people)}</select></label>
   <label>Profissão ou função<input name="function" list="profissoes" defaultValue={v('function')}/></label>
   <datalist id="profissoes">{data.professions.map(x=><option key={x} value={x}/>)}</datalist>
   <label>Área<input name="area" defaultValue={v('area')}/></label>
   <label>Descrição<input name="description" defaultValue={v('description')}/></label>
   <label>Objetivo<input name="objective" defaultValue={v('objective')}/></label>
   <label>Estilo de comunicação<input name="communication" defaultValue={v('communication')}/></label>
   <label>Metodologia<input name="methodology" defaultValue={v('methodology')}/></label>
   <label>Nível de autonomia<select name="autonomy" defaultValue={v('autonomy')}><option value="">Herdar</option>{opts(levels)}</select></label>
   <label>Limites<input name="limits" defaultValue={v('limits')}/></label>
   <fieldset><legend>Herda de</legend>{data.profiles.filter(p=>p.id!==item?.id&&p.state!=='Arquivado').map(p=>
     <label key={p.id}><input type="checkbox" name="parents" value={p.id} defaultChecked={item?.parents?.includes(p.id)}/>{p.name}</label>)}</fieldset>
   <fieldset><legend>Comportamentos combináveis</legend>{data.behaviors.map(b=>
     <label key={b}><input type="checkbox" name="behaviors" value={b} defaultChecked={item?.behaviors?.includes(b)}/>{b}</label>)}</fieldset>
   {[['responsibilities','Responsabilidades'],['required','Conhecimentos obrigatórios'],['technical','Competências técnicas'],['priorities','Prioridades'],
     ['skills','Skills'],['tools','Ferramentas recomendadas'],['rag','Coleções RAG'],['documents','Documentos'],['quality','Critérios de qualidade'],['criteria','Critérios de avaliação']]
     .map(([k,t])=><label key={k}>{t} (uma por linha)<textarea name={k} defaultValue={l(k)}/></label>)}
   <MdField name="instructions" label="Instruções em Markdown" defaultValue={v('instructions')}/>
   <button>{item?'Salvar nova versão':'Criar rascunho'}</button>
  </form>
}

function Profile({p,data,send}){
  const [edit,setEdit]=useState(false)
  const e=p.effective||{}
  return <article aria-label={'Perfil '+p.name}>
   <h3>{p.name} · {p.type} · {p.state} · v{p.version}</h3>
   <p>{p.alias} · {p.function||'sem função'} · responsável {p.owner} · herança {(e.chain||[]).join(' → ')}</p>
   {e.conflicts?.length>0&&<p role="alert">Conflito: {e.conflicts.join(', ')}. Defina o valor no próprio perfil antes de ativar.</p>}
   <details><summary>Configuração efetiva e origem</summary>
    {Object.entries(e.origins||{}).map(([k,o])=><p key={k}>{k} · {String(e[k]).slice(0,120)} · {o}</p>)}
    <p>Comportamentos · {(e.behaviors||[]).join(', ')||'nenhum'}</p><p>RAG · {(e.rag||[]).join(', ')||'nenhuma'}</p>
    <pre style={{whiteSpace:'pre-wrap'}}>{e.instructions}</pre></details>
   <div className="actions">
    {p.state!=='Arquivado'&&<button onClick={()=>setEdit(!edit)}>{edit?'Fechar edição':'Editar'}</button>}
    {p.state!=='Ativo'&&p.state!=='Arquivado'&&<button onClick={()=>send('activate',{id:p.id})}>Ativar</button>}
    {p.state==='Ativo'&&<button onClick={()=>send('inactivate',{id:p.id})}>Inativar</button>}
    {p.state!=='Arquivado'&&<button onClick={()=>send('archive',{id:p.id})}>Arquivar</button>}
    <form onSubmit={ev=>{ev.preventDefault();const f=Object.fromEntries(new FormData(ev.currentTarget));send('clone',{id:p.id,...f})}}>
     <label>Nome do clone<input name="name" required/></label><label>Alias do clone<input name="alias" required pattern="[a-z][a-z0-9\-]{2,39}"/></label>
     <button>Clonar</button></form>
   </div>
   {edit&&<Editor data={data} send={send} item={p} done={()=>setEdit(false)}/>}
  </article>
}

export default function Profiles({data,send,trial}){
  const [tab,setTab]=useState('Perfis')
  const [filter,setFilter]=useState('')
  const [result,show]=useState()
  const [text,setText]=useState('')
  const people=[...new Set(data.profiles.map(p=>p.owner).concat(data.people||[]))]
  const d={...data,people}
  const matrix=data.matrix.filter(m=>!filter||[m.name,m.vendor,m.competence,m.category].join(' ').toLowerCase().includes(filter.toLowerCase()))
  return <section style={{overflowWrap:'anywhere'}}>
   <h2>Personalidades e especializações</h2>
   <p>Perfis orientam comportamento e competência. Não concedem acesso: permissões continuam em Personas e kits e em Bancos de dados.</p>
   <div role="tablist">{TABS.map(t=><button key={t} role="tab" aria-selected={t===tab} onClick={()=>{setTab(t);show(null)}}>{t}</button>)}</div>
   {!data.profiles.length&&<p>Nenhum perfil cadastrado. <button onClick={()=>send('seed')}>Criar dados iniciais</button></p>}
   {tab==='Perfis'&&<>
    <details><summary>Novo perfil</summary><Editor data={d} send={send} done={()=>{}}/></details>
    {data.profiles.filter(p=>p.state!=='Arquivado').map(p=><Profile key={p.id} p={p} data={d} send={send}/>)}
    <details><summary>Arquivados</summary>{data.profiles.filter(p=>p.state==='Arquivado').map(p=><p key={p.id}>{p.name} · v{p.version}</p>)}</details>
   </>}
   {tab==='Fichas'&&data.cards.map(c=><article key={c.agent} aria-label={'Ficha '+c.name}>
    <h3>{c.name}</h3><p>Personalidade {c.principal} · Especializações {c.specializations.join(', ')||'nenhuma'}</p>
    <p>{c.summary}</p><p>{c.permissions}</p>
    <details><summary>Competências ({c.matrix.length})</summary>{c.matrix.map((m,i)=><p key={i}>{m.competence} · {m.vendor} {m.version} · declarado {m.level||'—'} · avaliado {m.evaluated??'sem nota'}</p>)}</details>
    <details><summary>Avaliações ({c.evaluations.length})</summary>{c.evaluations.map(e=><p key={e.id}>{when(e.at)} · {e.exercise} · {e.score}/100 · {e.validation}</p>)}</details>
    <details><summary>Histórico do perfil</summary>{c.history.map(h=><p key={h.version+'-'+h.at}>v{h.version} · {when(h.at)} · {h.actor}</p>)}</details>
   </article>)}
   {tab==='Matriz'&&<>
    <label>Filtrar por agente, tecnologia, competência ou categoria<input value={filter} onChange={e=>setFilter(e.target.value)}/></label>
    <div style={{overflowX:'auto'}}><table><thead><tr>{['Agente','Categoria','Competência','Tecnologia','Declarado','Avaliado','Amostras','Sucesso','Retrabalho','Estado'].map(h=><th key={h}>{h}</th>)}</tr></thead>
    <tbody>{matrix.map((m,i)=><tr key={i}><td>{m.name}</td><td>{m.category}</td><td>{m.competence}</td><td>{m.vendor} {m.version}</td><td>{m.level||'—'}</td>
     <td>{m.evaluated??'—'}</td><td>{m.samples}</td><td>{m.success}</td><td>{m.rework}</td><td>{m.status}</td></tr>)}</tbody></table></div>
    <p>Notas só aparecem quando medidas por avaliação com gabarito. Nível declarado não é certificação.</p>
   </>}
   {tab==='Avaliação e roteamento'&&<>
    <form className="decision" onSubmit={async e=>{e.preventDefault();const f=Object.fromEntries(new FormData(e.currentTarget));
      show(await send(e.nativeEvent.submitter.value,{exercise:f.exercise,agent:f.agent,alias:f.alias||undefined,manual:f.manual||undefined}))}}>
     <label>Exercício<select name="exercise">{Object.entries(data.exercises).map(([k,x])=><option key={k} value={k}>{x.title}</option>)}</select></label>
     <label>Agente avaliado<select name="agent">{data.cards.map(c=><option key={c.agent} value={c.agent}>{c.name}</option>)}</select></label>
     <label>Alias de banco exigido (opcional)<input name="alias" placeholder="pg-dba"/></label>
     <label>Escolha manual (opcional)<select name="manual"><option value="">Automática</option>{data.cards.map(c=><option key={c.agent} value={c.agent}>{c.name}</option>)}</select></label>
     {trial&&<button name="op" value="evaluate">Avaliar em base descartável</button>}
     <button name="op" value="route">Escolher especialista</button>
    </form>
    {result?.checks&&<article><h3>Nota {result.score}/100 · {result.validation}</h3>
     {result.checks.map(c=><p key={c.check}>{c.ok?'✔':'✘'} {c.check} · {c.kind}</p>)}<pre style={{whiteSpace:'pre-wrap'}}>{result.answer}</pre>
     <p>Modelo {result.model} rev. {result.revision} · {result.bytes} bytes · {result.ms} ms</p></article>}
    {result?.candidates&&<article><h3>Escolhido: {result.candidates.find(x=>x.agent===result.chosen)?.name||'nenhum'}{result.manual?' (manual)':''} · revisão {result.review}</h3>
     <p>Critérios em ordem: {result.criteria.join(' → ')}</p>
     {result.candidates.map(x=><p key={x.agent}>{x.name} · {x.eligible?'elegível':'excluído: '+x.reasons.join(', ')} · nota {x.demonstrated??'sem medida'} · declarado {x.declared?'sim':'não'} · fila {x.queue}</p>)}</article>}
   </>}
   {tab==='Níveis'&&<>{data.levels.map(l=><p key={l.id}><strong>{l.name}</strong> · complexidade {l.complexity} · supervisão {l.supervision} · revisão {l.review} · autonomia {l.autonomy} · aprovação humana {l.human} · avaliação mínima {l.minimum}</p>)}
    <form className="decision" onSubmit={e=>{e.preventDefault();send('level',Object.fromEntries(new FormData(e.currentTarget)))}}>
     <label>Novo nível<input name="name" required/></label><label>Complexidade 1–5<input type="number" name="complexity" min="1" max="5" defaultValue="3"/></label>
     <label>Avaliação mínima<input type="number" name="minimum" min="0" max="100" defaultValue="70"/></label><button>Criar nível</button></form>
    <p>Nível, nota ou senioridade nunca concedem privilégios.</p></>}
   {tab==='Catálogo'&&<>{Object.entries(data.vendors).map(([v,versions])=><p key={v}><strong>{v}</strong> · {versions.map(x=>data.tested[v+' '+x]?x+' (testado: '+data.tested[v+' '+x]+')':x).join(', ')}
     {data.lifecycle[v]&&<> · ciclo de vida a conferir em <a href={data.lifecycle[v]} rel="noreferrer">fonte oficial</a></>}</p>)}
    <p>Catálogo de conhecimento não é suporte por driver. Só PostgreSQL 17 e SQLite 3.46 são executados no laboratório.</p>
    <details><summary>Competências</summary>{Object.entries(data.competences).map(([k,v])=><p key={k}><strong>{k}</strong> · {v.join(', ')}</p>)}</details></>}
   {tab==='Coleções DBA'&&data.collections.map(x=><p key={x.id}>{x.name} · {x.state} · {x.sources.length} fontes</p>)}
   {tab==='Importar e exportar'&&<>
    <button onClick={async()=>setText(JSON.stringify(await send('export',{}),null,1))}>Exportar todos os perfis</button>
    <label>JSON de perfis<textarea rows="8" value={text} onChange={e=>setText(e.target.value)}/></label>
    <button onClick={()=>{try{send('import',JSON.parse(text))}catch{show({error:'JSON inválido'})}}}>Importar como rascunho</button>
    {result?.error&&<p role="alert">{result.error}</p>}
    <p>A exportação não inclui segredos, credenciais nem vínculos de acesso.</p></>}
  </section>
}
