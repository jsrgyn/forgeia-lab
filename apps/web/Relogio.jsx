// Tela de até 280 px: só o que espera a pessoa, uma pendência por vez, com a situação e o botão de abrir. Nada de cadastro.
import React,{useEffect,useRef,useState} from 'react'
import {Botao} from './componentes/base.jsx'
import {Etiqueta} from './componentes/selo.jsx'
import {post} from './api.js'
import Elo from './Elo.jsx'
import {achar,endereco} from './telas.js'
export default function Relogio({session,rota,completa,children}){
  const minha=achar('Minha fila'),lugar=minha&&endereco(minha.tela,minha.parte),aberta=!!lugar&&rota.caminho.startsWith(lugar+'/')
  const [d,set]=useState(null),[erro,fail]=useState(''),[n,vai]=useState(0),titulo=useRef(null)
  const ler=()=>post('atividades/'+session.project,{op:'lista',visao:'decidir',tamanho:50,ordem:'prioridade'},session.csrf).then(r=>{set(r);fail('')}).catch(e=>fail(e.message))
  useEffect(()=>{if(aberta)return;ler();const t=setInterval(()=>document.hidden||ler(),60000);return ()=>clearInterval(t)},[aberta,session.csrf])
  const i=Math.min(n,Math.max(0,(d?.itens.length||1)-1)),x=d?.itens[i],passa=k=>{vai(i+k);titulo.current?.focus()}
  if(aberta)return <main className="relogio"><Elo para="/" className="botao">Voltar às pendências</Elo>{children}</main>
  return <main className="relogio"><h1 ref={titulo} tabIndex={-1}>{d?.total?`Pendência ${i+1} de ${d.total}`:'Pendências'}</h1>
    {erro?<><p role="alert">{erro}</p><Botao type="button" onClick={ler}>Tentar de novo</Botao></>:!d?<p role="status">Carregando…</p>:!x?<p role="status">Nada espera você.</p>:
      <article><p className="duas-linhas"><strong>{x.titulo}</strong></p><Etiqueta situacao={x.situacao}>{x.situacao}</Etiqueta>{x.atrasada&&<p>Prazo vencido</p>}
        <Elo para={lugar+'/'+encodeURIComponent(x.id)} className="botao cheio">Abrir</Elo>
        {d.itens.length>1&&<div className="acoes"><Botao type="button" disabled={!i} onClick={()=>passa(-1)}>Anterior</Botao><Botao type="button" disabled={i===d.itens.length-1} onClick={()=>passa(1)}>Próxima</Botao></div>}</article>}
    <Botao type="button" className="ligacao" onClick={completa}>Abrir a tela completa</Botao></main>
}
