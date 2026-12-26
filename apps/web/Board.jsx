import React from 'react'
import {teams,duration,zone} from './metrics.mjs'

function Agents({rows,open}){
  const jobs=rows.flatMap(r=>r.jobs)
  return <>
    <p>A saída JSON é medida em bytes. A estimativa de volume usa 4 bytes por token. O motor por regras não usa um modelo e não mede tokens reais.</p>
    {!jobs.length&&<p>Nenhuma execução neste recorte.</p>}
    {jobs.map(j=><div className="job" key={j.id}>
      <button onClick={()=>open(j.code)}>{j.code} v{j.version} · {j.specialty} #{j.id}</button>
      <p>{j.state} · Fila {j.emergency?'de emergência':'comum'} · Tentativas {j.attempts} · Falhas {j.errors.length}</p>
      <p>Tempo medido · {j.duration==null?'indisponível':duration(j.duration)} · Consumo · indisponível (tokens reais)</p>
      {j.output_bytes!=null&&<p>Saída · {j.output_bytes} bytes medidos · {Math.ceil(j.output_bytes/4)} tokens estimados</p>}
      {j.errors.map((error,i)=><p key={i}>{error}</p>)}
    </div>)}
  </>
}

export default function Board({page,data,model,filters,change,drill,open}){
  const {rows,cards}=model
  function field(key,label,type,values){
    const props={value:filters[key]||'',onChange:e=>change({...filters,[key]:e.target.value})}
    return <label>{label}{values?<select {...props}><option value="">Todos</option>{values.map(v=><option key={v}>{v}</option>)}</select>:<input type={type} {...props}/>}</label>
  }
  function ticket({item,code,since,alerts}){
    return <button key={code} data-code={code} className="ticket" onClick={()=>open(code)}>
      <strong>{code}</strong> · v{item.version} · {item.content.prioridade}
      <span>{item.content.problema}</span><b>{item.state}</b>
      <span>{item.content.responsavel} · {duration(Math.max(0,Date.now()-Date.parse(since)))} na etapa</span>
      {alerts.map((msg,i)=><span className="notice" key={i}>⚠ {msg}</span>)}
    </button>
  }
  return <>
    <div className="filters">
      {field('search','Buscar','search')}
      {field('from','De','date')}{field('to','Até','date')}
      {field('priority','Prioridade',null,['Alta','Média','Baixa'])}
      {field('owner','Responsável',null,[...new Set(Object.values(data.items).map(es=>es.at(-1).content.responsavel))])}
      <button onClick={()=>change({})}>Limpar filtros</button>
    </div>
    <p>{zone} · Período de atividade da demanda · {rows.length} no recorte</p>
    {filters.from>filters.to&&filters.to&&<p role="alert">A data inicial deve anteceder ou coincidir com a final.</p>}
    {page==='Visão geral'&&<>
      <div className="flow-strip" aria-label="Resumo do fluxo">
        <div>Minha fila <strong>{rows.filter(r=>r.mine).length}</strong></div>
        {teams.map(team=><div key={team}>{team} <strong>{rows.filter(r=>r.team===team).length}</strong></div>)}
      </div>
      <div className="cards">{cards.map(c=><button key={c.label} onClick={()=>drill(c.label)}>
        {c.label}<strong>{c.value}</strong><span>n = {c.n} {c.note}</span>
      </button>)}</div>
      <p>Selecione um indicador para ver as demandas. Retrabalho abre as devolvidas. As médias incluem intervalos encerrados no período. Semanas começam na segunda e contam publicações simuladas.</p>
    </>}
    {page==='Agentes'?<Agents rows={rows} open={open}/>:<>
      {!rows.length&&<p role="status">Nenhuma demanda neste recorte.</p>}
      <h3>Demandas por setor</h3>
      <div className="board">{teams.map(team=>{
        const group=rows.filter(r=>r.team===team)
        return <div key={team}><h4>{team} · {group.length}</h4>{group.length?group.map(ticket):<span>Sem demandas</span>}</div>
      })}</div></>}
  </>
}
