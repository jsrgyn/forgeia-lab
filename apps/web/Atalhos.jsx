// A lista de atalhos, com a opção de desligar os de uma tecla.
import React,{useEffect,useRef} from 'react'
import {Botao,Caixa} from './componentes/base.jsx'
import {ATALHOS} from './atalhos.js'
import {useMeu} from './pessoal.js'
export default function Atalhos({fechar}){
  const caixa=useRef(null),[on,liga]=useMeu('atalhos',true)
  useEffect(()=>{caixa.current?.showModal()},[])
  return <dialog ref={caixa} className="janela acesso" aria-labelledby="atalhos-titulo" onClose={fechar}><h2 id="atalhos-titulo">Atalhos de teclado</h2>
    <dl className="teclas">{ATALHOS.map(([k,t])=><React.Fragment key={k}><dt><kbd>{k}</kbd></dt><dd>{t}</dd></React.Fragment>)}<dt><kbd>Ctrl</kbd> <kbd>K</kbd></dt><dd>Buscar uma tela, de qualquer lugar</dd></dl>
    <label className="flex items-center gap-2"><Caixa type="checkbox" checked={on} onChange={e=>liga(e.target.checked)}/> Usar atalhos de uma tecla só</label>
    <p>Eles não valem enquanto você escreve em um campo.</p><div className="acoes"><Botao type="button" onClick={()=>caixa.current.close()}>Fechar</Botao></div></dialog>
}
