import React,{useEffect,useState} from 'react'
import {post} from './api.js'
import Elo from './Elo.jsx'
import {dashboard,duration} from './metrics.mjs'
import {roteiro} from './Dependencias.jsx'
import {abre} from './Roteiro.jsx'
import {avisar} from './Dialogo.jsx'
import {ir} from './rotas.js'
import {achar,podeParte,endereco,visiveis,partes,categorias,rotaDe} from './telas.js'

const ATALHOS=[['Portal do solicitante','Fazer um pedido'],['Minha fila','Ver o que espera por mim'],['Demandas','Acompanhar demandas'],['Conversas','Abrir uma conversa'],['Central de atendimento','Atender chamados'],['Suporte e logs','Consultar registros técnicos'],['Biblioteca editorial','Escrever um documento'],['Conhecimento · RAG','Cuidar das bases de conhecimento'],['Pessoas e agentes','Cuidar dos agentes'],['Usuários','Cuidar dos usuários'],['Estrutura','Organizar escritórios e setores'],['Visão geral','Ver o painel da fábrica'],['Agentes','Acompanhar os agentes'],['Métricas e capacidade','Ver as métricas'],['Trilha de registros','Consultar a trilha']]
// O começo do dia: o que espera a pessoa, o que está parado e os atalhos do trabalho dela.
export default function Inicio({session,rights}){
  const [data,set]=useState(null),[erro,fail]=useState(''),le=!rights?.paginas||rights.paginas.includes('Demandas')
  useEffect(()=>{if(le)post('backlog/'+session.project,{action:'Consultar'},session.csrf).then(set).catch(e=>fail(e.message))},[session.csrf])
  const [guia,setGuia]=useState(null),[avisos,setAvisos]=useState([]),guiado=podeParte({pagina:'Roteiro'},rights,session)
  useEffect(()=>{if(session.extras===false)return;if(guiado)roteiro(session,'ver').then(setGuia).catch(()=>{});roteiro(session,'avisos').then(r=>setAvisos(r.avisos)).catch(()=>{})},[session.csrf])
  const li=a=>roteiro(session,'lido',{id:a.id}).then(()=>setAvisos(l=>l.filter(x=>x.id!==a.id))).catch(e=>avisar(e.message)),proximo=guia?.passos.find(s=>s.chave===guia.proximo)
  const pode=n=>{const x=achar(n);return x&&podeParte(x.parte,rights,session)?endereco(x.tela,x.parte):''}
  const atalhos=ATALHOS.map(([n,t])=>[pode(n),t,n]).filter(([p])=>p).slice(0,6)
  const linhas=data?dashboard(data,{}).rows:[],minhas=linhas.filter(r=>r.mine),paradas=linhas.filter(r=>r.alerts.length)
  const lista=(rows,vazio,onde)=>rows.length?<><ul className="fila">{rows.slice(0,6).map(r=><li key={r.code}><Elo para={pode('Demandas').split('?')[0]+'/'+r.code}><strong>{r.code} · {r.item.content.problema}</strong><small>{r.item.state} · há {duration(Math.max(0,Date.now()-Date.parse(r.since)))}{r.alerts.length?' · '+r.alerts.join(' · '):''}</small></Elo></li>)}</ul>
    {rows.length>6&&<p><Elo para={onde}>Ver as {rows.length}</Elo></p>}</>:<p>{vazio}</p>
  return <div className="inicio"><p className="ola">Olá, {session.name.split(' ')[0]}. Você está em <strong>{session.factory}</strong>{session.job?` com a função ${session.job}`:''}.</p>
    {erro&&<p role="alert">{erro}</p>}
    {avisos.length>0&&<section className="atencao" role="note"><h2>Pediram um cadastro a você</h2><ul>{avisos.map(a=><li key={a.id}>{a.texto} <span className="acoes"><button type="button" className="principal" onClick={()=>ir(rotaDe(a.tela,'novo'+(a.novo?'?'+a.novo:'')))}>{a.botao}</button><button type="button" onClick={()=>li(a)}>Marcar como lido</button></span></li>)}</ul></section>}
    {guia&&!guia.completo&&<section className="implantar" aria-label="Roteiro de implantação"><h2>Implantar a fábrica</h2><p><strong>{guia.feitos} de {guia.total}</strong> passos obrigatórios feitos.</p><progress max={guia.total} value={guia.feitos} aria-label="Passos obrigatórios feitos"/>
      {proximo?<p>Próximo passo: <strong>{proximo.titulo}</strong>. {proximo.porque}</p>:<p>Os passos que faltam esperam outra pessoa ou outro cadastro.</p>}<div className="acoes">{proximo&&(!proximo.item||guia.pode[proximo.item])&&<button type="button" className="principal" onClick={()=>abre(session,proximo,'Início')}>{proximo.botao}</button>}<Elo para="/inicio/roteiro" className="botao">Ver o roteiro</Elo></div></section>}
    {le&&(!data?!erro&&<p role="status">Carregando…</p>:<div className="blocos">
      <section><h2>Espera por você{minhas.length>0&&` · ${minhas.length}`}</h2>{lista(minhas,data.role?'Nada espera uma decisão sua agora.':'Você não tem função no processo, por isso nenhuma etapa espera por você.',pode('Minha fila'))}</section>
      <section><h2>Parado{paradas.length>0&&` · ${paradas.length}`}</h2>{lista(paradas,'Nenhuma demanda parada.',pode('Demandas'))}</section></div>)}
    <section><h2>Atalhos do seu trabalho</h2><ul className="atalhos">{atalhos.map(([p,t,n])=><li key={n}><Elo para={p}>{t}</Elo></li>)}</ul></section>
    <section><h2>Tudo o que você pode abrir</h2>{categorias.map(c=>{const ts=visiveis(rights,session).filter(t=>t.categoria===c.chave);return ts.length?<details key={c.chave}><summary>{c.nome} · {ts.length}</summary><ul>{ts.map(t=><li key={t.chave}><Elo para={endereco(t,partes(t,rights,session)[0])}>{t.nome}</Elo> — {t.sobre}</li>)}</ul></details>:null})}</section></div>
}
