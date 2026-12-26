import './legado.css'
import React,{useEffect,useState} from 'react'
import {post} from './api.js'
import {ir,comConsulta} from './rotas.js'
import {Acoes} from './Acoes.jsx'

const titles={global:'Global',sistema:'Sistema',modulo:'Módulo',metamodelo:'Metamodelo MySQL',fisico:'Relações físicas',codigo:'Regras do código'}
const kinds={approval:'Aprovação',alert:'Alerta',search:'Busca',conflict:'Conflito'}
function Source({doc}){
  return <details><summary>{titles[doc.key]} · v{doc.version} · #{doc.id}</summary>
    <pre>{JSON.stringify(doc.body,null,2)}</pre><span>SHA-256 {doc.hash}</span>
    <span>{doc.author} · {doc.approval?'Aprovação #'+doc.approval:'Em revisão'}</span></details>
}
// Regras aprovadas, atividades com o contexto fixado, busca e histórico do conhecimento da fábrica.
export default function Regras({session,consulta}){
  const tab=['Atividades','DNA','Busca','Histórico'].includes(consulta.ver)?consulta.ver:'Atividades',setTab=t=>ir(comConsulta({ver:t}))
  const [data,setData]=useState(null)
  const [message,setMessage]=useState('')
  const [busy,setBusy]=useState(false)
  const [search,setSearch]=useState(null)
  const [pair,setPair]=useState([null,null])
  const call=(op,args={})=>post('catalog/'+session.project,{op,...args},session.csrf)
  const refresh=()=>call('state').then(setData).catch(e=>setMessage(e.message))
  useEffect(()=>{refresh()},[])
  async function act(op,args={}){
    setBusy(true);setMessage('')
    try{
      const result=await call(op,args)
      if(op==='search') setSearch(result)
      else if(op==='export'){
        const link=document.createElement('a')
        link.href=URL.createObjectURL(new Blob([JSON.stringify(result,null,2)],{type:'application/json'}))
        link.download='atividade-'+args.id+'.json';link.click()
        URL.revokeObjectURL(link.href)
      }else{
        setMessage(result.blocked||'Registro salvo · #'+result.id)
        if(op==='open'&&result.id)setPair([null,null])
      }
      setData(await call('state'))
    }catch(e){setMessage(e.message)}
    finally{setBusy(false)}
  }
  function submit(op,args={}){
    return e=>{
      e.preventDefault()
      const fields=Object.fromEntries(new FormData(e.currentTarget))
      if(op==='draft')fields.critical=!!fields.critical
      act(op,{...args,...fields})
    }
  }
  const list=data?.activities||[]
  const alerts=data?.events.filter(e=>e.kind==='alert'&&e.data.owner===session.person)||[]
  return <div className="legado"><Acoes><button onClick={refresh}>Atualizar</button></Acoes><p role="status">{message||(!data?'Carregando…':'')}</p>
    {data&&<fieldset disabled={busy}>
      {alerts.length>0&&<details className="notice"><summary>{alerts.length} alerta(s) de atualização crítica</summary>
        {alerts.map(e=><p key={e.id}>Atividade #{e.data.activity} · Documento #{e.data.document} · {e.data.message}</p>)}</details>}
      <nav>{['Atividades','DNA','Busca','Histórico'].map(t=><button key={t} aria-pressed={tab===t} onClick={()=>setTab(t)}>{t}</button>)}</nav>
      {tab==='Atividades'&&<>
        {data.role==='autor'&&<form onSubmit={submit('open')}><input required name="text" aria-label="Título" placeholder="Título da atividade"/><button>Abrir atividade</button></form>}
        <h3>Comparar contextos</h3>
        {!list.length?'Nenhuma atividade aberta.':<div className="compare">{[0,1].map(i=>{
          const item=list.find(r=>r.id===pair[i])||list.at(i-2)||list[0]
          return <div key={i}><select aria-label={'Atividade '+(i+1)} value={item.id} onChange={e=>setPair(pair.map((n,j)=>j===i?Number(e.target.value):n))}>
            {list.map(r=><option key={r.id} value={r.id}>#{r.id} {r.data.title}</option>)}</select>
            <p>{item.actor} · {new Date(item.created).toLocaleString('pt-BR',{timeZone:'America/Sao_Paulo'})}</p>
            <strong>{Object.entries(item.data.rules).map(([k,v])=>k+' '+v.value).join(' · ')}</strong>
            {Object.values(item.data.context).map(d=><Source key={d.id} doc={d}/>)}
            <button onClick={()=>act('export',{id:item.id})}>Exportar JSON</button></div>
        })}</div>}
      </>}
      {tab==='DNA'&&<>
        {data.missing?.length>0&&<section><h3>Regras que faltam nesta fábrica</h3>
          <p>Os agentes só trabalham depois que estes documentos forem escritos e aprovados por outra pessoa: {data.missing.map(m=>m.name).join(', ')}.</p>
          {data.role==='autor'&&<form onSubmit={submit('start')} className="decision">
            <label>Documento<select name="first" required>{data.missing.map(m=><option key={m.id} value={m.id}>{m.name}</option>)}</select></label>
            <label>Conteúdo, uma regra por linha<textarea name="lines" rows="4" required maxLength={2000}/></label>
            <button>Enviar primeira versão para revisão</button></form>}</section>}
        {!data.documents.length?null:data.role==='autor'&&<form onSubmit={submit('draft')}>
          <select name="key" aria-label="Escopo"><option value="modulo">Módulo</option><option value="sistema">Sistema</option><option value="global">Global</option></select>
          <select name="rule" aria-label="Regra"><option>limite</option><option>formato</option></select>
          <select name="level" aria-label="Prioridade"><option>obrigatória</option><option>preferência</option></select>
          <input name="text" placeholder="Novo valor" required/>
          <label><input type="checkbox" name="critical"/> Crítica</label><button>Enviar para revisão</button></form>}
        {[...data.documents].reverse().map(d=><div key={d.id}><Source doc={d}/>
          {d.critical&&<span>Atualização crítica</span>}
          {!d.approval&&data.role==='revisor'&&<form onSubmit={submit('approve',{id:d.id})}><input required name="text" placeholder="Motivo da aprovação"/><button>Aprovar v{d.version}</button></form>}</div>)}
      </>}
      {tab==='Busca'&&<><form onSubmit={submit('search')}><input name="text" required placeholder="Buscar nas fontes aprovadas"/><button>Buscar</button></form>
        {search?.matches.map(d=><Source key={d.id} doc={d}/>)}
        {!!search?.gaps.length&&<p>Lacuna registrada · {search.gaps.join(', ')}</p>}</>}
      {tab==='Histórico'&&[...data.events,...list,...data.documents.map(d=>({id:d.id,created:d.created,actor:d.author,kind:'document',data:d}))].sort((a,b)=>b.id-a.id).map(e=><details key={e.id}>
        <summary>#{e.id} · {kinds[e.kind]|| (e.kind==='activity'?'Atividade':'Documento')} · {e.actor} {e.created&&new Date(e.created).toLocaleString('pt-BR',{timeZone:'America/Sao_Paulo'})}</summary>
        <pre>{JSON.stringify(e.data,null,2)}</pre></details>)}
    </fieldset>}
  </div>
}
