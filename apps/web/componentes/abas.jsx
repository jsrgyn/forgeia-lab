// Abas de um registro. Aparência do tabs do TailGrids. As setas andam entre elas, e só a aberta entra na ordem do Tab.
import React,{useRef} from 'react'
import {cn} from './cn.js'
/* itens: [{chave,nome}]; `painel` é o id da área que muda. */
export function Abas({itens,atual,trocar,rotulo,painel,prefixo='aba-',className}){
  const caixa=useRef(null)
  async function tecla(e){
    const i=itens.findIndex(x=>x.chave===atual),n=itens.length,k={ArrowRight:(i+1)%n,ArrowLeft:(i+n-1)%n,Home:0,End:n-1}[e.key]
    if(k===undefined)return
    e.preventDefault();await trocar(itens[k].chave);caixa.current?.querySelector('#'+CSS.escape(prefixo+itens[k].chave))?.focus()
  }
  return <div ref={caixa} role="tablist" aria-label={rotulo} data-slot="abas" className={cn('abas my-3 flex flex-wrap gap-1 border-0 border-b border-solid border-border p-0',className)} onKeyDown={tecla}>{itens.map(x=><button key={x.chave} type="button" id={prefixo+x.chave} role="tab" aria-selected={x.chave===atual} aria-controls={painel} tabIndex={x.chave===atual?0:-1} data-slot="aba" onClick={()=>trocar(x.chave)}
    className="-mb-px min-h-11 cursor-pointer rounded-t-md border-0 border-b-[3px] border-solid border-transparent bg-transparent px-3 py-2 text-base font-semibold text-muted-foreground hover:text-title aria-selected:border-primary aria-selected:text-link">{x.nome}</button>)}</div>
}
