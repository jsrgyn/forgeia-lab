// Texto ainda não salvo, guardado só neste navegador e separado por pessoa. Serve para recuperar depois de uma queda.
let quem=''
export const deQuem=v=>{quem=v||''}
export const dono=()=>quem
const nome=k=>`forgeia.texto:${quem}:${k}`
export function lerRascunho(k){try{return JSON.parse(localStorage.getItem(nome(k)))}catch{return null}}
export function guardarRascunho(k,texto){try{localStorage.setItem(nome(k),JSON.stringify({texto,at:Date.now()}))}catch{}}
export function tirarRascunho(k){try{localStorage.removeItem(nome(k))}catch{}}
