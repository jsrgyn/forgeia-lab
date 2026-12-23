import React,{useState} from 'react'
import {AreaKit} from './AreaKit.jsx'

const money=n=>(n/100).toLocaleString('pt-BR',{style:'currency',currency:'BRL'})
const values=e=>{e.preventDefault();return Object.fromEntries(new FormData(e.currentTarget))}
function Deal({d,send,data}){
  const [files,show]=useState()
  const run=(op,a)=>send(op,{id:d.id,...a})
  return <article aria-label={d.account}>
    <h3>{d.account} · {d.stage}</h3>
    <p>{d.segment} · {d.size} pessoas · {money(d.value)} · {d.fit?'Perfil ideal':'Fora do perfil'}</p>
    <p>{d.consent?d.contact:'Sem consentimento para contato'}</p>
    {d.lines?.map(line=><p key={line}>{line}</p>)}
    {d.lines&&<button onClick={async()=>show(await run('files'))}>Abrir proposta</button>}
    {files&&Object.entries(files).map(([ext,f])=><p key={ext}><a download={d.id+'.'+ext.toLowerCase()} href={'data:application/octet-stream;base64,'+f.content}>Baixar {ext}</a></p>)}
    {d.consent&&<>
      {d.stage==='Lead'&&d.fit&&<form onSubmit={e=>{const a=values(e);run('qualify',{...a,budget:Math.round(Number(a.budget)*100),deadline:Number(a.deadline),decision:!!a.decision})}}>
        <label>{data.questions[0]}<select name="need"><option>Agendamento</option><option>Relatórios</option></select></label>
        <label><input name="decision" type="checkbox" required/>Responsável pela compra identificado</label>
        <label>{data.questions[2]} (R$)<input name="budget" type="number" min="1" step=".01" required/></label>
        <label>Prazo em dias<select name="deadline"><option>30</option><option>60</option><option>90</option></select></label>
        <button>Qualificar</button>
      </form>}
      {d.stage==='Qualificada'&&<button onClick={()=>run('proposal')}>Gerar proposta</button>}
      {d.stage==='Proposta'&&<button onClick={()=>run('review')}>Confirmar revisão</button>}
      {d.stage==='Revisada'&&<button onClick={()=>run('approve')}>Aprovar proposta</button>}
      {d.stage==='Aprovada'&&<>
        <form onSubmit={e=>{const a=values(e);run('follow',{...a,days:Number(a.days)})}}>
          <label>Objeção<select name="objection">{Object.keys(data.guide).map(k=><option key={k}>{k}</option>)}</select></label>
          <label>Retornar em quantos dias?<input type="number" name="days" min="1" max="30" defaultValue="3"/></label>
          <button>Agendar retorno simulado</button>
        </form>
        {d.follow&&<p>Retorno em {d.follow.day} · {d.follow.message} · sem envio</p>}
        <button onClick={()=>run('win')}>Registrar venda</button><button onClick={()=>run('lose')}>Registrar perda</button>
      </>}
      <button onClick={()=>run('revoke')}>Revogar consentimento</button>
    </>}
  </article>
}

export default function SalesKit({data,send}){
  const m=data.metrics
  return <AreaKit title="Kit de Vendas" data={data} send={send}>
    <h3>Funil de vendas</h3>
    <p>{m.count} oportunidades · {money(m.total)} · conversão {m.conversion}%</p>
    <strong>Previsão ponderada de {money(m.forecast)}</strong>
    <ul>{Object.entries(m.counts).map(([s,n])=><li key={s}>{s} · {n} oportunidades com peso de {data.weights[s]}%</li>)}</ul>
    <details><summary>Roteiro de descoberta e objeções</summary>
      <ol>{data.questions.map(q=><li key={q}>{q}</li>)}</ol>
      {Object.entries(data.guide).map(([k,v])=><p key={k}><b>{k}</b> · {v}</p>)}
    </details>
    <h3>Prospectar conta fictícia</h3>
    <p>Perfil ideal de 10 a 200 pessoas em Serviços ou Educação.</p>
    <form onSubmit={e=>{const a=values(e);send('lead',{...a,value:Math.round(Number(a.value)*100),size:Number(a.size),consent:!!a.consent})}}>
      <label>Segmento<select name="segment"><option>Serviços</option><option>Educação</option><option>Varejo</option></select></label>
      <label>Pessoas<input type="number" min="1" max="5000" required name="size"/></label>
      <label>Valor em reais<input type="number" name="value" step=".01" min=".01" max="1000000" required/></label>
      <label><input type="checkbox" name="consent"/>Contato fictício autorizou a abordagem</label>
      <button>Criar oportunidade</button>
    </form>
    {data.deals.map(d=><Deal key={d.id} d={d} data={data} send={send}/>)}
  </AreaKit>
}
