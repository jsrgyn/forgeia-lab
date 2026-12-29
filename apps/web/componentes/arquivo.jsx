// Envio de arquivo: escolher ou arrastar. O TailGrids não tem esta peça; escrita aqui, com o mesmo estilo.
import React,{useRef,useState} from 'react'
import {Upload} from 'lucide-react'
import {Caixa} from './base.jsx'
export function EnvioArquivo({escolher,nome,...p}){
  const campo=useRef(null),[sobre,entra]=useState(false)
  function solta(e){
    e.preventDefault();entra(false);if(!e.dataTransfer.files.length||campo.current.disabled)return
    const d=new DataTransfer();d.items.add(e.dataTransfer.files[0]);campo.current.files=d.files;escolher(d.files[0])
  }
  return <div data-slot="envio" data-sobre={sobre||undefined} onDragOver={e=>{e.preventDefault();entra(true)}} onDragLeave={()=>entra(false)} onDrop={solta} className="grid min-w-0 gap-2 rounded-lg border border-dashed border-input bg-field p-3 data-sobre:border-primary data-sobre:bg-primary-soft">
    <span className="flex items-center gap-2 text-sm text-muted-foreground"><Upload aria-hidden="true" size={18} className="shrink-0"/>Escolha um arquivo ou solte aqui</span>
    <Caixa ref={campo} type="file" className="border-0 bg-transparent p-0" {...p} onChange={e=>escolher(e.target.files[0]||null)}/>
    {nome&&<span role="status" className="text-sm font-semibold text-title">{nome}</span>}</div>
}
