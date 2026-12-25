import {idle,lost} from './api.js'
import Office from './Office.jsx'
import React,{useEffect,useRef,useState} from 'react'
export default function Live({session,post}){
 const [sector,filter]=useState('')
 const [online,toggle]=useState(true)
 const [rows,show]=useState([])
 const [stats,update]=useState()
 const [alerts,warn]=useState([])
 const [error,fail]=useState('')
 const [office,display]=useState(false)
 const [hidden,hide]=useState(document.hidden)
 useEffect(()=>{const change=()=>hide(document.hidden);document.addEventListener('visibilitychange',change);return ()=>document.removeEventListener('visibilitychange',change)},[])
 const cursor=useRef(0)
 useEffect(()=>{
  if(!online||hidden)return
  const signal=new AbortController()
  let timer
  async function poll(){
   try{
    const res=await fetch('/api/live/'+session.project,{method:'POST',signal:signal.signal,headers:{'Content-Type':'application/json','X-Lab':'1','X-CSRF':session.csrf,...idle()},body:JSON.stringify({cursor:cursor.current,sector,stream:true})})
    if(res.status===401)lost(session.csrf)
    if(!res.ok)throw Error('Sessão indisponível. Confira o acesso.')
    let buffer=''
    const decoder=new TextDecoder()
    for await(const chunk of res.body){
     buffer+=decoder.decode(chunk,{stream:true})
     const parts=buffer.split('\n\n')
     buffer=parts.pop()
     for(const part of parts){
      if(signal.signal.aborted)return
      const data=JSON.parse(part.split('data: ')[1])
      if(!sector&&!data.limited&&cursor.current&&data.rows.length&&data.rows[0].seq!==cursor.current+1){
       cursor.current=0;show([]);throw Error('Reconciliação de lacuna em andamento')
      }
      cursor.current=data.cursor
      show(old=>[...new Map([...old,...data.rows].map(r=>[r.seq,r])).values()])
      update(data.stats);warn(data.alerts);fail('')
     }
    }
   }catch(e){if(!signal.signal.aborted)fail(e.message)}
   finally{if(!signal.signal.aborted)timer=setTimeout(poll,700)}
  }
  poll()
  return ()=>{signal.abort();clearTimeout(timer)}
 },[online,sector,session,hidden])
 return <>
  <nav><button onClick={()=>display(false)}>Ao vivo</button><button onClick={()=>{cursor.current=0;show([]);filter('');display(true)}}>Fábrica ao vivo</button></nav>
  <button onClick={()=>toggle(!online)}>{online?'Desconectar':'Reconectar'}</button>
  {office?<Office {...{rows,session,post}} online={online&&!hidden&&!error}/>:<>
  <label>Setor observado<select disabled={!online} value={sector} onChange={e=>{cursor.current=0;show([]);update(null);warn([]);filter(e.target.value)}}>
   <option value="">Todos</option>{['Administração','Produto','Engenharia','Operações','Autoria','QA','Qualidade','Suporte'].map(x=><option key={x}>{x}</option>)}
  </select></label>
  {error&&<p role="alert">{error}</p>}
  {!stats?<p>Carregando…</p>:<p role="status">Fila {stats.queue} · Espera máxima {Math.max(0,stats.waiting).toFixed(1)} s · p50 {stats.p50??'—'} s · p95 {stats.p95??'—'} s · Falhas {stats.failures} · Tentativas {stats.attempts} · Devoluções distintas {stats.rework} · Decisões humanas {stats.human} · Tokens e custos indisponíveis</p>}
  {alerts.map(a=><p role="alert" key={a.seq}>{a.sector} · {a.code} · Falha</p>)}
  <a download="historico.json" href={'data:application/json;charset=utf-8,'+encodeURIComponent(JSON.stringify(rows))}>Exportar eventos exibidos</a>
  <p>Histórico de 30 dias · {rows.length} eventos</p>
  {!rows.length&&<p>Sem eventos.</p>}
  <ol>{rows.slice().reverse().map(r=><li key={r.seq} data-seq={r.seq}>#{r.seq} · {new Date(r.utc).toLocaleString('pt-BR')} · {r.sector} · {r.code} · {r.kind} · v{r.version} · {r.agent}</li>)}</ol></>}
 </>
}
