import React,{useEffect,useRef,useState} from 'react'
import {Botao} from './componentes/base.jsx'
import {post} from './api.js'
import './tv.css'
import {zone} from './metrics.mjs'

export default function Television(){
  const [ok,setOk]=useState(false)
  useEffect(()=>{
    const ver=()=>post('status/ver').then(r=>setOk(r.situacao==='operacional')).catch(()=>setOk(false))
    ver();const t=setInterval(ver,15000);return ()=>clearInterval(t)
  },[])
  const [summary,setSummary]=useState()
  const [clock,tick]=useState(new Date())
  useEffect(()=>{
    let active=true
    const update=async()=>{
      if(document.hidden)return
      try{
        const r=await fetch('/api/display/read',{method:'POST',headers:{'X-Lab':'1','Content-Type':'application/json'},body:'{}',signal:AbortSignal.timeout(5000)})
        const value=r.ok?await r.json():null
        if(active)setSummary(value)
      }catch{if(active)setSummary(null)}
    }
    update()
    const interval=setInterval(update,10000)
    const second=setInterval(()=>tick(new Date()),1000)
    return ()=>{active=false;clearInterval(interval);clearInterval(second)}
  },[])
  const menu=useRef(null)
  const [masked,mask]=useState(false)
  const [message,notify]=useState('')
  useEffect(()=>{
    menu.current.querySelector('button')?.focus()
    function hide(){if(document.hidden)mask(true)}
    document.addEventListener('visibilitychange',hide)
    return ()=>document.removeEventListener('visibilitychange',hide)
  },[])
  function move(e){
    const step={ArrowRight:1,ArrowDown:1,ArrowUp:-1,ArrowLeft:-1}[e.key]
    if(!step)return
    e.preventDefault()
    const buttons=[...menu.current.querySelectorAll('button')]
    buttons[(buttons.indexOf(document.activeElement)+step+buttons.length)%buttons.length].focus()
  }
  async function full(){
    try{
      if(document.fullscreenElement)await document.exitFullscreen()
      else await document.documentElement.requestFullscreen()
    }catch{notify('Tela cheia indisponível neste dispositivo.')}
  }
  return <main className="tv" onKeyDown={move}>
    <h1>ForgeIA · Serviços</h1>
    <nav ref={menu} aria-label="Exibição">
      <Botao onClick={()=>mask(!masked)}>{masked?'Mostrar indicadores':'Ocultar indicadores'}</Botao>
      {document.fullscreenEnabled&&<Botao onClick={full}>Tela cheia</Botao>}
      <Botao onClick={()=>location.replace('/')}>Sair da TV</Botao>
    </nav>
    {masked?<p>Exibição pausada</p>:<div className="tv-grid"><article>Plataforma<em className={ok?'ok':''}>{ok?'Operacional':'Sem confirmação'}</em></article></div>}
    {!masked&&<><time>{clock.toLocaleTimeString('pt-BR',{timeZone:zone})}</time>
      {summary?<section><h2>{summary.demo?'Demonstração':'Ao vivo'} · totais</h2>
        <div className="tv-grid"><article>Agentes {summary.agents}</article><article>Fila {summary.queue}</article><article>Gargalos {summary.blocked}</article></div>
      </section>:<p>Totais indisponíveis</p>}</>}
    <p role="status">{message}</p>
  </main>
}
