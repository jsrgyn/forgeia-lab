import React,{useEffect,useRef,useState} from 'react'

export default function Television({rows}){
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
      <button onClick={()=>mask(!masked)}>{masked?'Mostrar indicadores':'Ocultar indicadores'}</button>
      {document.fullscreenEnabled&&<button onClick={full}>Tela cheia</button>}
      <button onClick={()=>location.replace('/')}>Sair da TV</button>
    </nav>
    {masked?<p>Exibição pausada</p>:<div className="tv-grid">{rows.map(([key,name,ok])=>
      <article key={key}>{name}<em className={ok?'ok':''}>{ok?'Operacional':'Sem confirmação'}</em></article>)}</div>}
    <p role="status">{message}</p>
  </main>
}
