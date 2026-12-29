// Caminho da tela. Adaptado do breadcrumbs do TailGrids, com ligações de verdade. itens: [{nome,para}]
import React from 'react'
import {ChevronRight} from 'lucide-react'
import {cn} from './cn.js'
import Elo from '../Elo.jsx'
export const Caminho=({itens,className,rotulo='Você está em'})=><nav aria-label={rotulo} data-slot="caminho" className={cn('min-w-0',className)}><ol className="m-0 flex list-none flex-wrap items-center gap-x-1.5 p-0 text-sm text-muted-foreground">{itens.map((x,i)=><li key={i} className="inline-flex min-w-0 items-center gap-1.5">{i>0&&<ChevronRight aria-hidden="true" size={14} className="shrink-0"/>}{x.para?<Elo para={x.para} className="text-link">{x.nome}</Elo>:<span aria-current={i===itens.length-1?'location':undefined}>{x.nome}</span>}</li>)}</ol></nav>
