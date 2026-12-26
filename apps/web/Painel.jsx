import './legado.css'
import React,{useEffect,useState} from 'react'
import Board from './Board.jsx'
import {post} from './api.js'
import {ir} from './rotas.js'
import {rotaDe} from './telas.js'
import {Acoes} from './Acoes.jsx'
import {Estado} from './Pecas.jsx'
import {dashboard} from './metrics.mjs'

const CORTES={'Na minha fila':'na-minha-fila','Bloqueadas':'bloqueadas','Com alertas':'com-alertas','Criação até publicação':'publicadas','Concluídas por semana':'publicadas','Espera por aprovação':'com-decisao','Retrabalho de QA':'devolvidas','Avaliadas por QA':'avaliadas','Defeitos pós-versão':'com-defeito'}
const maisSeis=d=>{const x=new Date(d+'T00:00Z');x.setUTCDate(x.getUTCDate()+6);return x.toISOString().slice(0,10)}
// Números da fábrica e execuções dos agentes. Só consulta: o registro e as ações abrem em Demandas.
export default function Painel({session,rights,page}){
  const [data,set]=useState(null),[filters,setFilters]=useState({}),[erro,fail]=useState(''),[lendo,wait]=useState(false)
  async function load(){wait(true);try{set(await post('backlog/'+session.project,{action:'Consultar'},session.csrf));fail('')}catch(e){fail(e.message)}finally{wait(false)}}
  // Mudou o perfil ou o alcance: o que estava na tela some antes da nova leitura.
  useEffect(()=>{set(null);load()},[JSON.stringify([rights.paginas,rights.limitado])])
  useEffect(()=>{if(!lendo&&data){const t=setTimeout(load,page==='Agentes'?3500:30000);return ()=>clearTimeout(t)}},[data,lendo])
  function drill(label){
    const semana=label.match(/^Semana de (\d+)\/(\d+)\/(\d+)$/),de=semana&&[semana[3],semana[2],semana[1]].join('-')
    const q=new URLSearchParams(Object.entries({corte:semana?'publicadas':CORTES[label]||'',busca:filters.search,prioridade:filters.priority,responsavel:filters.owner,de:de||filters.from,ate:de?maisSeis(de):filters.to}).filter(([,v])=>v)).toString()
    ir(rotaDe('Demandas')+(q?'?'+q:''))
  }
  return <div className="legado"><Acoes><button type="button" disabled={lendo} onClick={load}>Atualizar</button></Acoes>
    {rights.limitado?.length>0&&<p>Você vê só o que está no seu alcance em {rights.limitado.join(', ')}.</p>}
    {erro&&<Estado tipo="erro" texto={erro}/>}{!data&&!erro&&<Estado tipo="carregando"/>}
    {data&&<Board {...{data,page,filters}} model={dashboard(data,filters)} change={setFilters} drill={drill} open={code=>ir(rotaDe('Demandas',code))}/>}</div>
}
