// Botão que abre um menu de ações. itens: [{nome,fazer|para,perigo,motivo}]; `motivo` diz por que a ação está parada.
import React,{Suspense,lazy,useEffect,useRef,useState} from 'react'
import {Ellipsis} from 'lucide-react'
import {Botao} from './base.jsx'
const traz=()=>import('./menuaberto.jsx'),Aberto=lazy(traz)
export function MenuAcoes({rotulo='Mais ações',itens,children,...p}){
  const gatilho=useRef(null),[on,abrir]=useState(null),antes=useRef(null)
  // Só depois de o menu sair da tela, e só se a ação escolhida não levou o foco para outro lugar.
  useEffect(()=>{if(antes.current&&!on&&document.activeElement===document.body)gatilho.current?.focus({preventScroll:true});antes.current=on},[on])
  if(!itens.length)return null
  return <><Botao ref={gatilho} type="button" aria-haspopup="menu" aria-expanded={!!on} aria-label={children?undefined:rotulo} tamanho={children?'normal':'icone'} onPointerEnter={traz} onFocus={traz} onClick={()=>abrir(on?null:'first')} onKeyDown={e=>{if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();abrir(e.key==='ArrowDown'?'first':'last')}}} {...p}>{children||<Ellipsis aria-hidden="true" size={20}/>}</Botao>
    {on&&<Suspense fallback={null}><Aberto {...{gatilho,itens,rotulo}} foco={on} fechar={()=>abrir(null)}/></Suspense>}</>
}
