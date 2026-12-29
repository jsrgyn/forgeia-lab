// Formulários simples dos módulos, com as peças do padrão por dentro: rótulo acima, erro no campo e confirmação própria.
import React,{createContext,useContext,useId,useRef,useState} from 'react'
import {AreaTexto,Botao,Caixa,Selecao} from './componentes/base.jsx'
import {Permission,allowed} from './permissao.js'
import {Campo} from './Pecas.jsx'
import {nomeado} from './nomes.js'
import {confirmar} from './Dialogo.jsx'
import {CampoTexto,textoSalvo} from './Escrever.jsx'
import {soltos,umClique,useEtapas} from './Etapas.jsx'

const Erros=createContext({})
// A mensagem sai da regra do próprio controle, em linguagem comum.
export function recado(e){
  if(e.dataset.falta)return e.dataset.falta==='true'?'Escolha uma opção':e.dataset.falta
  const v=e.validity
  return v.valid?'':v.valueMissing?(e.tagName==='SELECT'?'Escolha uma opção':e.type==='checkbox'?'É preciso marcar para continuar':e.type==='file'?'Escolha um arquivo':'Preencha este campo'):v.typeMismatch||v.badInput?'O valor não está no formato pedido':v.rangeUnderflow||v.rangeOverflow?`Use um valor ${e.min!==''?'de '+e.min:''}${e.max!==''?' até '+e.max:''}`.trim():v.tooShort?`Escreva pelo menos ${e.minLength} caracteres`:v.stepMismatch?'Use um número inteiro':'O valor não está no formato pedido'
}
// Confere o formulário inteiro, devolve os erros por nome e leva o foco ao primeiro.
export function conferir(form){
  const ruins=[...form.elements].filter(e=>e.name&&(e.willValidate&&!e.checkValidity()||e.dataset.falta))
  if(ruins[0]){ruins[0].closest('details:not([open])')?.setAttribute('open','');(ruins[0].type==='hidden'?ruins[0].parentElement.querySelector('[contenteditable=true],input:not([type=hidden])'):ruins[0]).focus()}
  return Object.fromEntries(ruins.map(e=>[e.name,recado(e)]))
}
export function Entregue({erros,children}){return <Erros.Provider value={erros}>{children}</Erros.Provider>}
export function Controle({label,name,obrigatorio,ajuda,children}){const erro=useContext(Erros)[name];return <Campo rotulo={label} ajuda={ajuda} erro={erro} obrigatorio={obrigatorio}>{children}</Campo>}

export function Field({label,name,options,optional=false,value='',type='text',ajuda,vazio='Selecione',mudar,aVista:_,...resto}){
  if(type==='markdown')return <Texto {...{label,name,ajuda,optional,value,mudar}} {...resto}/>
  // Uma opção só não é escolha: ela já vem marcada.
  if(options?.length===1&&!optional&&!value)value=options[0].id??options[0]
  const comum={name,defaultValue:value,required:!optional,...(mudar?{onChange:e=>mudar(e.target.value)}:{}),...resto}
  return <Controle {...{label,name,ajuda}} obrigatorio={!optional}>{liga=>options?options.length?<Selecao {...liga} {...comum}>
    {(optional||!value||!options.some(o=>(o.id??o)===value))&&<option value="">{optional&&vazio==='Selecione'?'Nenhum':vazio}</option>}{options.map(o=>typeof o==='string'?<option key={o} value={o}>{nomeado(o)}</option>:<option key={o.id} value={o.id}>{nomeado(o.name)}</option>)}
  </Selecao>:<Selecao {...liga} name={name} required={!optional} defaultValue=""><option value="">Ainda não há opções</option></Selecao>:type==='longo'?<AreaTexto {...liga} rows={4} {...comum}/>:<Caixa {...liga} {...comum} type={type}/>}</Controle>
}
function Texto({label,name,ajuda,optional,value,...resto}){
  const erro=useContext(Erros)[name],id=useId()
  return <div className="campo" data-largo="true"><div className="rotulo"><span className="nome">{label}</span>{!optional&&<span aria-hidden="true">obrigatório</span>}</div><CampoTexto {...resto} {...{name,value,id}} rotulo={label} required={!optional} invalido={!!erro} descrito={erro?id+'-erro':undefined}/>{ajuda&&<p className="ajuda">{ajuda}</p>}{erro&&<p id={id+'-erro'} className="erro">{erro}</p>}</div>
}
// Uma marca sozinha e um grupo de marcas. O grupo sai do formulário como lista.
export const Marca=({label,name,value,ajuda,obrigatorio,...resto})=><div className="campo marcar"><label><Caixa type="checkbox" name={name} defaultChecked={!!value} required={obrigatorio} {...resto}/> {label}</label>{ajuda&&<p className="ajuda">{ajuda}</p>}</div>
export const Marcas=({label,name,options,value=[],ajuda})=><fieldset className="varios"><legend>{label}</legend>{ajuda&&<p className="ajuda">{ajuda}</p>}{options.length?<div className="marcas">{options.map(o=>{const id=o.id??o;return <label key={id}><Caixa type="checkbox" name={name} value={id} defaultChecked={value.includes(id)}/> {nomeado(o.name??o)}</label>})}</div>:<p className="ajuda">Ainda não há opções cadastradas.</p>}</fieldset>
/* prepara(campos, dados) monta o pedido; depois(resposta, form) segue com a tela; fazer troca o envio padrão. */
export function Form({op,send,children,title,extra={},confirm=false,prepara,depois,fazer,nome,limpa=false}){
  const trava=useRef(false),[erros,setErros]=useState({}),[falha,fail]=useState(''),pode=allowed(useContext(Permission),op)
  const et=useEtapas({itens:soltos(children),opcional:x=>!!x.props?.optional&&!!x.props.name&&!x.props.mudar&&!x.props.aVista,chave:[location.pathname,nome||title,op,JSON.stringify(extra)].join('|')})
  // Sem permissão de gravar, o formulário nem aparece: a API recusaria do mesmo jeito.
  if(op&&!pode)return null
  const faltam=Object.entries(erros)
  return <form className="decision" aria-label={nome||title} noValidate onClickCapture={umClique} onInput={e=>et.anota(e.currentTarget)} onSubmit={async e=>{
    e.preventDefault();const form=e.currentTarget;fail('')
    if(trava.current||et.avanca(form,setErros))return
    const ruins=conferir(form);setErros(ruins);if(Object.keys(ruins).length)return et.aponta(ruins)
    const dados=new FormData(form),fields=Object.fromEntries([...dados].filter(([,v])=>v!==''))
    trava.current=true
    try{
      let args;try{args={...extra,...(prepara?await prepara(fields,dados):fields)}}catch(x){fail(x instanceof SyntaxError?'O texto não está no formato JSON. Confira aspas, vírgulas e chaves.':x.message);return}
      if(confirm&&!await confirmar({titulo:title+'?',texto:typeof confirm==='string'?confirm:'A mudança vale assim que você confirmar e fica registrada no histórico.',botao:title}))return
      const r=fazer?await fazer(args):await send(op,args)
      if(r){textoSalvo(form);et.pronto()}
      if(r&&limpa)form.reset()
      if(r)await depois?.(r,form)
    }finally{trava.current=false}
  }}><Entregue erros={erros}>{et.corpo}</Entregue>{(falha||faltam.length>0)&&<p role="alert">{falha||(faltam.length===1?'Falta corrigir 1 campo.':`Falta corrigir ${faltam.length} campos.`)}</p>}<div className="acoes"><Botao>{et.ultimo?title:'Continuar'}</Botao>{et.voltar}</div></form>
}
