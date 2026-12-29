// Aviso com ícone, título e texto. Adaptado do alert do TailGrids: só interrompe quem ouve a tela quando `urgente`.
import React from 'react'
import {CircleCheck,Info,OctagonAlert,TriangleAlert} from 'lucide-react'
import {cn} from './cn.js'
const TOM={info:[Info,'border-primary bg-primary-soft','text-link'],certo:[CircleCheck,'border-success bg-success-soft','text-success'],aviso:[TriangleAlert,'border-warning bg-warning-soft','text-warning'],erro:[OctagonAlert,'border-destructive bg-destructive-soft','text-destructive']}
export function Aviso({tom='info',titulo,urgente,className,children,...p}){
  const [Icone,caixa,cor]=TOM[tom]
  return <div data-slot="aviso" data-tom={tom} role={urgente?'alert':'note'} className={cn('flex w-full min-w-0 items-start gap-3 rounded-lg border border-solid px-4 py-3 text-title',caixa,className)} {...p}>
    <Icone aria-hidden="true" className={cn('mt-0.5 size-5 shrink-0',cor)}/><div className="min-w-0 flex-1">{titulo&&<strong className="block">{titulo}</strong>}{children}</div></div>
}
