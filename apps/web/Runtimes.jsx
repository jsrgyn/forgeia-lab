import React,{useState} from 'react'
async function encode(f){return btoa(Array.from(new Uint8Array(await f.arrayBuffer()),x=>String.fromCharCode(x)).join(''))}
export default function Runtimes({data,send}){
 const [check,show]=useState(null)
 const latest=data.reports[0]
 return <section><h2>Runtimes e formatos</h2>
  <p>Perfil {data.role} · execução somente pelo executor isolado do host (sh lab53 run) · sem rede, sem privilégios, sem segredos · CPU {data.limits.cpus}, memória {data.limits.memory}, {data.limits.pids} processos, disco {data.limits.disk}, {data.limits.seconds} s.</p>
  <div style={{overflowX:'auto'}} tabIndex={0} aria-label="Registro de runtimes, role horizontalmente"><table style={{minWidth:760}}><caption>Registro de runtimes</caption>
   <thead><tr><th>Runtime</th><th>Imagem</th><th>Situação</th><th>Versão</th><th>Comandos aprovados</th><th>Licença</th></tr></thead>
   <tbody>{Object.entries(data.runtimes).map(([k,r])=><tr key={k}><td>{k}</td><td>{r.reference}</td>
    <td>{r.image?(r.installed?'Instalado e verificado':'Sem relatório'):'Não instalado · bloqueado'}</td><td>{r.version||'—'}</td>
    <td>{Object.keys(r.commands).join(', ')}</td><td>{r.license}</td></tr>)}</tbody></table></div>
  {Object.entries(data.runtimes).filter(([,r])=>r.note).map(([k,r])=><p key={k}>{k} · {r.note}</p>)}
  <h3>Formatos</h3><ul>{Object.entries(data.formats).map(([k,f])=><li key={k}>{k} · {f.rule}</li>)}</ul>
  <form onSubmit={async e=>{e.preventDefault();const f=e.currentTarget;const file=f.file.files[0];if(!file)return
    show(await send('validate',{format:f.format.value,encoding:f.encoding.value,data:await encode(file)}))}}>
   <label>Arquivo até 64 KiB<input name="file" type="file" required/></label>
   <label>Formato<select name="format">{['XML','TXT','CSV','JSON','YAML'].map(x=><option key={x}>{x}</option>)}</select></label>
   <label>Codificação<select name="encoding"><option>utf-8</option><option>latin-1</option><option>utf-16</option></select></label>
   <button>Validar formato</button></form>
  {check&&<p role="status">{check.ok?'Válido':'Inválido'} · {JSON.stringify(check.detail)}</p>}
  {data.role==='Engenharia'&&<form onSubmit={e=>{e.preventDefault();const f=e.currentTarget
    send('declare',{runtime:f.runtime.value,version:f.version.value,lock:f.lock.value,commands:[...f.querySelectorAll('input[name=cmd]:checked')].map(x=>x.value)})}}>
   <h3>Declaração do projeto</h3>
   <label>Runtime<select name="runtime">{Object.keys(data.runtimes).map(x=><option key={x}>{x}</option>)}</select></label>
   <label>Versão<input name="version" required/></label><label>SHA-256 do lock<input name="lock"/></label>
   <fieldset><legend>Comandos</legend>{['build','lint','test','run'].map(x=><label key={x}><input type="checkbox" name="cmd" value={x}/>{x}</label>)}</fieldset>
   <button>Declarar runtime</button></form>}
  {data.declarations.map(d=><p key={d.id}>{d.runtime} {d.version} · {d.commands.join(', ')} · cache {d.cache}</p>)}
  {['Engenharia','QA'].includes(data.role)&&<form onSubmit={async e=>{e.preventDefault();const file=e.currentTarget.file.files[0];if(file)send('report',{report:JSON.parse(await file.text())})}}>
   <label>Relatório do lab53 (JSON)<input name="file" type="file" accept=".json" required/></label><button>Importar relatório</button></form>}
  <h3>Execuções</h3>
  {latest?<article><p>SHA {latest.sha.slice(0,12)} · passou {latest.counts.passou} · falhou {latest.counts.falhou} · bloqueado {latest.counts.bloqueado}</p>
   <ol>{latest.cases.map((c,i)=><li key={i}>{c.status} · {c.runtime} {c.step||''} {c.example} {c.duration!==undefined&&'· '+c.duration+' s'}{c.source&&' · '+c.source.slice(0,10)}</li>)}</ol>
   <form onSubmit={e=>{e.preventDefault();send('assign',{report:latest.id,agent:e.currentTarget.agent.value})}}>
    <label>Agente especializado<select name="agent">{Object.entries(data.agents).map(([k,v])=><option key={k} value={k}>{v}</option>)}</select></label><button>Encaminhar relatório</button></form>
  </article>:<p>Nenhum relatório importado.</p>}
  {data.assignments.map(x=><p key={x.id}>Relatório encaminhado a {x.name} · {x.note}</p>)}
 </section>
}
