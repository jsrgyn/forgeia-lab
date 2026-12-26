import './conteudo.css'
import {idle,lost} from './api.js'
import Office from './Office.jsx'
import React,{useEffect,useRef,useState} from 'react'
import {post} from './api.js'
import {Acoes} from './Acoes.jsx'
import {Campo,Estado} from './Pecas.jsx'
import {Colecao,Tela,baixar} from './Colecao.jsx'
export default function Live({session,office=false}){
 const [sector,filter]=useState('')
 const [online,toggle]=useState(true)
 const [rows,show]=useState([])
 const [stats,update]=useState()
 const [alerts,warn]=useState([])
 const [error,fail]=useState('')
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
 const seg=v=>v==null?'sem dado':v<0?'0 s':Number(v).toLocaleString('pt-BR',{maximumFractionDigits:1})+' s'
 return <div className="conteudo">
  <Acoes><button type="button" onClick={()=>toggle(!online)}>{online?'Desconectar':'Reconectar'}</button></Acoes>
  {office?<Office {...{rows,session,post}} online={online&&!hidden&&!error}/>:<Tela.Provider value={{data:{},session}}>
  <p>O que acontece na fábrica agora, com os últimos 30 dias. A tela se atualiza sozinha{online?'':', mas você a desconectou'}.</p>
  <Campo rotulo="Setor observado">{l=><select {...l} disabled={!online} value={sector} onChange={e=>{cursor.current=0;show([]);update(null);warn([]);filter(e.target.value)}}><option value="">Todos</option>{['Administração','Produto','Engenharia','Operações','Autoria','QA','Qualidade','Suporte'].map(x=><option key={x}>{x}</option>)}</select>}</Campo>
  {error&&<Estado tipo="erro" texto={error}/>}
  {!stats?!error&&<Estado tipo="carregando"/>:<div className="cards" role="group" aria-label="Números de agora">{[['Na fila',stats.queue],['Maior espera',seg(stats.waiting)],['Espera comum',seg(stats.p50),'metade espera menos que isso'],['Espera longa',seg(stats.p95),'só 5 em 100 esperam mais'],['Falhas',stats.failures],['Tentativas',stats.attempts],['Demandas devolvidas',stats.rework],['Decisões de pessoas',stats.human]].map(([n,v,s])=><p key={n} className="numero">{n}<strong>{v}</strong>{s&&<span>{s}</span>}</p>)}</div>}
  {alerts.length>0&&<section role="alert"><h3>Falhas recentes</h3><ul>{alerts.map(a=><li key={a.seq}>{a.sector} · {a.code}</li>)}</ul></section>}
  <Colecao de="eventos" itens={[...rows].reverse()} chave="seq" so tamanho={25} nome={['evento','eventos']} titulo="Eventos" filtros={{sector:'Setor',kind:'Tipo'}} vazio={['Sem eventos','Quando algo acontecer em uma demanda, aparece aqui.']} desenha={l=><ol className="ligados">{l.map(r=><li key={r.seq} data-seq={r.seq}><span>{new Date(r.utc).toLocaleString('pt-BR')} · {r.sector} · <strong>{r.code}</strong> v{r.version} · {r.kind}</span><span>{r.agent}</span></li>)}</ol>}/>
  <button type="button" disabled={!rows.length} onClick={()=>baixar(JSON.stringify(rows),'historico.json',false,'application/json')}>Exportar eventos exibidos</button></Tela.Provider>}
 </div>
}
