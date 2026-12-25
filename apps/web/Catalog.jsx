import Admin from './Admin.jsx'
import Queue from './Queue.jsx'
import React,{useState} from 'react'
import {loadPortalTheme} from './theme69.js'
import {post} from './api.js'

const titles={global:'Global',sistema:'Sistema',modulo:'Módulo',metamodelo:'Metamodelo MySQL',fisico:'Relações físicas',codigo:'Regras do código'}
const kinds={approval:'Aprovação',alert:'Alerta',search:'Busca',conflict:'Conflito'}
function Source({doc}){
  return <details><summary>{titles[doc.key]} · v{doc.version} · #{doc.id}</summary>
    <pre>{JSON.stringify(doc.body,null,2)}</pre><span>SHA-256 {doc.hash}</span>
    <span>{doc.author} · {doc.approval?'Aprovação #'+doc.approval:'Em revisão'}</span></details>
}
// A sessão vem de quem abriu a entrada. Na simulação, o seletor de pessoas de exemplo fica aqui.
export default function Catalog({session,enter:setSession,simulation=false,profiles=[]}){
  const [description,describe]=useState('')
  React.useEffect(()=>{loadPortalTheme(post,session)},[session])
  const [project,setProject]=useState('')
  const [page,setPage]=useState('Visão geral')
  const [data,setData]=useState(null)
  const [tab,setTab]=useState('Atividades')
  const [message,setMessage]=useState('')
  const [busy,setBusy]=useState(false)
  const [search,setSearch]=useState(null)
  // Páginas, módulos e botões que o perfil abre. Relido ao trocar de página: a mudança do administrador vale na hora.
  const [rights,setRights]=useState(null)
  const refresh=()=>session?.extras?post('profiles/meu',{},session.csrf).then(r=>{setRights(r);return r}).catch(e=>setMessage(e.message)):setRights({paginas:null,modulos:null})
  const [pair,setPair]=useState([null,null])
  const call=(op,args={},s=session)=>post('catalog/'+s.project,{op,...args},s.csrf)
  // Outra pessoa ou outra fábrica: a tela recomeça. Entrar de novo como a mesma mantém o que estava aberto.
  const who=session&&session.person+'@'+session.project
  React.useEffect(()=>{
    setPage('Visão geral');setData(null);setSearch(null);setPair([null,null]);setTab('Atividades')
    setRights(null)
    if(session)Promise.resolve(refresh()).then(r=>{
      if(r?.paginas?.length&&!r.paginas.includes('Visão geral'))setPage(r.paginas[0])
      if(session.editorial&&(!r?.paginas||r.paginas.includes('Conhecimento')))call('state').then(setData).catch(e=>setMessage(e.message))
    })
  },[who])
  async function act(op,args={}){
    setBusy(true);setMessage('')
    try{
      if(op==='login'){
        setSession(null)
        setSession(await post('session/'+args.split('@')[0],args.includes('@')?{project:args.split('@')[1]}:{}))
        return
      }else{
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
      }
      if(!session.editorial)return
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
  // A primeira fábrica da pessoa é a entrada padrão; nas demais a chave da fábrica acompanha o valor.
  const entry=p=>profiles.find(x=>x.person===p.person)===p?p.person:p.person+'@'+p.project
  const mine=session&&profiles.find(p=>p.person===session.person&&p.project===session.project)
  const chosen=mine?entry(mine):''
  const list=data?.activities||[]
  const alerts=data?.events.filter(e=>e.kind==='alert'&&e.data.owner===session.person)||[]
  return <div className="catalog">
    {simulation&&<div className="profiles"><label>SIMULAÇÃO · PERFIL LOCAL
      <select disabled={busy} value={chosen} onChange={e=>{describe(e.target.selectedOptions[0].text);act('login',e.target.value)}}>
        <option disabled value="">Selecionar perfil</option>
        {profiles.filter(p=>!project||p.project===project).map(p=><option key={entry(p)} value={entry(p)}>{[p.name,p.factory,p.job].join(' · ')}</option>)}
      </select>
    {session&&description.startsWith(session.name+" ·")&&<span className="chosen-profile">{description}</span>}
    </label>
    <label>Projeto<select disabled={busy} value={project||session?.project||''} onChange={e=>{
      setProject(e.target.value);setSession(null);setData(null);setMessage('Selecione um perfil do projeto.')
    }}><option value="">Todos os projetos</option>{[...new Map(profiles.map(p=>[p.project,p.factory]))].map(([k,name])=><option key={k} value={k}>{name}</option>)}</select></label></div>}
    <div role="status">{message}</div>
    {session&&!rights&&<p role="status">Carregando…</p>}
    {session&&rights&&rights.paginas&&!rights.paginas.length&&<section><h2>Seu acesso ainda não abre nenhuma página</h2><p>Falta um perfil nesta fábrica. Quem pode conceder: {rights.quem}.</p><button onClick={refresh}>Conferir de novo</button></section>}
    {session&&rights&&!(rights.paginas&&!rights.paginas.length)&&<Queue key={who} session={session} post={post} rights={rights} page={page} setPage={p=>{setPage(p);refresh()}} alerts={alerts.length}/>}
    {page==='Conhecimento'&&!data&&!busy&&<p>Catálogo restrito aos perfis de autoria e revisão do conhecimento.</p>}
    {page==='Conhecimento'&&data&&<fieldset disabled={busy}>
      <h2>{session.factory} / {session.module}</h2>
      {alerts.length>0&&<details className="notice"><summary>{alerts.length} alerta(s) de atualização crítica</summary>
        {alerts.map(e=><p key={e.id}>Atividade #{e.data.activity} · Documento #{e.data.document} · {e.data.message}</p>)}</details>}
      <nav>{['Atividades','DNA','Busca','Histórico','Memórias','Biblioteca editorial'].filter(t=>session.extras||!['Memórias','Biblioteca editorial'].includes(t)).map(t=><button key={t} aria-pressed={tab===t} onClick={()=>setTab(t)}>{t}</button>)}</nav>
      {tab==='Biblioteca editorial'&&<Admin key="editorial" {...{post,session}} initial="Biblioteca editorial"/>}
      {tab==='Memórias'&&<Admin {...{post,session}} initial="Memórias"/>}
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
