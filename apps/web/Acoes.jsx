import React,{useLayoutEffect,useState} from 'react'
import {createPortal} from 'react-dom'
// Leva os botões principais da tela para o cabeçalho fixo, que não rola com o conteúdo.
export function Acoes({children}){
  const [el,set]=useState(null)
  useLayoutEffect(()=>set(document.getElementById('acoes-tela')),[])
  return el?createPortal(children,el):null
}
