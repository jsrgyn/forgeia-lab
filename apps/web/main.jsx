import Catalog from './Catalog.jsx'
import React,{useState,useEffect} from 'react'
import {createRoot} from 'react-dom/client'
import './style.css'
import './adaptive.css'
import './evo.css'
import Television from './Television.jsx'
import {post} from './api.js'
import {Card,FirstAccess,Login,Welcome,Failure} from './Acesso.jsx'

function Panel({access}){
  const [state,setState]=useState(null)
  const [time,setTime]=useState('')
  const [busy,setBusy]=useState(false)
  async function check(){
    setBusy(true)
    try { setState(await (await fetch('/api/health',{signal:AbortSignal.timeout(6500)})).json()) }
    catch { setState({}) }
    finally { setTime(new Date().toLocaleTimeString('pt-BR',{timeZone:'America/Sao_Paulo'})); setBusy(false) }
  }
  useEffect(()=>{check();const id=setInterval(check,15000);return ()=>clearInterval(id)},[])
  const rows=[['api','API','FastAPI'],['database','Banco de dados','PostgreSQL'],['worker','Worker','Python']]
  const ok=rows.every(([k])=>state?.[k]==='ok')
  if(location.search==='?tv')return <Television rows={rows.map(([k,name])=>[k,name,state?.[k]==='ok'])}/>
  return <main>
    <a className="skip" href="#workspace">Ir para o painel</a>
    <header><strong><b>◈</b> ForgeIA Lab</strong><span className="topo">{!access.simulation&&access.session&&<><span>{access.session.name}</span><button onClick={access.leave}>Sair</button></>}<a href="/?tv">Modo TV</a></span></header>
    <div id="workspace" tabIndex={-1}><Catalog {...access}/></div>
    <section aria-live="polite">
      <label>SITUAÇÃO DOS SERVIÇOS</label>
      <h1>{!state?'Verificando serviços…':ok?'Tudo operacional':'Verifique os serviços'}</h1>
      {rows.map(([key,name,tech])=><article key={key}>
        <div>{name}<span>{tech}</span></div>
        <em className={state?.[key]==='ok'?'ok':''}>● &nbsp;{!state?'Verificando':state[key]==='ok'?'Operacional':state[key]==='pending'?'Aguardando':'Indisponível'}</em>
      </article>)}
    </section>
    <footer>Última verificação {time}<button disabled={busy} onClick={check}>{busy?'Verificando…':'↻  Verificar agora'}</button></footer>
  </main>
}
// Decide a primeira tela: primeiro acesso, entrada, criação da fábrica ou o painel.
function Gate(){
  const [mode,setMode]=useState(null)
  const [failed,fail]=useState('')
  const [session,enter]=useState(null)
  const [path,setPath]=useState(location.pathname)
  function go(to){if(location.pathname!==to)history.replaceState(null,'',to);setPath(to)}
  function load(){fail('');post('session/mode').then(setMode).catch(e=>fail(e.message))}
  useEffect(load,[])
  const tv=location.search==='?tv'
  const wanted=!mode||tv?path:mode.simulation||session?'/':mode.first?'/primeiro-acesso':'/entrar'
  useEffect(()=>{if(wanted!==path)go(wanted)},[wanted,path])
  if(tv)return <Panel access={{}}/>
  if(!mode)return <Card title={failed?'A plataforma não respondeu':'Abrindo…'} tag="Acesso"><Failure text={failed}/>{failed&&<button onClick={load}>Tentar de novo</button>}</Card>
  async function leave(){try{await post('account/sair',{},session.csrf)}catch{}enter(null)}
  function begin(s){setMode({...mode,first:false});enter(s)}
  if(wanted==='/primeiro-acesso')return <FirstAccess enter={begin}/>
  if(wanted==='/entrar')return <Login enter={begin}/>
  if(session&&!session.project)return <Welcome {...{session,enter,leave}}/>
  return <Panel access={{session,enter,leave,simulation:mode.simulation,profiles:mode.profiles}}/>
}
createRoot(document.getElementById('root')).render(<Gate/>)
