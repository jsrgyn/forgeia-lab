// Avatar por iniciais. Adaptado do TailGrids, sem a biblioteca de imagem: a plataforma não guarda foto.
import React from 'react'
import {cn} from './cn.js'
const LADO={curto:'size-8 text-xs',normal:'size-9 text-sm',grande:'size-12 text-base'}
export const iniciais=n=>{const p=String(n||'').trim().split(/\s+/).filter(x=>/^[\p{L}\d]/u.test(x));return ((p[0]?.[0]||'?')+(p.length>1?p.at(-1)[0]:'')).toUpperCase()}
export const Avatar=({nome,cor,tamanho='normal',className,...p})=><span data-slot="avatar" aria-hidden="true" data-cor={cor} className={cn('avatar inline-grid shrink-0 place-items-center rounded-full font-bold select-none',LADO[tamanho],className)} {...p}>{iniciais(nome)}</span>
