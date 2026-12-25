// Componentes visuais das etapas 85+ acionados por nome a partir da descrição do servidor.
import React,{useEffect,useMemo,useRef,useState} from 'react'
import './widgets.css'

// ---------- Kanban: arrastar com o mouse ou usar os botões; a regra de limite fica no servidor ----------
function Kanban({columns,lanes,cards,can,run,op='move'}){
 const [over,hover]=useState(''),focus=useRef(null),root=useRef(null)
 // Depois de recarregar, o foco volta ao cartão movido para quem usa teclado.
 useEffect(()=>{if(focus.current){const el=root.current?.querySelector(`[data-card="${focus.current}"] button:not([disabled])`);if(el){el.focus();focus.current=null}}},[cards])
 const move=(c,to)=>{if(c&&to!==c.state){focus.current=c.id;run(op,{id:c.id,to,rev:c.rev})}}
 const used=lanes.filter(l=>cards.some(c=>c.lane===l)),rows=used.length?used:lanes.slice(0,1)
 return <div className="kb" ref={root} role="region" aria-label="Quadro Kanban" tabIndex={0}><table><thead><tr><th scope="col">Raia</th>{columns.map(k=>{const n=cards.filter(c=>c.state===k.name).length
   return <th key={k.name} scope="col" data-full={k.limit&&n>=k.limit?'':undefined}>{k.name} <small>{n}{k.limit?` de ${k.limit}`:''}{k.limit&&n>=k.limit?' · no limite':''}</small></th>})}</tr></thead>
  <tbody>{rows.map(l=><tr key={l}><th scope="row">{l}</th>{columns.map((k,x)=><td key={k.name} data-over={over===l+k.name?'':undefined}
    onDragOver={e=>{e.preventDefault();hover(l+k.name)}} onDragLeave={()=>hover('')} onDrop={e=>{e.preventDefault();hover('');move(cards.find(c=>c.id===e.dataTransfer.getData('text/plain')),k.name)}}>
    {cards.filter(c=>c.lane===l&&c.state===k.name).map(c=><div className="kb-card" key={c.id} data-card={c.id} draggable={can} onDragStart={e=>e.dataTransfer.setData('text/plain',c.id)}>
     <b>{c.title}</b><p>{c.note}</p>{can&&<nav>{x>0&&<button type="button" aria-label={`Mover ${c.title} para ${columns[x-1].name}`} onClick={()=>move(c,columns[x-1].name)}>←</button>}{x<columns.length-1&&<button type="button" aria-label={`Mover ${c.title} para ${columns[x+1].name}`} onClick={()=>move(c,columns[x+1].name)}>→</button>}</nav>}</div>)}</td>)}</tr>)}</tbody></table></div>
}

// ---------- Gantt: barras em dias corridos, linha de base, marcos e dependências ----------
const DAY=864e5,time=s=>Date.parse(s+'T00:00:00Z'),br=s=>s?s.split('-').reverse().join('/'):'—'
function Gantt({rows,today,off,weekdays}){
 const [scale,zoom]=useState(18)
 if(!rows.length)return <p>Inclua itens no backlog para ver o cronograma.</p>
 const all=rows.flatMap(r=>[r.start,r.finish,...(r.baseline||[])]).map(time),from=Math.min(...all)-DAY,to=Math.max(...all)+3*DAY,n=Math.round((to-from)/DAY),X=s=>Math.round((time(s)-from)/DAY)*scale,H=34,top=34,W=n*scale
 const days=[...Array(n)].map((_,i)=>new Date(from+i*DAY)),rest=d=>!weekdays.includes((d.getUTCDay()+6)%7)||off.includes(d.toISOString().slice(0,10)),at=Object.fromEntries(rows.map((r,i)=>[r.uid,i]))
 const text=r=>`${r.title}: ${br(r.start)} a ${br(r.finish)}${r.critical?' · crítica':` · folga ${r.slack} dia(s)`}${r.baseline?` · base até ${br(r.baseline[1])}`:''}`
 return <div className="gantt"><p className="legend"><i data-k="plan"/>Prevista<i data-k="crit"/>Crítica<i data-k="base"/>Linha de base<i data-k="mile"/>Marco<label>Escala <select value={scale} onChange={e=>zoom(+e.target.value)}><option value={30}>Dia</option><option value={18}>Semana</option><option value={7}>Mês</option></select></label></p>
  <div className="gantt-body"><ol>{rows.map(r=><li key={r.uid} title={r.title} style={{paddingLeft:6+r.level*12}}>{r.uid} · {r.title}</li>)}</ol>
  <div className="gantt-scroll" role="region" tabIndex={0} aria-label="Cronograma, use as setas para rolar"><svg width={W} height={top+rows.length*H} role="img" aria-label={`Cronograma com ${rows.length} itens; a tabela abaixo traz os mesmos dados`}>
   {days.map((d,i)=><g key={i}>{rest(d)&&<rect className="rest" x={i*scale} y={top} width={scale} height={rows.length*H}/>}{(scale>25||(scale>10?d.getUTCDay()===1:d.getUTCDate()===1))&&<text x={i*scale+2} y={22}>{d.getUTCDate()}/{d.getUTCMonth()+1}</text>}</g>)}
   {time(today)>=from&&time(today)<=to&&<line className="today" x1={X(today)} x2={X(today)} y1={top-6} y2={top+rows.length*H}/>}
   {rows.flatMap((r,i)=>r.deps.filter(d=>d in at).map(d=>{const p=rows[at[d]],x1=X(p.finish)+(p.type==='Marco'?0:scale),y1=top+at[d]*H+17,x2=X(r.start),y2=top+i*H+17;return <path key={d+'-'+r.uid} className="dep" d={`M${x1} ${y1}h4V${(y1+y2)/2}H${x2-6}V${y2}h4`}/>}))}
   {rows.map((r,i)=>{const x=X(r.start),w=Math.max(scale,X(r.finish)-x+scale),y=top+i*H;return <g key={r.uid}><title>{text(r)}</title><rect x={0} y={y} width={W} height={H} fill="transparent"/>
    {r.baseline&&<rect className="base" x={X(r.baseline[0])} y={y+27} width={Math.max(4,X(r.baseline[1])-X(r.baseline[0])+scale)} height={3} rx={1}/>}
    {r.type==='Marco'?<path className={r.critical?'crit':'plan'} d={`M${x} ${y+9}l8 8l-8 8l-8-8z`}/>:<rect className={r.critical?'crit':'plan'} x={x} y={r.summary?y+13:y+10} width={w} height={r.summary?6:14} rx={r.summary?1:4}/>}</g>})}
  </svg></div></div>
  <details><summary>Ver cronograma em tabela</summary><div style={{overflowX:'auto'}} tabIndex={0} role="region" aria-label="Tabela do cronograma"><table className="evo-table"><thead><tr>{['Nº','Item','Início','Término','Folga','Crítica','Linha de base','Real','Diferença (dias)'].map(h=><th key={h} scope="col">{h}</th>)}</tr></thead>
   <tbody>{rows.map(r=><tr key={r.uid}><td>{r.uid}</td><td>{r.title}</td><td>{br(r.start)}</td><td>{br(r.finish)}</td><td>{r.slack}</td><td>{r.critical?'sim':'não'}</td><td>{r.baseline?br(r.baseline[1]):'—'}</td><td>{r.actual[0]?`${br(r.actual[0])} a ${br(r.actual[1])}`:'—'}</td><td>{r.delta??'—'}</td></tr>)}</tbody></table></div></details></div>
}

// ---------- Diagrama editável: fluxogramas e pipelines ----------
const NW=130,NH=54
function shape(n){
 if(n.type==='Decisão')return <path d={`M${NW/2} -6L${NW+8} ${NH/2}L${NW/2} ${NH+6}L-8 ${NH/2}Z`}/>
 if(['Paralelo','Junção'].includes(n.type))return <rect width={NW} height={NH} rx={2} className="bar"/>
 return <rect width={NW} height={NH} rx={['Início','Fim'].includes(n.type)?27:7}/>
}
function lines(s){const out=[''];for(const w of String(s).split(' ')){if((out.at(-1)+' '+w).trim().length>17&&out.at(-1))out.push('');out[out.length-1]=(out.at(-1)+' '+w).trim()}return out.length>2?[out[0],out[1].slice(0,15)+'…']:out.map(l=>l.length>18?l.slice(0,17)+'…':l)}
export function Fluxo({title,diagram,types,fields=[{name:'owner',label:'Responsável'}],op,extra,slug,run,readOnly,states=['Rascunho','Publicado'],back=true}){
 const [d,set]=useState(diagram),[pick,choose]=useState(null),[name,rename]=useState(''),drag=useRef(null),svg=useRef(null)
 useEffect(()=>{set(diagram)},[JSON.stringify(diagram)])
 const by=useMemo(()=>Object.fromEntries(d.nodes.map(n=>[n.id,n])),[d]),sel=by[pick],dirty=JSON.stringify(d)!==JSON.stringify(diagram)
 const W=Math.max(420,...d.nodes.map(n=>n.x+NW+30)),H=Math.max(180,...d.nodes.map(n=>n.y+NH+50))
 const change=(id,v)=>set(o=>({...o,nodes:o.nodes.map(n=>n.id===id?{...n,...v}:n)}))
 const step=(e,n)=>{const m={ArrowLeft:[-10,0],ArrowRight:[10,0],ArrowUp:[0,-10],ArrowDown:[0,10]}[e.key];if(m&&!readOnly){e.preventDefault();change(n.id,{x:Math.max(0,n.x+m[0]),y:Math.max(0,n.y+m[1])})}else if(e.key==='Enter'||e.key===' '){e.preventDefault();choose(n.id)}}
 const add=()=>{const id='n'+Date.now().toString(36);set(o=>({...o,nodes:[...o.nodes,{id,type:types[1]||types[0],label:'Nova etapa',x:40,y:Math.max(...o.nodes.map(n=>n.y),0)+90,...Object.fromEntries(fields.map(f=>[f.name,'']))}]}));choose(id)}
 const link=e=>{e.preventDefault();const f=new FormData(e.currentTarget),v={from:f.get('from'),to:f.get('to'),label:f.get('label')||'',back:f.has('back')};if(v.from!==v.to&&!d.edges.some(x=>x.from===v.from&&x.to===v.to&&x.label===v.label))set(o=>({...o,edges:[...o.edges,v]}));e.currentTarget.reset()}
 return <div className="fluxo"><div className="fluxo-scroll" role="region" tabIndex={0} aria-label={'Diagrama '+title}><svg ref={svg} width={W} height={H} viewBox={`0 0 ${W} ${H}`}
   onPointerMove={e=>{const g=drag.current;if(g)change(g.id,{x:Math.max(0,Math.round(g.x+e.clientX-g.px)),y:Math.max(0,Math.round(g.y+e.clientY-g.py))})}} onPointerUp={()=>{drag.current=null}} onPointerLeave={()=>{drag.current=null}}>
   <defs><marker id="seta" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L8 4L0 8z" fill="#9fb4cf"/></marker></defs>
   {d.edges.map((e,i)=>{const a=by[e.from],b=by[e.to];if(!a||!b)return null
    const ret=e.back||b.x<=a.x,x1=ret?a.x+NW/2:a.x+NW,y1=ret?a.y+NH:a.y+NH/2,x2=ret?b.x+NW/2:b.x,y2=ret?b.y+NH:b.y+NH/2,low=Math.max(y1,y2)+28,m=(x1+x2)/2
    return <g key={i} className={e.back?'back':''}><path className="edge" markerEnd="url(#seta)" d={ret?`M${x1} ${y1}V${low}H${x2}V${y2+2}`:`M${x1} ${y1}C${m} ${y1} ${m} ${y2} ${x2} ${y2}`}/><text x={m} y={ret?low-5:(y1+y2)/2-7} textAnchor="middle">{e.label}</text></g>})}
   {d.nodes.map(n=><g key={n.id} className="node" data-on={pick===n.id?'':undefined} transform={`translate(${n.x} ${n.y})`} tabIndex={0} role="button" aria-label={`${n.type}: ${n.label}`} aria-pressed={pick===n.id} onKeyDown={e=>step(e,n)} onClick={()=>choose(n.id)}
     onPointerDown={e=>{if(!readOnly)drag.current={id:n.id,x:n.x,y:n.y,px:e.clientX,py:e.clientY}}}><title>{n.type}: {n.label}</title>{shape(n)}<text x={NW/2} y={lines(n.label).length>1?23:31} textAnchor="middle">{lines(n.label).map((l,i)=><tspan key={i} x={NW/2} dy={i?16:0}>{l}</tspan>)}</text></g>)}
  </svg></div>
  {!readOnly&&<><nav><button type="button" onClick={add}>Incluir etapa</button>{slug&&<label>Identificador <input value={name} onChange={e=>rename(e.target.value)} placeholder="ex.: revisao-de-pedido"/></label>}{states.map(s=><button type="button" key={s} onClick={()=>run(op,{...extra,...(slug?{slug:name}:{}),diagram:d,state:s})}>{s==='Publicado'?'Publicar':'Salvar rascunho'}</button>)}{dirty&&<small role="status">Alterações não salvas</small>}</nav>
  {sel&&<fieldset><legend>Etapa selecionada</legend><label>Nome <input value={sel.label} maxLength={80} onChange={e=>change(sel.id,{label:e.target.value})}/></label><label>Tipo <select value={sel.type} onChange={e=>change(sel.id,{type:e.target.value})}>{types.map(t=><option key={t}>{t}</option>)}</select></label>
   {fields.map(f=><label key={f.name}>{f.label} <input value={sel[f.name]??''} onChange={e=>change(sel.id,{[f.name]:e.target.value})}/></label>)}
   <button type="button" onClick={()=>{set(o=>({nodes:o.nodes.filter(n=>n.id!==sel.id),edges:o.edges.filter(e=>e.from!==sel.id&&e.to!==sel.id)}));choose(null)}}>Remover etapa</button></fieldset>}
  <details><summary>Ligações ({d.edges.length})</summary><ul>{d.edges.map((e,i)=><li key={i}>{by[e.from]?.label} → {by[e.to]?.label} {e.label&&`· ${e.label}`} {e.back&&'· devolução'} <button type="button" aria-label={`Remover ligação ${by[e.from]?.label} para ${by[e.to]?.label}`} onClick={()=>set(o=>({...o,edges:o.edges.filter((_,j)=>j!==i)}))}>Remover</button></li>)}</ul>
   <form className="decision" aria-label="Incluir ligação" onSubmit={link}>{[['from','De'],['to','Para']].map(([k,l])=><label key={k}>{l} <select name={k} required><option value="">Selecione</option>{d.nodes.map(n=><option key={n.id} value={n.id}>{n.label}</option>)}</select></label>)}<label>Texto <input name="label" maxLength={40}/></label>{back&&<label><input type="checkbox" name="back"/> Devolução</label>}<button>Incluir ligação</button></form></details></>}
 </div>
}

// ---------- Cascata: duração de cada passo na posição em que ocorreu; o texto repete os números ----------
function Cascata({spans,total}){
 const all=Math.max(total,...spans.map(s=>s.start+s.ms),.001),n=v=>v.toLocaleString('pt-BR',{maximumFractionDigits:2})
 return <ol className="cascata" aria-label="Cascata temporal">{spans.map(s=><li key={s.id} data-fail={s.status!=='ok'?'':undefined}>
  <span>{s.name}{s.tentativa>1?` · tentativa ${s.tentativa}`:''}</span><span className="trilho" title={`${s.name}: começa em ${n(s.start)} ms e dura ${n(s.ms)} ms`}><i style={{left:`${100*s.start/all}%`,width:`max(2px,${100*s.ms/all}%)`}}/></span><span className="valor">{n(s.ms)} ms{s.status!=='ok'?' · '+s.status:''}</span></li>)}</ol>
}
// ---------- Grafo: vizinhança em colunas pela distância; clicar ou usar Enter leva o nó ao centro; a tabela repete as relações ----------
function Grafo({nodes,edges}){
 const deg=useMemo(()=>{const m={};for(const e of edges){m[e.from]=(m[e.from]||0)+1;m[e.to]=(m[e.to]||0)+1}return m},[edges])
 const [at,go]=useState(''),[text,find]=useState(''),[kind,only]=useState(''),[depth,reach]=useState(1),[sure,strict]=useState(false)
 if(!nodes.length)return <p>Nenhum nó visível. Carregue um arquivo ou leia os registros do projeto.</p>
 const by=Object.fromEntries(nodes.map(n=>[n.id,n])),center=by[at]?at:nodes[0].id,E=edges.filter(e=>!sure||e.how==='observada'),level={[center]:0};let front=[center]
 for(let d=1;d<=depth;d++){const next=[];for(const e of E)for(const [a,b,s] of [[e.from,e.to,1],[e.to,e.from,-1]])if(front.includes(a)&&!(b in level)){level[b]=(level[a]===0?s:Math.sign(level[a]))*d;next.push(b)}front=next}
 const show=nodes.filter(n=>n.id in level&&(n.id===center||!kind||n.kind===kind)),cols={};for(const n of show)(cols[level[n.id]]??=[]).push(n)
 const keys=Object.keys(cols).map(Number).sort((a,b)=>a-b),pos={},max=12;let hidden=0
 keys.forEach((k,c)=>{const L=cols[k].sort((a,b)=>(deg[b.id]||0)-(deg[a.id]||0));hidden+=Math.max(0,L.length-max);L.slice(0,max).forEach((n,r)=>{pos[n.id]={x:16+c*210,y:36+r*62}})})
 const tall=Math.max(...keys.map(k=>Math.min(max,cols[k].length))),W=keys.length*210+10,H=tall*62+40;for(const k of keys){const n=Math.min(max,cols[k].length);cols[k].slice(0,max).forEach(m=>{pos[m.id].y+=(tall-n)*31})}
 const seen=E.filter(e=>pos[e.from]&&pos[e.to]),hit=text.trim().length>1?nodes.filter(n=>(n.name+' '+n.id).toLocaleLowerCase('pt-BR').includes(text.trim().toLocaleLowerCase('pt-BR'))).slice(0,8):[],kinds=[...new Set(nodes.map(n=>n.kind))].sort()
 return <div className="fluxo grafo"><nav><label>Procurar nó <input value={text} onChange={e=>find(e.target.value)}/></label><label>Tipo <select value={kind} onChange={e=>only(e.target.value)}><option value="">Todos</option>{kinds.map(k=><option key={k}>{k}</option>)}</select></label>
   <label>Distância <select value={depth} onChange={e=>reach(+e.target.value)}>{[1,2,3].map(n=><option key={n}>{n}</option>)}</select></label><label><input type="checkbox" checked={sure} onChange={e=>strict(e.target.checked)}/> Só observadas</label></nav>
  {hit.length>0&&<nav aria-label="Nós encontrados">{hit.map(n=><button type="button" key={n.id} onClick={()=>{go(n.id);find('')}}>{n.kind} · {n.name}</button>)}</nav>}
  <p role="status">No centro: <b>{by[center].name}</b> ({by[center].kind}). Origem {by[center].origin}, revisão {by[center].revision}.{hidden>0&&` ${hidden} nós fora do desenho; use os filtros.`}</p>
  <div className="fluxo-scroll" role="region" tabIndex={0} aria-label="Mapa de relações"><svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}><defs><marker id="seta-g" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L8 4L0 8z" fill="#9fb4cf"/></marker></defs>
   {keys.map((k,c)=><text key={k} x={16+c*210} y={20}>{k===0?'Centro':k<0?`Quem usa${k<-1?` · ${-k}`:''}`:`Usa${k>1?` · ${k}`:''}`}</text>)}
   {seen.map(e=>{const a=pos[e.from],b=pos[e.to],r=b.x>a.x,x1=r?a.x+170:a.x,x2=r?b.x:b.x+170,m=(x1+x2)/2;return <g key={e.id} className={e.how==='inferida'?'back':''}><title>{by[e.from].name} {e.rel} {by[e.to].name}</title><path className="edge" markerEnd="url(#seta-g)" d={a.x===b.x?`M${a.x+170} ${a.y+20}h16V${b.y+28}h-14`:`M${x1} ${a.y+23}C${m} ${a.y+23} ${m} ${b.y+23} ${x2} ${b.y+23}`}/></g>})}
   {show.filter(n=>pos[n.id]).map(n=><g key={n.id} className="node" data-on={n.id===center?'':undefined} transform={`translate(${pos[n.id].x} ${pos[n.id].y})`} tabIndex={0} role="button" aria-label={`${n.kind}: ${n.name}. Levar ao centro`} onClick={()=>go(n.id)} onKeyDown={e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();go(n.id)}}}><title>{n.kind}: {n.name}</title><rect width={170} height={46} rx={7}/><text x={10} y={19} className="kind">{n.kind}</text><text x={10} y={36}>{n.name.length>22?n.name.slice(0,21)+'…':n.name}</text></g>)}</svg></div>
  <p className="legend">Linha contínua: relação observada. Linha tracejada: relação inferida.</p>
  <details><summary>Relações em lista ({seen.length})</summary><div style={{overflowX:'auto'}} tabIndex={0} role="region" aria-label="Relações em lista"><table className="evo-table"><thead><tr>{['De','Relação','Para','Tipo','Confiança','Origem'].map(h=><th key={h} scope="col">{h}</th>)}</tr></thead>
   <tbody>{seen.map(e=><tr key={e.id}><td><button type="button" onClick={()=>go(e.from)}>{by[e.from].name}</button></td><td>{e.rel}</td><td><button type="button" onClick={()=>go(e.to)}>{by[e.to].name}</button></td><td>{e.how}</td><td>{e.confidence}</td><td>{e.origin}</td></tr>)}</tbody></table></div></details></div>
}

// ---------- Conversa: ordem de leitura igual à do tempo; quem fala e o tipo aparecem em texto ----------
function Conversa({messages,run}){
 const end=useRef(null);useEffect(()=>{if(end.current)end.current.scrollTop=end.current.scrollHeight},[messages.length])
 if(!messages.length)return <p>Nenhuma mensagem ainda.</p>
 return <ol className="conversa" ref={end} tabIndex={0} aria-label="Mensagens">{messages.map(m=><li key={m.id} data-kind={m.kind}><header><b>{m.by==='sistema'?'Aviso':m.by}</b> <span>{m.kind==='agente'?'agente · ':''}{m.at.slice(11,16)}</span></header><p>{m.gone?<em>{m.text}</em>:m.text}</p>{m.note&&<small>{m.note}</small>}{m.mine&&!m.gone&&<button type="button" onClick={()=>{if(confirm('Apagar o texto desta mensagem?'))run('remove',{id:m.id})}}>Apagar</button>}</li>)}</ol>
}
export const widgets={Kanban,Gantt,Fluxo,Cascata,Grafo,Conversa}
