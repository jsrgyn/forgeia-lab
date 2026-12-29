// Tabela. Adaptada do table do TailGrids: a área que rola recebe foco e nome, para quem usa só o teclado.
import React from 'react'
import {cn} from './cn.js'
export const Rolavel=({nome='Tabela',className,...p})=><div data-slot="tabela-area" tabIndex={0} role="region" aria-label={nome} className={cn('rolavel max-w-full overflow-x-auto rounded-lg border border-solid border-border bg-card',className)} {...p}/>
export const TabelaBase=({className,...p})=><table data-slot="tabela" className={cn('w-full border-separate border-spacing-0 text-left text-title',className)} {...p}/>
export const Cabeca=({className,...p})=><th data-slot="tabela-cabeca" scope="col" className={cn('border-0 border-b border-solid border-border bg-muted px-3 py-2.5 text-sm font-semibold text-title',className)} {...p}/>
export const Celula=({como:C='td',className,...p})=><C data-slot="tabela-celula" className={cn('border-0 border-b border-solid border-border px-3 py-2.5 align-top font-normal',className)} {...p}/>
