import React,{useEffect,useState} from 'react'
import {Progresso} from './componentes/progresso.jsx'
import {Botao} from './componentes/base.jsx'
import {post} from './api.js'
import Elo from './Elo.jsx'
import {duration} from './metrics.mjs'
import {roteiro} from './Dependencias.jsx'
import {abre} from './Roteiro.jsx'
import {avisar} from './Dialogo.jsx'
import {ir} from './rotas.js'
import {achar,podeParte,endereco,visiveis,partes,categorias,rotaDe} from './telas.js'

const ATALHOS=[['Portal do solicitante','Fazer um pedido'],['Minha fila','Ver o que espera por mim'],['Demandas','Acompanhar demandas'],['Conversas','Abrir uma conversa'],['Central de atendimento','Atender chamados'],['Suporte e logs','Consultar registros técnicos'],['Biblioteca editorial','Escrever um documento'],['Conhecimento · RAG','Cuidar das bases de conhecimento'],['Pessoas e agentes','Cuidar dos agentes'],['Usuários','Cuidar dos usuários'],['Estrutura','Organizar escritórios e setores'],['Visão geral','Ver o painel da fábrica'],['Agentes','Acompanhar os agentes'],['Métricas e capacidade','Ver as métricas'],['Trilha de registros','Consultar a trilha']]
const reais=v=>v.toLocaleString('pt-BR',{style:'currency',currency:'BRL'})
// Quatro números, cada um com a origem escrita e a tela onde conferir. O gasto só vem para quem vê custos.
function Agora({agora,pode,espera}){
  const {equipes:e,falhas:f,gasto:g}=agora,cartao=(nome,valor,nota,origem,para,extra)=><li key={nome}><h3>{para?<Elo para={para}>{nome}</Elo>:nome}</h3><strong>{valor}</strong><p>{nota}</p>{extra}<small>{origem}</small></li>
  return <section aria-label="Agora"><h2>Agora</h2><ul className="numeros">
    {espera!==undefined&&cartao('Decisões suas',espera,espera?'Esperam uma decisão sua.':'Nada espera você.','Atividades abertas em que a decisão é sua.',pode('Minha fila'))}
    {cartao('Equipes em execução',e.total,e.agentes?`${e.agentes} de ${e.cadastrados} agentes trabalhando: ${e.itens.map(t=>`${t.nome} (${t.agentes})`).join(', ')}.`:`Nenhum dos ${e.cadastrados} agentes está trabalhando.`,e.origem,pode('Agentes'))}
    {cartao('Falhas',f.total,f.tentativas?`Em ${f.tentativas} tentativas, de ${f.agentes} ${f.agentes===1?'agente':'agentes'}.`:'Nenhuma tentativa no período.',f.origem,pode('Agentes'))}
    {g&&cartao('Gasto do mês',reais(g.valor),g.teto===null?'Sem teto definido para a fábrica.':`De ${reais(g.teto)}, teto de ${g.de}.`,g.origem+(g.sem_preco?` ${g.sem_preco} chamada(s) sem preço ficam fora da soma.`:'')+(g.outras.length?` Há gasto também em ${g.outras.join(', ')}.`:''),pode('Custos e orçamento'),g.teto>0&&<Progresso rotulo="Parte do teto" valor={g.valor} max={g.teto} tom={g.valor>=g.teto?'erro':g.valor>=g.teto*.8?'aviso':'destaque'}/>)}</ul></section>
}
// O começo do dia: o que espera a pessoa, o que está parado e os atalhos do trabalho dela.
export default function Inicio({session,rights}){
  const [data,set]=useState(null),[erro,fail]=useState(''),le=!rights?.paginas||rights.paginas.includes('Demandas')
  useEffect(()=>{if(le)Promise.all([post('filas/'+session.project,{op:'inicio'},session.csrf),post('atividades/'+session.project,{op:'lista',visao:'decidir',tamanho:10,ordem:'prioridade'},session.csrf)]).then(([f,a])=>set({...f,minhas:{total:a.total,itens:a.itens.slice(0,6).map(x=>({id:x.id,codigo:x.codigo,problema:x.titulo,estado:x.situacao+' · '+x.etapa,desde:x.movimento,avisos:x.atrasada?['Prazo vencido']:[]}))}})).catch(e=>fail(e.message))},[session.csrf])
  const [agora,setAgora]=useState(null)
  useEffect(()=>{if(!le||session.extras===false)return;let vivo=true;const ver=()=>document.hidden||post('filas/'+session.project,{op:'agora'},session.csrf).then(r=>vivo&&setAgora(r)).catch(()=>{});ver();const t=setInterval(ver,60000);return ()=>{vivo=false;clearInterval(t)}},[session.csrf])
  const [guia,setGuia]=useState(null),[avisos,setAvisos]=useState([]),guiado=podeParte({pagina:'Roteiro'},rights,session)
  useEffect(()=>{if(session.extras===false)return;if(guiado)roteiro(session,'ver').then(setGuia).catch(()=>{});roteiro(session,'avisos').then(r=>setAvisos(r.avisos)).catch(()=>{})},[session.csrf])
  const li=a=>roteiro(session,'lido',{id:a.id}).then(()=>setAvisos(l=>l.filter(x=>x.id!==a.id))).catch(e=>avisar(e.message)),proximo=guia?.passos.find(s=>s.chave===guia.proximo)
  const pode=n=>{const x=achar(n);return x&&podeParte(x.parte,rights,session)?endereco(x.tela,x.parte):''}
  const atalhos=ATALHOS.map(([n,t])=>[pode(n),t,n]).filter(([p])=>p).slice(0,6)
  const lista=(x,vazio,onde)=>x.total?<><ul className="fila">{x.itens.map(r=><li key={r.id}><Elo para={pode(r.codigo?'Minha fila':'Demandas').split('?')[0]+'/'+encodeURIComponent(r.id)}><strong>{r.codigo||r.id} · {r.problema}</strong><small>{r.estado} · há {duration(Math.max(0,Date.now()-Date.parse(r.desde)))}{r.avisos.length?' · '+r.avisos.join(' · '):''}</small></Elo></li>)}</ul>
    {x.total>x.itens.length&&<p><Elo para={onde}>Ver as {x.total}</Elo></p>}</>:<p>{vazio}</p>
  return <div className="inicio"><p className="ola">Olá, {session.name.split(' ')[0]}. Você está em <strong>{session.factory}</strong>{session.job?` com a função ${session.job}`:''}.</p>
    {erro&&<p role="alert">{erro}</p>}
    {avisos.length>0&&<section className="atencao" role="note"><h2>Pediram um cadastro a você</h2><ul>{avisos.map(a=><li key={a.id}>{a.texto} <span className="acoes"><Botao type="button" className="principal" onClick={()=>ir(rotaDe(a.tela,'novo'+(a.novo?'?'+a.novo:'')))}>{a.botao}</Botao><Botao type="button" onClick={()=>li(a)}>Marcar como lido</Botao></span></li>)}</ul></section>}
    {guia&&!guia.completo&&<section className="implantar" aria-label="Roteiro de implantação"><h2>Implantar a fábrica</h2><p><strong>{guia.feitos} de {guia.total}</strong> passos obrigatórios feitos.</p><Progresso className="max-w-xl" rotulo="Passos obrigatórios feitos" valor={guia.feitos} max={guia.total} texto={`${guia.feitos} de ${guia.total}`}/>
      {proximo?<p>Próximo passo: <strong>{proximo.titulo}</strong>. {proximo.porque}</p>:<p>Os passos que faltam esperam outra pessoa ou outro cadastro.</p>}<div className="acoes">{proximo&&(!proximo.item||guia.pode[proximo.item])&&<Botao type="button" className="principal" onClick={()=>abre(session,proximo,'Início')}>{proximo.botao}</Botao>}<Elo para="/inicio/roteiro" className="botao">Ver o roteiro</Elo></div></section>}
    {agora&&<Agora {...{agora,pode}} espera={data?.minhas.total}/>}
    {le&&(!data?!erro&&<p role="status">Carregando…</p>:<div className="blocos">
      <section><h2>Espera por você{data.minhas.total>0&&` · ${data.minhas.total}`}</h2>{lista(data.minhas,data.funcao?'Nada espera uma decisão sua agora.':'Você não tem função no processo, por isso nenhuma etapa espera por você.',pode('Minha fila'))}</section>
      <section><h2>Parado{data.paradas.total>0&&` · ${data.paradas.total}`}</h2>{lista(data.paradas,'Nenhuma demanda parada.',pode('Demandas')+'?corte=com-alertas')}</section></div>)}
    <section><h2>Atalhos do seu trabalho</h2><ul className="atalhos">{atalhos.map(([p,t,n])=><li key={n}><Elo para={p}>{t}</Elo></li>)}</ul></section>
    <section><h2>Tudo o que você pode abrir</h2>{categorias.map(c=>{const ts=visiveis(rights,session).filter(t=>t.categoria===c.chave);return ts.length?<details key={c.chave}><summary>{c.nome} · {ts.length}</summary><ul>{ts.map(t=><li key={t.chave}><Elo para={endereco(t,partes(t,rights,session)[0])}>{t.nome}</Elo> — {t.sobre}</li>)}</ul></details>:null})}</section></div>
}
