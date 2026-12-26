// Formulários simples dos módulos, com as peças do padrão por dentro: rótulo acima, erro no campo e confirmação própria.
import React,{createContext,useContext,useRef,useState} from 'react'
import {Permission,allowed} from './permissao.js'
import {Campo} from './Pecas.jsx'
import {confirmar} from './Dialogo.jsx'

const Erros=createContext({})
// A mensagem sai da regra do próprio controle, em linguagem comum.
export function recado(e){
  const v=e.validity
  return v.valid?'':v.valueMissing?(e.tagName==='SELECT'?'Escolha uma opção':e.type==='checkbox'?'É preciso marcar para continuar':e.type==='file'?'Escolha um arquivo':'Preencha este campo'):v.typeMismatch||v.badInput?'O valor não está no formato pedido':v.rangeUnderflow||v.rangeOverflow?`Use um valor ${e.min!==''?'de '+e.min:''}${e.max!==''?' até '+e.max:''}`.trim():v.tooShort?`Escreva pelo menos ${e.minLength} caracteres`:v.stepMismatch?'Use um número inteiro':'O valor não está no formato pedido'
}
// Confere o formulário inteiro, devolve os erros por nome e leva o foco ao primeiro.
export function conferir(form){
  const ruins=[...form.elements].filter(e=>e.name&&e.willValidate&&!e.checkValidity())
  if(ruins[0]){ruins[0].closest('details:not([open])')?.setAttribute('open','');ruins[0].focus()}
  return Object.fromEntries(ruins.map(e=>[e.name,recado(e)]))
}
export function Entregue({erros,children}){return <Erros.Provider value={erros}>{children}</Erros.Provider>}
export function Controle({label,name,obrigatorio,ajuda,children}){const erro=useContext(Erros)[name];return <Campo rotulo={label} ajuda={ajuda} erro={erro} obrigatorio={obrigatorio}>{children}</Campo>}

export function Field({label,name,options,optional=false,value='',type='text',ajuda}){
  return <Controle {...{label,name,ajuda}} obrigatorio={!optional}>{liga=>options?options.length?<select {...liga} name={name} defaultValue={value} required={!optional}>
    <option value="">Selecione</option>{options.map(o=>typeof o==='string'?<option key={o}>{o}</option>:<option key={o.id} value={o.id}>{o.name}</option>)}
  </select>:<select {...liga} name={name} required={!optional} defaultValue=""><option value="">Ainda não há opções</option></select>:<input {...liga} name={name} defaultValue={value} required={!optional} type={type}/>}</Controle>
}
export function Form({op,send,children,title,extra={},confirm=false}){
  const trava=useRef(false),[erros,setErros]=useState({}),pode=allowed(useContext(Permission),op)
  // Sem permissão de gravar, o formulário nem aparece: a API recusaria do mesmo jeito.
  if(!pode)return null
  const soltos=Object.entries(erros)
  return <form className="decision" noValidate onSubmit={async e=>{
    e.preventDefault();const form=e.currentTarget
    if(trava.current)return
    const ruins=conferir(form);setErros(ruins);if(Object.keys(ruins).length)return
    const fields=Object.fromEntries([...new FormData(form)].filter(([,v])=>v!==''))
    trava.current=true
    try{if(confirm&&!await confirmar({titulo:title+'?',texto:typeof confirm==='string'?confirm:'A mudança vale assim que você confirmar e fica registrada no histórico.',botao:title}))return;await send(op,{...extra,...fields})}finally{trava.current=false}
  }}><Entregue erros={erros}>{children}</Entregue>{soltos.length>0&&<p role="alert">{soltos.length===1?'Falta corrigir 1 campo.':`Falta corrigir ${soltos.length} campos.`}</p>}<button>{title}</button></form>
}
