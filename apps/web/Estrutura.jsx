import React,{useState} from 'react'
import {Field,Form} from './campos.jsx'

export default function Estrutura({data,send}){
  const [q,search]=useState('')
  const [id,pick]=useState('')
  const [kind,setKind]=useState('Setor')
  const nodes=data.nodes.filter(x=>!x.archived)
  const selected=nodes.find(x=>x.id===id)
  const choices=k=>nodes.filter(x=>data.types[k].includes(x.kind))
  function tree(parent){
    return nodes.filter(x=>parent===null?!nodes.some(n=>n.id===x.parent):x.parent===parent).map(x=><li key={x.id}>
      <button aria-pressed={id===x.id} onClick={()=>pick(x.id)}>{x.kind} · {x.name}</button> {x.owner_name}
      <ul>{tree(x.id)}</ul></li>)
  }
  const matches=nodes.filter(n=>n.name.toLowerCase().includes(q.toLowerCase()))
  return <>
    <label>Buscar estrutura <input type="search" value={q} onChange={e=>search(e.target.value)}/></label>
    {!matches.length?<p>Nenhum item encontrado.</p>:q?<nav>{matches.map(n=><button key={n.id} onClick={()=>pick(n.id)}>{n.kind} · {n.name}</button>)}</nav>:<ul>{tree(null)}</ul>}
    {data.editable&&<details><summary>Novo item</summary>
      <label>Tipo<select value={kind} onChange={e=>setKind(e.target.value)}>{Object.keys(data.types).map(k=><option key={k}>{k}</option>)}</select></label>
      <Form send={send} op="create" extra={{kind}} title="Criar">
        <Field name="name" label="Nome"/><Field name="owner" label="Responsável" options={data.people}/>
        {kind!=='Unidade'&&<Field name="parent" label="Superior" options={choices(kind)}/>}
      </Form></details>}
    {data.editable&&<details><summary>Alocar demanda</summary><p>Leva a demanda ao lugar que cuida dela. Quem tem alcance limitado só vê as demandas do seu lugar.</p>
      <Form send={send} op="allocate" title="Alocar"><Field name="name" label="Código da demanda"/><Field name="target" label="Lugar" options={nodes.map(n=>({id:n.id,name:n.kind+' · '+n.name}))}/></Form></details>}
    {selected&&<div key={id} className="job"><h3>{selected.name}</h3>
      <p>Pendências diretas · {data.pending.filter(x=>x.node===id).map(x=>x.code).join(', ')||'Nenhuma'}</p>
      {data.links.filter(x=>x.node===id).map(x=><p key={x.id}>{x.duty} · {x.person||nodes.find(n=>n.id===x.target)?.name} · {x.scope} · {x.since} até {x.until_day||'sem término'}</p>)}
      {data.editable&&<>
        <button onClick={()=>send('preview',{id})}>Prévia de impacto</button>
        <Form send={send} op="edit" extra={{id}} title="Salvar alterações"><Field name="name" label="Nome atual" value={selected.name}/><Field name="owner" label="Responsável atual" value={selected.owner_name} options={data.people}/></Form>
        {selected.parent&&<Form send={send} op="move" extra={{id}} title="Mover" confirm><Field name="parent" label="Novo superior" options={choices(selected.kind).filter(x=>x.id!==id)}/></Form>}
        <details><summary>Associação ou delegação</summary>
          <Form send={send} op="link" extra={{id}} title="Vincular">
            <Field name="duty" label="Função" options={['Membro','Líder','Orquestrador','Delegação']}/>
            <Field name="owner" label="Pessoa" options={data.people} optional/>
            <Field name="target" label="Equipe para delegação" options={nodes.filter(x=>x.kind==='Equipe'&&x.id!==id)} optional/>
            <Field name="scope" label="Escopo"/><Field name="since" label="Início" type="date"/><Field name="until" label="Fim" type="date" optional/>
          </Form>
        </details>
        <Form send={send} op="archive" extra={{id}} title="Arquivar" confirm><Field name="target" label="Destino da transferência" options={nodes.filter(x=>x.kind===selected.kind&&x.id!==id)} optional/></Form>
      </>}
    </div>}
  </>
}
