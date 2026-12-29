// Diálogo da plataforma, confirmação por promessa e avisos de resultado. Nada aqui usa as janelas do navegador.
import React,{useEffect,useRef,useSyncExternalStore} from 'react'
import {Botao} from './componentes/base.jsx'
import {Failure,useSend} from './Acesso.jsx'

export function Dialog({title,children,confirm,run,close,danger=false,cancel='Cancelar',ask=false}){
  const box=useRef(null),s=useSend(async v=>{
    const falta=[...box.current.querySelectorAll('[required]')].filter(e=>!e.disabled&&!e.value.trim())
    if(falta.length){falta[0].focus();throw Error('Preencha: '+falta.map(e=>e.labels?.[0]?.textContent||e.name).join(', '))}
    // 'fica' mantém a janela aberta para mostrar a resposta.
    if(await run(v)!=='fica')close()
  })
  useEffect(()=>{box.current?.showModal()},[])
  return <dialog ref={box} className="acesso janela" data-confirma={ask||undefined} aria-labelledby="janela-titulo" onClose={close}>
    <h2 id="janela-titulo">{title}</h2>
    <form className="ficha" onSubmit={s.submit} noValidate><Failure text={s.message}/>
      {typeof children==='function'?children(s.errors):children}
      <div className="acoes"><Botao className={danger?'principal perigo':'principal'} disabled={s.busy}>{s.busy?'Aguarde…':confirm}</Botao><Botao type="button" onClick={close}>{cancel}</Botao></div></form>
  </dialog>
}
function guarda(inicio){let v=inicio;const o=new Set();return {ver:()=>v,mudar:n=>{v=n;o.forEach(f=>f())},ouvir:f=>{o.add(f);return ()=>o.delete(f)}}}
const pergunta=guarda(null),recado=guarda(null)
// `texto` diz o efeito. Responde verdadeiro só quando a pessoa confirma.
export const confirmar=({titulo,texto,botao='Confirmar',cancelar='Cancelar',perigo=false})=>new Promise(ok=>{pergunta.ver()?.fim(false);pergunta.mudar({titulo,texto,botao,cancelar,perigo,fim:v=>{pergunta.mudar(null);ok(v)}})})
let relogio
export function avisar(texto){clearTimeout(relogio);recado.mudar(texto);if(texto)relogio=setTimeout(()=>recado.mudar(null),12000)}
export function Avisador(){
  const p=useSyncExternalStore(pergunta.ouvir,pergunta.ver),r=useSyncExternalStore(recado.ouvir,recado.ver),sim=useRef(false)
  return <><div className="recado-fixo" role="status">{r&&<p>{r}<Botao type="button" aria-label="Fechar aviso" onClick={()=>avisar(null)}>Fechar</Botao></p>}</div>
    {p&&<Dialog key={p.titulo+p.texto} ask title={p.titulo} confirm={p.botao} cancel={p.cancelar} danger={p.perigo} run={()=>{sim.current=true}} close={()=>{const v=sim.current;sim.current=false;p.fim(v)}}>{[].concat(p.texto||[]).map((t,i)=><p key={i}>{t}</p>)}</Dialog>}</>
}
