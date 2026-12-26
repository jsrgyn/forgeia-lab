import React,{useContext} from 'react'
import {Permission,allowed} from './permissao.js'

export function Field({label,name,options,optional=false,value='',type='text'}){
  return <label>{label}{options?<select name={name} defaultValue={value} required={!optional}>
    <option value="">Selecione</option>{options.map(o=>typeof o==='string'?<option key={o}>{o}</option>:<option key={o.id} value={o.id}>{o.name}</option>)}
  </select>:<input name={name} defaultValue={value} required={!optional} type={type}/>}</label>
}
export function Form({op,send,children,title,extra={},confirm=false}){
  // Sem permissão de gravar, o formulário nem aparece: a API recusaria do mesmo jeito.
  if(!allowed(useContext(Permission),op))return null
  return <form className="decision" onSubmit={e=>{
    e.preventDefault()
    if(confirm&&!window.confirm(title+' · Confirmar no laboratório?'))return
    const fields=Object.fromEntries([...new FormData(e.currentTarget)].filter(([,v])=>v!==''))
    send(op,{...extra,...fields})
  }}>{children}<button>{title}</button></form>
}
