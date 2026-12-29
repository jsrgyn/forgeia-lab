// Barra de progresso com nome e valor em texto. Adaptada do progress do TailGrids, com os papéis ARIA na própria barra.
import React from 'react'
import {cn} from './cn.js'
export function Progresso({valor=0,max=100,rotulo,texto,tom='destaque',className,...p}){
  const parte=max>0?Math.min(100,Math.max(0,valor/max*100)):0,diz=texto||Math.round(parte)+'%'
  return <div data-slot="progresso" className={cn('grid min-w-0 gap-1.5',className)} {...p}><div className="flex flex-wrap justify-between gap-x-3 text-sm"><span className="font-medium text-title">{rotulo}</span><span className="text-muted-foreground tabular-nums">{diz}</span></div>
    <div role="progressbar" aria-label={rotulo} aria-valuemin={0} aria-valuemax={max} aria-valuenow={Math.min(max,Math.max(0,valor))} aria-valuetext={diz} className="h-2 w-full overflow-hidden rounded-full bg-secondary inset-ring-1 inset-ring-input"><span className={cn('block h-full rounded-full transition-all',{destaque:'bg-primary',aviso:'bg-warning',erro:'bg-destructive',certo:'bg-success'}[tom])} style={{width:parte+'%'}}/></div></div>
}
