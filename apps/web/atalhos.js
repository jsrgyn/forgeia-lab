// Atalhos de uma tecla. Não valem enquanto a pessoa escreve, com janela aberta ou quando ela os desliga.
import {useEffect} from 'react'
import {meu} from './pessoal.js'
export const ATALHOS=[['/','Buscar uma tela'],['N','Criar: usa o botão principal do cabeçalho'],['G','Alternar entre grade e lista'],['Esc','Fechar o registro aberto'],['?','Mostrar esta lista']]
export function useAtalhos({mostrar}){
  useEffect(()=>{
    const f=e=>{
      if(e.defaultPrevented||e.ctrlKey||e.metaKey||e.altKey||e.isComposing||document.querySelector('dialog[open],[role=menu]'))return
      if(e.target.closest?.('input,textarea,select,[contenteditable=true],[role=combobox]'))return
      if(e.key==='Escape'){const b=document.querySelector('.registro>.registro-topo [data-fecha]');if(b){e.preventDefault();b.click()}return}
      if(meu('atalhos',true)===false)return
      const faz={'/':()=>document.getElementById('busca-telas'),n:()=>document.querySelector('#acoes-tela .principal:not(:disabled)'),g:()=>document.querySelector('[data-modo-lista]'),'?':mostrar}[e.key.toLowerCase()]
      if(!faz)return
      const alvo=faz();e.preventDefault();if(alvo)e.key==='/'?alvo.focus():alvo.click()
    }
    addEventListener('keydown',f);return ()=>removeEventListener('keydown',f)
  },[])
}
