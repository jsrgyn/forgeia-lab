import React,{useLayoutEffect,useState} from 'react'
import {createPortal} from 'react-dom'
import {Botao} from './componentes/base.jsx'
import {MenuAcoes} from './componentes/menu.jsx'
// Leva as ações da tela para o cabeçalho fixo, que não rola com o conteúdo: uma principal à vista e as demais em um menu.
// principal: {nome,fazer}; outras: [{nome,fazer,motivo,perigo}]. Uma só ação fica sempre à vista.
export function Acoes({principal,outras=[],children}){
  const [el,set]=useState(null),mais=outras.filter(Boolean),so=mais.length===1&&!principal
  useLayoutEffect(()=>set(document.getElementById('acoes-tela')),[])
  if(!el)return null
  return createPortal(<>{children}{principal&&<Botao type="button" className="principal" onClick={principal.fazer}>{principal.nome}</Botao>}{so?<Botao type="button" disabled={!!mais[0].motivo} title={mais[0].motivo} onClick={mais[0].fazer}>{mais[0].nome}</Botao>:<MenuAcoes rotulo="Mais ações da tela" itens={mais}/>}</>,el)
}
