// Árvore que abre e fecha. O TailGrids não tem esta peça; escrita aqui. nos: [{id,nome,sobre,filhos}]
import React,{useState} from 'react'
import {ChevronDown,ChevronRight} from 'lucide-react'
function Ramo({no,mostra,fechados,vira}){
  const tem=no.filhos?.length>0,on=!fechados.has(no.id),Seta=on?ChevronDown:ChevronRight
  return <li><div className="flex min-w-0 items-center gap-1 rounded-lg px-1 py-1">{tem?<button type="button" data-slot="ramo" aria-expanded={on} aria-label={(on?'Fechar ':'Abrir ')+no.nome} onClick={()=>vira(no.id)} className="grid size-8 shrink-0 cursor-pointer place-items-center rounded-md border-0 bg-transparent p-0 text-title hover:bg-secondary hover:text-secondary-foreground"><Seta aria-hidden="true" size={18}/></button>:<span className="w-8 shrink-0"/>}<div className="min-w-0 flex-1">{mostra?mostra(no):<><span>{no.nome}</span>{no.sobre&&<small className="block text-sm text-muted-foreground">{no.sobre}</small>}</>}</div></div>
    {tem&&on&&<ul className="m-0 ml-4 list-none border-0 border-l border-solid border-border p-0 pl-1">{no.filhos.map(f=><Ramo key={f.id} no={f} {...{mostra,fechados,vira}}/>)}</ul>}</li>
}
export function Arvore({nos,rotulo,mostra}){
  const [fechados,set]=useState(()=>new Set()),vira=id=>set(s=>{const n=new Set(s);n.has(id)?n.delete(id):n.add(id);return n})
  return <ul data-slot="arvore" aria-label={rotulo} className="m-0 list-none p-0">{nos.map(n=><Ramo key={n.id} no={n} {...{mostra,fechados,vira}}/>)}</ul>
}
