// Registro aberto: título, situação, ações sempre no mesmo lugar e abas. Também o histórico por cursor.
import React,{useEffect,useRef,useState} from 'react'
import {Abas} from './componentes/abas.jsx'
import {LinhaTempo} from './componentes/linhatempo.jsx'
import {Etiqueta} from './componentes/selo.jsx'
import {Botao} from './componentes/base.jsx'
import {avisar} from './Dialogo.jsx'
import Elo from './Elo.jsx'
import {Estado} from './Pecas.jsx'
import {useRota,ir,comConsulta,comRegistro,podeSair} from './rotas.js'
import {local} from './metrics.mjs'

export function useRegistro(ler,id){
  const [dado,set]=useState(null),[erro,fail]=useState(''),vez=useRef(0)
  const reler=async()=>{const n=++vez.current;try{const r=await ler(id);if(n===vez.current){set(r);fail('')}return r}catch(e){if(n===vez.current)fail(e.message);throw e}}
  useEffect(()=>{set(null);if(id)reler().catch(()=>{})},[id])
  return {dado,erro,reler}
}
// Quem responde, o que aconteceu por último e para onde ir. `ultimas` é a leitura do histórico ou a lista [{titulo,quando}].
function Resumo({responsaveis=[],ultimas,atalhos=[],dado}){
  const [l,set]=useState(null),gente=responsaveis.filter(x=>x&&x[1]),vao=atalhos.filter(Boolean)
  useEffect(()=>{if(typeof ultimas!=='function'){set(ultimas||[]);return}let vivo=true;ultimas({}).then(r=>vivo&&set(r)).catch(()=>vivo&&set([]));return ()=>{vivo=false}},[dado])
  const copia=()=>navigator.clipboard.writeText(location.origin+comRegistro(decodeURIComponent(location.pathname.split('/').slice(3).join('/'))).split('?')[0]).then(()=>avisar('Endereço copiado.')).catch(()=>avisar('O navegador não deixou copiar. Copie o endereço da barra.'))
  return <section className="resumo-registro" aria-label="Resumo">{gente.length>0&&<dl>{gente.map(([k,v])=><div key={k}><dt>{k}</dt><dd>{v}</dd></div>)}</dl>}
    {l?.length>0&&<div><p>Últimas ações</p><ul>{l.slice(0,3).map((x,i)=><li key={i}>{[x.titulo,x.quando].filter(Boolean).join(' · ')}</li>)}</ul></div>}
    <div className="atalhos-registro">{vao.map(a=>a.para?<Elo key={a.nome} para={a.para}>{a.nome}</Elo>:<Botao key={a.nome} type="button" className="ligacao" onClick={a.fazer}>{a.nome}</Botao>)}<Botao type="button" className="ligacao" onClick={copia}>Copiar endereço</Botao></div></section>
}
// Leitura do histórico no formato do resumo.
export const doHistorico=(ler,frase)=>p=>ler(p).then(r=>r.itens.slice(0,3).map(x=>({titulo:frase?.(x)||x.action,quando:local(x.created)+' · por '+(x.quem||x.actor)})))
/* acoes: [{nome,fazer,principal,perigo,some,motivo}]; motivo explica por que o botão está parado. abas: {chave:{nome,mostra()}}
   resumido: {responsaveis:[[rótulo,nome]],ultimas,atalhos:[{nome,para|fazer}]} */
export default function Ficha({titulo,resumo,situacao,acoes=[],abas={},dado,erro,reler,voltar,resumido,children}){
  const {consulta}=useRota(),topo=useRef(null),chaves=Object.keys(abas),aba=chaves.includes(consulta.ver)?consulta.ver:chaves[0]
  useEffect(()=>{if(dado)topo.current?.focus({preventScroll:true})},[!!dado])
  const fecha=voltar||(()=>ir(comRegistro()))
  async function troca(k){if(k!==aba&&await podeSair())await ir(comConsulta({ver:k===chaves[0]?'':k}),{trocar:true})}
  return <article className="registro" aria-label={titulo||'Registro'}><div className="registro-topo"><Botao type="button" data-fecha="" onClick={fecha}>Fechar registro</Botao>
      {dado&&<><h2 ref={topo} tabIndex={-1} className="duas-linhas" title={typeof titulo==='string'?titulo:undefined}>{titulo}</h2>{resumo&&<p>{resumo}</p>}{situacao&&<Etiqueta situacao={situacao}>{situacao}</Etiqueta>}
        <div className="acoes">{acoes.filter(a=>a&&!a.some).map(a=><Botao key={a.nome} type="button" className={a.principal?'principal':undefined} disabled={!!a.motivo} title={a.motivo} onClick={a.fazer}>{a.nome}</Botao>)}</div>{acoes.filter(a=>a?.motivo&&!a.some).map(a=><p key={a.nome} className="ajuda">{a.nome}: {a.motivo}</p>)}</>}</div>
    {erro&&<Estado tipo="erro" texto={erro}><Botao type="button" onClick={()=>reler().catch(()=>{})}>Tentar de novo</Botao></Estado>}{!dado&&!erro&&<Estado tipo="carregando"/>}
    {dado&&<>{resumido&&<Resumo {...resumido} dado={dado}/>}{children}{chaves.length>1&&<Abas rotulo={'Partes de '+(typeof titulo==='string'?titulo:'registro')} painel="painel-registro" atual={aba} trocar={troca} itens={chaves.map(k=>({chave:k,nome:abas[k].nome}))}/>}
      <div id="painel-registro" role={chaves.length>1?'tabpanel':undefined} aria-labelledby={chaves.length>1?'aba-'+aba:undefined} key={aba}>{abas[aba]?.mostra()}</div></>}</article>
}
export function Historico({ler,frase,vazio='Nenhuma mudança registrada.'}){
  const [itens,set]=useState(null),[antes,seguir]=useState(null),[erro,fail]=useState('')
  const mais=(de,soma)=>ler({...(de?{antes:de}:{})}).then(r=>{set([...soma,...r.itens]);seguir(r.proximo);fail('')}).catch(e=>fail(e.message))
  useEffect(()=>{mais(null,[])},[])
  if(!itens)return erro?<Estado tipo="erro" texto={erro}/>:<Estado tipo="carregando"/>
  return <>{itens.length?<LinhaTempo itens={itens.map(x=>({id:x.seq,titulo:frase?.(x)||x.action,quando:local(x.created)+' · por '+(x.quem||x.actor)}))}/>:<p>{vazio}</p>}{erro&&<p role="alert">{erro}</p>}{antes&&<Botao type="button" onClick={()=>mais(antes,itens)}>Mostrar mais antigos</Botao>}</>
}
