// Formas cinzas enquanto a lista carrega. Adaptado do skeleton do TailGrids. Quem ouve a tela recebe só "Carregando".
import React from 'react'
import {cn} from './cn.js'
export const Esqueleto=({className,...p})=><span data-slot="esqueleto" className={cn('block h-3 animate-pulse rounded-full bg-secondary',className)} {...p}/>
export const EsqueletoLista=({linhas=4})=><div aria-hidden="true" className="grid gap-3">{Array.from({length:linhas},(_,i)=><div key={i} className="grid gap-2 rounded-lg border border-solid border-border bg-card p-4"><Esqueleto className={i%2?'w-2/5':'w-1/2'}/><Esqueleto className={i%2?'w-3/4':'w-2/3'}/></div>)}</div>
