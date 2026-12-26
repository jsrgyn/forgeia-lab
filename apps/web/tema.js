// Aparência escolhida neste navegador. "Como no sistema" segue o claro ou escuro do computador.
export const TEMAS={sistema:'Como no sistema',claro:'Claro',escuro:'Escuro'}
const chave='forgeia.aparencia',sistema=matchMedia('(prefers-color-scheme:light)')
export const tema=()=>{try{const v=localStorage.getItem(chave);return v in TEMAS?v:'sistema'}catch{return 'sistema'}}
export function aplicar(){const t=tema();document.documentElement.dataset.modo=t==='sistema'?(sistema.matches?'claro':'escuro'):t}
export function mudarTema(v){try{localStorage.setItem(chave,v)}catch{}aplicar()}
sistema.addEventListener('change',aplicar);aplicar()
