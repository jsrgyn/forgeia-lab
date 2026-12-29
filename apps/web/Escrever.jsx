// Porta do editor: carrega a parte pesada só quando a tela mostra um campo de texto formatado.
import React,{Suspense,lazy,useEffect,useRef,useState} from 'react'
import {Caixa} from './componentes/base.jsx'
const Escrita=lazy(()=>import('./Escrita.jsx'))
export default function Escrever(p){return <Suspense fallback={<p role="status" className="ajuda">Carregando o editor…</p>}><Escrita {...p}/></Suspense>}
/** Para formulários simples: guarda o texto e o entrega no envio com o nome do campo. */
export function CampoTexto({name,value='',required,maxLength,minLength,mudar,...p}){
  const [v,set]=useState(value),campo=useRef(null)
  useEffect(()=>{const f=campo.current.form,volta=()=>set(value);f?.addEventListener('reset',volta);return ()=>f?.removeEventListener('reset',volta)},[value])
  const falta=required&&!v.trim()?'Preencha este campo':minLength&&v.trim()&&v.trim().length<minLength?`Escreva pelo menos ${minLength} caracteres`:maxLength&&v.length>maxLength?`Use até ${maxLength} caracteres`:''
  return <><Caixa type="hidden" ref={campo} name={name} value={v} data-falta={falta||undefined}/><Escrever {...p} valor={v} inicial={value} max={maxLength} mudar={x=>{set(x);mudar?.(x)}}/></>
}
/** Avisa os editores do formulário de que o texto foi guardado: o rascunho do navegador pode sair. */
export const textoSalvo=form=>form?.dispatchEvent(new CustomEvent('texto-salvo'))
