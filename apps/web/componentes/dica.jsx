// Dica curta ao passar o mouse ou ao receber foco. Esc fecha. Nunca guarda informação que só exista nela.
import React,{Suspense,cloneElement,lazy,useEffect,useId,useRef,useState} from 'react'
const Aberta=lazy(()=>import('./dicaaberta.jsx'))
export function Dica({texto,children}){
  const gatilho=useRef(null),id=useId(),[on,abrir]=useState(false),abre=()=>abrir(true),fecha=()=>abrir(false)
  useEffect(()=>{if(!on)return;const f=e=>{if(e.key==='Escape'){e.preventDefault();fecha()}};addEventListener('keydown',f,true);return ()=>removeEventListener('keydown',f,true)},[on])
  return <>{cloneElement(children,{ref:gatilho,'aria-description':texto,onPointerEnter:abre,onPointerLeave:fecha,onFocus:abre,onBlur:fecha})}{on&&<Suspense fallback={null}><Aberta {...{gatilho,texto,id}} fechar={fecha}/></Suspense>}</>
}
