import Catalog from './Catalog.jsx'
import React,{useState,useEffect,useRef} from 'react'
import {createRoot} from 'react-dom/client'
import './style.css'
import './adaptive.css'
import './evo.css'
import Television from './Television.jsx'
import {post,onExpired} from './api.js'
import {Card,FirstAccess,Login,Recover,MustChange,Again,Welcome,Failure} from './Acesso.jsx'
import Account from './Conta.jsx'
import Profiles from './Perfis.jsx'
import Users from './Usuarios.jsx'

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
    <header><strong><b>◈</b> ForgeIA Lab</strong><span className="topo">{access.session&&<>
      {!access.simulation&&(access.session.factories.length>1?<select aria-label="Fábrica" value={access.session.project} onChange={e=>access.change(e.target.value)}>{access.session.factories.map(f=><option key={f.project} value={f.project}>{f.name}</option>)}</select>:<span>{access.session.factory}</span>)}
      {access.error&&<span role="alert">{access.error}</span>}
      {access.session.admin&&<><button onClick={()=>access.go('/usuarios')}>Usuários</button><button onClick={()=>access.go('/perfis')}>Perfis</button></>}
      <button onClick={()=>access.go('/minha-conta')}>{access.simulation?'Minha conta':access.session.name}</button><button onClick={access.leave}>Sair</button></>}<a href="/?tv">Modo TV</a></span></header>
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
// Só estes endereços valem como destino depois de entrar. Qualquer outro volta ao início.
const INSIDE=['/','/minha-conta','/perfis','/usuarios']
const back=()=>{const v=new URLSearchParams(location.search).get('volta');return INSIDE.includes(v)?v:'/'}
// Decide a tela: primeiro acesso, entrada, senha provisória, criação da fábrica, conta ou o painel.
function Gate(){
  const [mode,setMode]=useState(null)
  const [failed,fail]=useState('')
  const [error,setError]=useState('')
  const [session,setSession]=useState(null)
  const [gone,setGone]=useState(false)
  const [path,setPath]=useState(location.pathname)
  const current=useRef(null);current.current=session
  function go(to,push=true){if(location.pathname+location.search!==to)history[push?'pushState':'replaceState'](null,'',to);setPath(to.split('?')[0])}
  // Retoma a sessão do cookie antes de desenhar: recarregar a página não derruba ninguém.
  function load(){fail('');Promise.all([post('session/mode'),post('account/eu')]).then(([m,s])=>{setSession(s.session);setMode(m)}).catch(e=>fail(e.message))}
  const tv=location.search==='?tv'
  useEffect(()=>{if(!tv)load();const pop=()=>setPath(location.pathname);addEventListener('popstate',pop);return ()=>removeEventListener('popstate',pop)},[])
  useEffect(()=>onExpired(csrf=>{if(current.current?.csrf===csrf)setGone(true)}),[])
  const open=session&&!session.must&&session.project
  const outside=['/primeiro-acesso','/entrar','/recuperar'].includes(path)
  let wanted=path
  if(mode&&!tv){
    if(session)wanted=session.must||!session.project?path:outside?back():INSIDE.includes(path)?path:'/'
    else if(mode.first)wanted='/primeiro-acesso'
    else if(!mode.simulation&&path==='/recuperar')wanted=path
    else wanted='/entrar'
  }
  useEffect(()=>{
    if(wanted===path)return
    go(wanted==='/entrar'&&INSIDE.includes(path)&&path!=='/'?'/entrar?volta='+encodeURIComponent(path):wanted,false)
  },[wanted,path])
  if(tv)return <Panel access={{}}/>
  if(!mode)return <Card title={failed?'A plataforma não respondeu':'Abrindo…'} tag="Acesso"><Failure text={failed}/>{failed&&<button onClick={load}>Tentar de novo</button>}</Card>
  async function leave(){try{await post('account/sair',{},session.csrf)}catch{}setGone(false);setSession(null)}
  function enter(s){
    setGone(false);setError('')
    if(s&&mode.first)setMode({...mode,first:false})
    setSession(s)
  }
  async function change(project){try{enter(await post('account/trocar',{fabrica:project},session.csrf))}catch(e){setError(e.message)}}
  const again=gone&&session&&<Again {...{session,enter}} simulation={mode.simulation}/>
  if(session?.must)return <MustChange {...{session,enter,leave}}/>
  if(session&&!session.project)return <>{again}<Welcome {...{session,enter,leave}}/></>
  if(!session&&wanted==='/primeiro-acesso')return <FirstAccess enter={enter}/>
  if(!session&&wanted==='/recuperar')return <Recover {...{enter,go}}/>
  if(!session&&!mode.simulation)return <Login {...{enter,go}}/>
  if(open&&wanted==='/minha-conta')return <>{again}<Account {...{session,enter,go}} simulation={mode.simulation}/></>
  if(open&&wanted==='/usuarios')return <>{again}{session.admin?<Users {...{session,go}}/>:<Card title="Usuários" tag="Administração"><p>Só o administrador cuida dos usuários. Seus dados e seu uso ficam em Minha conta.</p><button onClick={()=>go('/')}>Voltar para a plataforma</button></Card>}</>
  if(open&&wanted==='/perfis')return <>{again}{session.admin?<Profiles {...{session,go}}/>:<Card title="Perfis" tag="Administração"><p>Só o administrador cuida dos perfis. Peça a ele se precisar de outro acesso.</p><button onClick={()=>go('/')}>Voltar para a plataforma</button></Card>}</>
  return <>{again}<Panel access={{session,enter,leave,go,change,error,simulation:mode.simulation,profiles:mode.profiles}}/></>
}
createRoot(document.getElementById('root')).render(<Gate/>)
