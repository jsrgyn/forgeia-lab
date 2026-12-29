// Cartão. Adaptado do card do TailGrids: sem largura mínima fixa, para caber em qualquer coluna.
import React from 'react'
import {cn} from './cn.js'
export const cartao='min-w-0 rounded-xl border border-solid border-border bg-card p-4 text-title shadow-sm'
export const Cartao=({como:C='div',className,...p})=><C data-slot="cartao" className={cn(cartao,className)} {...p}/>
export const CartaoTitulo=({como:C='h3',className,...p})=><C data-slot="cartao-titulo" className={cn('m-0 text-lg leading-snug font-semibold text-title',className)} {...p}/>
export const CartaoTexto=({className,...p})=><p data-slot="cartao-texto" className={cn('mt-1 mb-0 text-base text-muted-foreground',className)} {...p}/>
