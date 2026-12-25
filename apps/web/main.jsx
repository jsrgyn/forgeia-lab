import Catalog from './Catalog.jsx'
import React,{useState,useEffect} from 'react'
import {createRoot} from 'react-dom/client'
import './style.css'
import './adaptive.css'
import './evo.css'
import Television from './Television.jsx'

function Panel(){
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
    <header><strong><b>◈</b> ForgeIA Lab</strong><a href="/?tv">Modo TV</a></header>
    <div id="workspace" tabIndex={-1}><Catalog/></div>
    <section aria-live="polite">
      <label>AMBIENTE DE DESENVOLVIMENTO</label>
      <h1>{!state?'Verificando serviços…':ok?'Tudo operacional':'Verifique os serviços'}</h1>
      {rows.map(([key,name,tech])=><article key={key}>
        <div>{name}<span>{tech}</span></div>
        <em className={state?.[key]==='ok'?'ok':''}>● &nbsp;{!state?'Verificando':state[key]==='ok'?'Operacional':state[key]==='pending'?'Aguardando':'Indisponível'}</em>
      </article>)}
    </section>
    <footer>Última verificação {time}<button disabled={busy} onClick={check}>{busy?'Verificando…':'↻  Verificar agora'}</button></footer>
  </main>
}
createRoot(document.getElementById('root')).render(<Panel/>)
