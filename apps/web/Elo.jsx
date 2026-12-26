import React from 'react'
import {ir} from './rotas.js'
// Ligação de verdade: abre em outra aba, copia o endereço e, no clique comum, não recarrega a página.
export default function Elo({para,children,...resto}){
  return <a href={para} {...resto} onClick={e=>{resto.onClick?.(e);if(e.defaultPrevented||e.button||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;e.preventDefault();ir(para)}}>{children}</a>
}
