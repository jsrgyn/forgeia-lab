// Nome da pessoa no lugar do identificador que os módulos guardam. O mapa chega com cada leitura do módulo.
let mapa={},busca=null
export function guardarNomes(n){mapa=n||{};const k=Object.keys(mapa).filter(k=>mapa[k]!==k);busca=k.length?new RegExp('(?<![\\wÀ-ÿ])('+k.join('|')+')(?![\\wÀ-ÿ])','g'):null}
export const nomeado=t=>busca&&typeof t==='string'?t.replace(busca,k=>mapa[k]):t
export const quem=id=>mapa[id]||id||''
