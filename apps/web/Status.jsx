import React,{useEffect,useRef,useState} from 'react'
import {Botao} from './componentes/base.jsx'
import {post} from './api.js'
import Elo from './Elo.jsx'
import {Faixa} from './Casca.jsx'
import {local} from './metrics.mjs'

// Situação dos serviços. Abre sem login e mesmo com a API fora do ar; o detalhe vem só para quem opera.
export default function Status(){
  const [data,set]=useState(null),[busy,wait]=useState(false),h1=useRef(null)
  async function ver(){
    wait(true)
    try{set(await post('status/ver'))}
    catch{set({situacao:'indisponivel',quando:new Date().toISOString(),semApi:true})}
    finally{wait(false)}
  }
  useEffect(()=>{document.title='Status · ForgeIA Lab';h1.current?.focus();ver();const t=setInterval(()=>document.hidden||ver(),15000);return ()=>clearInterval(t)},[])
  const bom=data?.situacao==='operacional'
  return <main className="pagina-status"><Faixa/><header><h1 ref={h1} tabIndex={-1}>Status</h1><Elo para="/" className="botao">Voltar à plataforma</Elo></header>
    <p className="geral" role="status" data-cor={!data?'':!bom?'ruim':data.avisos?'aviso':'bom'}><strong>{!data?'Verificando os serviços…':bom?'Operacional':'Indisponível'}</strong>
      {data&&<span>{data.semApi?'O portal abriu, mas o servidor da plataforma não respondeu. Quem instalou deve conferir com sh lab32 health e subir com sh lab32 up.':bom?data.avisos?'Os serviços principais funcionam. Há serviço opcional parado.':'Todos os serviços principais respondem.':'Um serviço principal não responde. O trabalho pode ficar parado até ele voltar. Nada do que foi salvo se perde.'}</span>}</p>
    {data?.servicos?<ul className="servicos">{data.servicos.map(s=><li key={s.chave}><div><h2>{s.nome}</h2><p>{s.sobre}{s.principal?'':' Opcional.'}</p></div>
        <strong data-cor={{Operacional:'bom',Indisponível:s.principal?'ruim':'aviso'}[s.situacao]||''}>{s.situacao}</strong>
        <dl><dt>Versão</dt><dd>{s.versao||'Não informada'}</dd><dt>Última verificação</dt><dd>{local(s.quando)}</dd></dl>
        {s.fazer&&<p className="fazer"><b>O que fazer:</b> {s.fazer}</p>}</li>)}</ul>:
      data&&!data.semApi&&<p>O detalhe de cada serviço aparece para administrador, operador e suporte.</p>}
    <footer><span>{data&&'Última verificação: '+local(data.quando)}</span><Botao type="button" disabled={busy} onClick={ver}>{busy?'Verificando…':'Verificar agora'}</Botao></footer></main>
}
