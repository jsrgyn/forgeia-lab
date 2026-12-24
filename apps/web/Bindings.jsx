import React,{useState} from 'react'
const opts=xs=>xs.map(x=><option key={x}>{x}</option>)
const values=e=>{e.preventDefault();return Object.fromEntries(new FormData(e.currentTarget))}
export default function Bindings({data,send,selectedAgent,navigate}){
 const [chosen,set]=useState(selectedAgent||'')
 const [proof,show]=useState()
 const list=data.bases.filter(x=>!chosen||x.agent===chosen)
 return <section style={{overflowWrap:'anywhere'}}>
 <h2>Conhecimento e RAG</h2>
 <p>As regras obrigatórias continuam vigentes com busca desligada. A publicação depende da aprovação de outra pessoa.</p>
 <label>Filtrar agente<select value={chosen} onChange={e=>{set(e.target.value);show(null)}}><option value="">Todos</option>
 {Object.entries(data.agents).map(([k,v])=><option key={k} value={k}>{v}</option>)}</select></label>
 <button onClick={()=>navigate('Conhecimento · RAG')}>Abrir bases e coleções</button>
 {!list.length&&<p>Sem base visível para este agente.</p>}
 {list.map(s=>{
 const call=(op,args={})=>send(op,{alias:s.alias,...args})
 const p=s.effective
 const bind=e=>{
   const a=values(e)
   for(const k of ['mandatory','optional'])a[k]=new FormData(e.currentTarget).getAll(k)
   for(const k of ['deny','suggest','citations'])a[k]=!!a[k]
   call('bind',{...a,agent:s.agent,budget:Number(a.budget),priority:Number(a.priority)})
 }
 return <article key={s.alias}>
 <h3>{data.agents[s.agent]} · {s.alias} · {s.collection}</h3>
 <p>{!s.active?'Base inativa':!p?'Sem vínculo aprovado':p.deny?'Negação superior':p.conflict?'Conflito obrigatório':p.mode+' · '+p.budget+' bytes'}</p>
 {p&&<details><summary>Configuração efetiva e origem</summary>
 {Object.entries(p.origins).map(([k,v])=><p key={k}>{k} · {String(p[k])} · {v}</p>)}
 <p>Fixos · {Object.keys(p.mandatory).join(', ')||'nenhum'}</p></details>}
 <details><summary>Adicionar vínculo</summary><form onSubmit={bind} className="decision">
 <label>Escopo<select name="scope" defaultValue="Agente">{opts(data.scopes)}</select></label>
 <label>Identificador do destino, vazio para o agente da base<input name="target"/></label>
 <label>Modo<select name="mode" defaultValue="Automático">{opts(data.modes)}</select></label>
 <label>Termo para busca condicional<input name="condition"/></label>
 <label>Prioridade<input type="number" name="priority" defaultValue="10" min="0" max="100"/></label>
 <label>Orçamento em bytes<input type="number" name="budget" defaultValue="1800" min="100" max="6000"/></label>
 <label>Estratégia<select name="strategy" defaultValue="Híbrida">{opts(['Textual','Vetorial','Híbrida'])}</select></label>
 <fieldset><legend>Fontes da coleção</legend>{s.documents.map(d=><div key={d}>{d}<label><input type="checkbox" value={d} name="mandatory"/>Obrigatória</label>
 <label><input type="checkbox" value={d} name="optional"/>Opcional</label></div>)}</fieldset>
 <label><input type="checkbox" name="deny"/>Negar acesso</label>
 <label><input type="checkbox" name="suggest"/>Permitir sugestões</label>
 <label><input type="checkbox" name="citations" defaultChecked/>Citar fontes</label>
 <button>Enviar vínculo para revisão</button></form></details>
 {s.bindings.map(b=><p key={b.id}>{b.scope} · {b.mode} · {b.author} · {b.deny?'Negar':'Permitir'} · {b.mandatory.join(', ')}
 {b.revoked?' Revogado':<button onClick={()=>call(b.approved?'revoke':'approve',{id:b.id})}>{b.approved?'Revogar vínculo':'Aprovar vínculo'}</button>}</p>)}
 <form onSubmit={async e=>{const a=values(e);const v=await call('try',a);show(v&&{...v,alias:s.alias})}}>
 <label>Pergunta de teste<input required name="question" defaultValue="Qual o prazo de revisão das mudas?"/></label>
 <button>Testar contexto</button></form>
 {proof?.alias===s.alias&&<p>{[proof.refs.length+' fontes',proof.bytes+' bytes',proof.ms+' ms',...proof.warnings,'impressão digital '+proof.input].join(' · ')}</p>}
 <details><summary>Propostas de conhecimento</summary>
 <form onSubmit={e=>call('propose',values(e))}>
 <label>Tipo<select name="kind">{opts(data.kinds)}</select></label>
 <label>Título<input name="title" required/></label><label>Proposta fictícia<textarea name="text" required/></label>
 <button>Propor para revisão</button></form>
 {s.proposals.map(x=><div key={x.id}><strong>{x.kind} · {x.title}</strong><p>{x.text}</p>{x.published?'Publicado · reindexe a base':<button onClick={()=>call('publish',{id:x.id})}>Aprovar publicação</button>}</div>)}
 </details></article>})}
 </section>
}
