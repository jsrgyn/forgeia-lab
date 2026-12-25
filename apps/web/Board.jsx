import React from 'react'
import {teams,duration,zone,published,local} from './metrics.mjs'

export const pages=['Pedidos','Visão geral','Demandas','Minha fila','Agentes','Conhecimento','Versões','Suporte','Processos','Operação','Administração']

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

export default function Board({page,data,model,filters,change,cut,drill,open,selected}){
  const {rows,cards}=model
  const card=cards.find(c=>c.label===cut)||(cut?{label:cut,list:[]}:null)
  const selection=data.selection
  const visible=page==='Minha fila'?rows.filter(r=>r.mine):
    page==='Versões'&&selection?.enabled?rows.filter(r=>selection.codes.includes(r.code)):
    page==='Versões'?rows.filter(r=>['Elegível','Versão congelada','Validação final','Autorização de implantação',published].includes(r.item.state)):
    page==='Suporte'?rows.filter(r=>r.item.content.perfis==='Suporte'||r.item.state===published||r.jobs.some(j=>j.specialty==='Suporte')):
    card?.list||rows
  function field(key,label,type,values){
    const props={value:filters[key]||'',onChange:e=>change({...filters,[key]:e.target.value})}
    return <label>{label}{values?<select {...props}><option value="">Todos</option>{values.map(v=><option key={v}>{v}</option>)}</select>:<input type={type} {...props}/>}</label>
  }
  function ticket({item,code,since,alerts,defects}){
    return <button key={code} data-code={code} className="ticket" aria-pressed={selected===code} onClick={()=>open(code)}>
      <strong>{code}</strong> · v{item.version} · {item.content.prioridade}
      <span>{item.content.problema}</span><b>{item.state}</b>
      <span>{item.content.responsavel} · {duration(Math.max(0,Date.now()-Date.parse(since)))} na etapa</span>
      {alerts.map((msg,i)=><span className="notice" key={i}>⚠ {msg}</span>)}
      {page==='Suporte'&&defects.map((d,i)=><span key={i}>{local(d.utc)} · {d.actor} · {d.symptom}</span>)}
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
    <p>{zone} · Período de atividade da demanda · {rows.length} no recorte{page==='Versões'&&selection?.enabled&&' · Elegíveis para congelamento: '+visible.length}</p>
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
      {page==='Suporte'&&<p>Selecione uma versão publicada para registrar um defeito. O suporte não aplica correções.</p>}
      {card&&<h3>{card.label} · {visible.length} <button onClick={()=>drill('')}>Ver todas</button></h3>}
      {!visible.length&&<p role="status">Nenhuma demanda neste recorte.</p>}
      {page==='Visão geral'?<>
        <h3>Kanban por setor</h3>
        <div className="board">{teams.map(team=>{
          const group=rows.filter(r=>r.team===team)
          return <div key={team}><h4>{team} · {group.length}</h4>{group.length?group.map(ticket):<span>Sem demandas</span>}</div>
        })}</div>
      </>:visible.map(ticket)}
    </>}
  </>
}
