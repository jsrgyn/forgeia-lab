// Balão da dica, adaptado do tooltip do TailGrids. Baixado só quando a primeira dica aparece.
import React from 'react'
import {Tooltip,TooltipTrigger} from 'react-aria-components'
export default function DicaAberta({gatilho,texto,id,fechar}){
  return <TooltipTrigger isOpen onOpenChange={v=>{if(!v)fechar()}}><Tooltip id={id} triggerRef={gatilho} placement="top" offset={6} className="z-50 max-w-72 rounded-lg border border-solid border-input bg-popover px-3 py-2 text-sm text-title shadow-md">{texto}</Tooltip></TooltipTrigger>
}
