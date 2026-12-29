// O que cada pessoa escolheu para si: telas favoritas, abertas há pouco, grade ou lista. Fica neste navegador, separado por pessoa e fábrica.
import {useSyncExternalStore} from 'react'
import {dono} from './rascunhos.js'
const ouvintes=new Set(),lidos=new Map(),nome=k=>`forgeia.meu:${dono()}:${k}`
// O mesmo texto devolve o mesmo objeto; sem isso a tela se redesenharia sem parar.
export function meu(k,padrao){
  const n=nome(k);let cru=null;try{cru=localStorage.getItem(n)}catch{}
  const l=lidos.get(n);if(l&&l.cru===cru)return l.v??padrao
  let v=null;try{v=JSON.parse(cru)}catch{}
  lidos.set(n,{cru,v});return v??padrao
}
export function guardaMeu(k,v){try{localStorage.setItem(nome(k),JSON.stringify(v))}catch{}ouvintes.forEach(f=>f())}
export const useMeu=(k,padrao)=>[useSyncExternalStore(f=>{ouvintes.add(f);return ()=>ouvintes.delete(f)},()=>meu(k,padrao)),v=>guardaMeu(k,v)]
// Lista de identificadores, do mais novo ao mais antigo, sem repetir.
export const comNovo=(l,x,max)=>[x,...l.filter(y=>y!==x)].slice(0,max)
export const vira=(l,x,max=200)=>l.includes(x)?l.filter(y=>y!==x):[x,...l].slice(0,max)
