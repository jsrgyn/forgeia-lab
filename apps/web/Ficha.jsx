// Registro aberto: título, situação, ações sempre no mesmo lugar e abas. Também o histórico por cursor.
import React,{useEffect,useRef,useState} from 'react'
import {Estado} from './Pecas.jsx'
import {useRota,ir,comConsulta,comRegistro,podeSair} from './rotas.js'
import {local} from './metrics.mjs'

export function useRegistro(ler,id){
  const [dado,set]=useState(null),[erro,fail]=useState(''),vez=useRef(0)
  const reler=async()=>{const n=++vez.current;try{const r=await ler(id);if(n===vez.current){set(r);fail('')}return r}catch(e){if(n===vez.current)fail(e.message);throw e}}
  useEffect(()=>{set(null);if(id)reler().catch(()=>{})},[id])
  return {dado,erro,reler}
}
/* acoes: [{nome,fazer,principal,perigo,some,motivo}]; motivo explica por que o botão está parado. abas: {chave:{nome,mostra()}} */
export default function Ficha({titulo,resumo,situacao,acoes=[],abas={},dado,erro,reler,voltar,children}){
  const {consulta}=useRota(),topo=useRef(null),chaves=Object.keys(abas),aba=chaves.includes(consulta.ver)?consulta.ver:chaves[0]
  useEffect(()=>{if(dado)topo.current?.focus({preventScroll:true})},[!!dado])
  const fecha=voltar||(()=>ir(comRegistro()))
  async function troca(k){if(k!==aba&&await podeSair())await ir(comConsulta({ver:k===chaves[0]?'':k}),{trocar:true})}
  function tecla(e){const i=chaves.indexOf(aba),k=e.key==='ArrowRight'?chaves[(i+1)%chaves.length]:e.key==='ArrowLeft'?chaves[(i+chaves.length-1)%chaves.length]:'';if(k)troca(k).then(()=>document.getElementById('aba-'+k)?.focus())}
  return <article className="registro" aria-label={titulo||'Registro'}><div className="registro-topo"><button type="button" onClick={fecha}>Fechar registro</button>
      {dado&&<><h2 ref={topo} tabIndex={-1}>{titulo}</h2>{resumo&&<p>{resumo}</p>}{situacao&&<span className="selo" data-situacao={situacao}>{situacao}</span>}
        <div className="acoes">{acoes.filter(a=>a&&!a.some).map(a=><button key={a.nome} type="button" className={a.principal?'principal':undefined} disabled={!!a.motivo} title={a.motivo} onClick={a.fazer}>{a.nome}</button>)}</div>{acoes.filter(a=>a?.motivo&&!a.some).map(a=><p key={a.nome} className="ajuda">{a.nome}: {a.motivo}</p>)}</>}</div>
    {erro&&<Estado tipo="erro" texto={erro}><button type="button" onClick={()=>reler().catch(()=>{})}>Tentar de novo</button></Estado>}{!dado&&!erro&&<Estado tipo="carregando"/>}
    {dado&&<>{children}{chaves.length>1&&<div role="tablist" aria-label={'Partes de '+titulo} className="abas" onKeyDown={tecla}>{chaves.map(k=><button key={k} type="button" id={'aba-'+k} role="tab" aria-selected={k===aba} aria-controls="painel-registro" tabIndex={k===aba?0:-1} onClick={()=>troca(k)}>{abas[k].nome}</button>)}</div>}
      <div id="painel-registro" role={chaves.length>1?'tabpanel':undefined} aria-labelledby={chaves.length>1?'aba-'+aba:undefined} key={aba}>{abas[aba]?.mostra()}</div></>}</article>
}
export function Historico({ler,frase,vazio='Nenhuma mudança registrada.'}){
  const [itens,set]=useState(null),[antes,seguir]=useState(null),[erro,fail]=useState('')
  const mais=(de,soma)=>ler({...(de?{antes:de}:{})}).then(r=>{set([...soma,...r.itens]);seguir(r.proximo);fail('')}).catch(e=>fail(e.message))
  useEffect(()=>{mais(null,[])},[])
  if(!itens)return erro?<Estado tipo="erro" texto={erro}/>:<Estado tipo="carregando"/>
  return <>{itens.length?<ol className="historico">{itens.map(x=><li key={x.seq}><strong>{frase?.(x)||x.action}</strong><small>{local(x.created)} · por {x.quem||x.actor}</small></li>)}</ol>:<p>{vazio}</p>}{erro&&<p role="alert">{erro}</p>}{antes&&<button type="button" onClick={()=>mais(antes,itens)}>Mostrar mais antigos</button>}</>
}
