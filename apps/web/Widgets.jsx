// Componentes visuais acionados por nome a partir da descrição do servidor.
import React,{useEffect,useId,useMemo,useRef,useState} from 'react'
import {AreaTexto,Botao,Caixa,Selecao} from './componentes/base.jsx'
import {Tabela as TabelaDados} from './Pecas.jsx'
import {confirmar} from './Dialogo.jsx'
import {DesenhoFluxo,EscolheCaminho,HistoriaFluxo} from './Fluxos.jsx'

// ---------- Arquivo de equipe: cola ou escolhe, vê a diferença e só então grava ----------
function ArquivoEquipe({texto,extra,rotulo,crew,run}){
 const id=useId(),[v,set]=useState(texto),[t,setT]=useState(''),[d,ver]=useState(null),[reusar,usa]=useState(true),[ocupado,wait]=useState(false),lido=useRef('')
 useEffect(()=>{set(texto);ver(null)},[texto])
 const base={yaml:v,...extra,...(extra.id?{}:{reusar})},faz=async(op,a)=>{wait(true);try{return await run(op,a)}finally{wait(false)}}
 const confere=async()=>{ver(null);const r=await faz('conferir',base);if(r){lido.current=v;ver(r)}}
 const traduz=async()=>{const r=await faz('crewai',{agentes:v,tarefas:t});if(r){set(r.texto);ver({traduzido:r.nao_traduzido,aviso:r.aviso,diferencas:[]})}}
 const novo=crew&&!d?.traduzido&&!v.startsWith('versao:')
 const area=(rot,val,mudar,n)=><div className="campo"><label htmlFor={id+n}>{rot}</label><AreaTexto id={id+n} rows={12} spellCheck={false} className="codigo" value={val} onChange={e=>{mudar(e.target.value);if(!d?.traduzido)ver(null)}}/><Caixa type="file" accept=".yaml,.yml,.txt" aria-label={'Escolher arquivo · '+rot} onChange={async e=>{const f=e.target.files[0];if(f){mudar(await f.text());ver(null)}}}/></div>
 return <details className="operacao"><summary>{rotulo}</summary>{area(novo?'agents.yaml':'Arquivo da equipe',v,set,'a')}{novo&&area('tasks.yaml',t,setT,'t')}
  {!extra.id&&!novo&&<div className="campo marcar"><label><Caixa type="checkbox" checked={reusar} onChange={e=>{usa(e.target.checked);ver(null)}}/> Usar o agente que já existe com o mesmo nome</label><p className="ajuda">Desmarcado, todos entram como agentes novos.</p></div>}
  <div className="acoes"><Botao type="button" disabled={ocupado||!v.trim()} onClick={novo?traduz:confere}>{novo?'Traduzir':'Ver o que muda'}</Botao>{d&&!d.traduzido&&!d.igual&&lido.current===v&&<Botao type="button" className="principal" disabled={ocupado} onClick={()=>faz('importar',base)}>Gravar como rascunho</Botao>}</div>
  {d&&<div role="status">{d.aviso&&<p className="atencao">{d.aviso}</p>}{d.igual&&<p>O arquivo é igual ao que está gravado.</p>}{d.diferencas.length>0&&<TabelaDados titulo="O que muda" colunas={['Onde','Campo','Antes','Depois']} linhas={d.diferencas.map(x=>[x.onde,x.campo,x.antes||'—',x.depois||'—'])}/>}{d.traduzido?.length>0&&<TabelaDados titulo="O que não foi traduzido" colunas={['Arquivo','Linha','Campo','Motivo']} linhas={d.traduzido.map(x=>[x.arquivo,x.linha,x.campo,x.motivo])}/>}{d.traduzido&&<p>O texto acima já está no formato desta plataforma. Confira o que muda antes de gravar.</p>}</div>}</details>
}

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
     <b>{c.title}</b><p>{c.note}</p>{can&&<nav>{x>0&&<Botao type="button" aria-label={`Mover ${c.title} para ${columns[x-1].name}`} onClick={()=>move(c,columns[x-1].name)}>←</Botao>}{x<columns.length-1&&<Botao type="button" aria-label={`Mover ${c.title} para ${columns[x+1].name}`} onClick={()=>move(c,columns[x+1].name)}>→</Botao>}</nav>}</div>)}</td>)}</tr>)}</tbody></table></div>
}

// ---------- Gantt: barras em dias corridos, linha de base, marcos e dependências ----------
const DAY=864e5,time=s=>Date.parse(s+'T00:00:00Z'),br=s=>s?s.split('-').reverse().join('/'):'—'
function Gantt({rows,today,off,weekdays}){
 const [scale,zoom]=useState(18)
 if(!rows.length)return <p>Inclua itens no backlog para ver o cronograma.</p>
 const all=rows.flatMap(r=>[r.start,r.finish,...(r.baseline||[])]).map(time),from=Math.min(...all)-DAY,to=Math.max(...all)+3*DAY,n=Math.round((to-from)/DAY),X=s=>Math.round((time(s)-from)/DAY)*scale,H=34,top=34,W=n*scale
 const days=[...Array(n)].map((_,i)=>new Date(from+i*DAY)),rest=d=>!weekdays.includes((d.getUTCDay()+6)%7)||off.includes(d.toISOString().slice(0,10)),at=Object.fromEntries(rows.map((r,i)=>[r.uid,i]))
 const text=r=>`${r.title}: ${br(r.start)} a ${br(r.finish)}${r.critical?' · crítica':` · folga ${r.slack} dia(s)`}${r.baseline?` · base até ${br(r.baseline[1])}`:''}`
 return <div className="gantt"><p className="legend"><i data-k="plan"/>Prevista<i data-k="crit"/>Crítica<i data-k="base"/>Linha de base<i data-k="mile"/>Marco<label>Escala <Selecao value={scale} onChange={e=>zoom(+e.target.value)}><option value={30}>Dia</option><option value={18}>Semana</option><option value={7}>Mês</option></Selecao></label></p>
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
 const [d,set]=useState(diagram),[pick,choose]=useState(null),[name,rename]=useState(''),ponta='seta'+useId().replace(/\W/g,''),drag=useRef(null),svg=useRef(null)
 useEffect(()=>{set(diagram)},[JSON.stringify(diagram)])
 const by=useMemo(()=>Object.fromEntries(d.nodes.map(n=>[n.id,n])),[d]),sel=by[pick],dirty=JSON.stringify(d)!==JSON.stringify(diagram)
 const W=Math.max(420,...d.nodes.map(n=>n.x+NW+30)),H=Math.max(180,...d.nodes.map(n=>n.y+NH+50))
 const change=(id,v)=>set(o=>({...o,nodes:o.nodes.map(n=>n.id===id?{...n,...v}:n)}))
 const step=(e,n)=>{const m={ArrowLeft:[-10,0],ArrowRight:[10,0],ArrowUp:[0,-10],ArrowDown:[0,10]}[e.key];if(m&&!readOnly){e.preventDefault();change(n.id,{x:Math.max(0,n.x+m[0]),y:Math.max(0,n.y+m[1])})}else if(e.key==='Enter'||e.key===' '){e.preventDefault();choose(n.id)}}
 const add=()=>{const id='n'+Date.now().toString(36);set(o=>({...o,nodes:[...o.nodes,{id,type:types[1]||types[0],label:'Nova etapa',x:40,y:Math.max(...o.nodes.map(n=>n.y),0)+90,...Object.fromEntries(fields.map(f=>[f.name,'']))}]}));choose(id)}
 const link=e=>{e.preventDefault();const f=new FormData(e.currentTarget),v={from:f.get('from'),to:f.get('to'),label:f.get('label')||'',back:f.has('back')};if(v.from!==v.to&&!d.edges.some(x=>x.from===v.from&&x.to===v.to&&x.label===v.label))set(o=>({...o,edges:[...o.edges,v]}));e.currentTarget.reset()}
 return <div className="fluxo"><div className="fluxo-scroll" role="region" tabIndex={0} aria-label={'Diagrama '+title}><svg ref={svg} width={W} height={H} viewBox={`0 0 ${W} ${H}`}
   onPointerMove={e=>{const g=drag.current;if(g)change(g.id,{x:Math.max(0,Math.round(g.x+e.clientX-g.px)),y:Math.max(0,Math.round(g.y+e.clientY-g.py))})}} onPointerUp={()=>{drag.current=null}} onPointerLeave={()=>{drag.current=null}}>
   <defs><marker id={ponta} viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L8 4L0 8z" fill="#9fb4cf"/></marker></defs>
   {d.edges.map((e,i)=>{const a=by[e.from],b=by[e.to];if(!a||!b)return null
    const ret=e.back||b.x<=a.x,x1=ret?a.x+NW/2:a.x+NW,y1=ret?a.y+NH:a.y+NH/2,x2=ret?b.x+NW/2:b.x,y2=ret?b.y+NH:b.y+NH/2,low=Math.max(y1,y2)+28,m=(x1+x2)/2
    return <g key={i} className={e.back?'back':''}><path className="edge" markerEnd={`url(#${ponta})`} d={ret?`M${x1} ${y1}V${low}H${x2}V${y2+2}`:`M${x1} ${y1}C${m} ${y1} ${m} ${y2} ${x2} ${y2}`}/><text x={m} y={ret?low-5:(y1+y2)/2-7} textAnchor="middle">{e.label}</text></g>})}
   {d.nodes.map(n=><g key={n.id} className="node" data-on={pick===n.id?'':undefined} transform={`translate(${n.x} ${n.y})`} tabIndex={0} role="button" aria-label={`${n.type}: ${n.label}`} aria-pressed={pick===n.id} onKeyDown={e=>step(e,n)} onClick={()=>choose(n.id)}
     onPointerDown={e=>{if(!readOnly)drag.current={id:n.id,x:n.x,y:n.y,px:e.clientX,py:e.clientY}}}><title>{n.type}: {n.label}</title>{shape(n)}<text x={NW/2} y={lines(n.label).length>1?23:31} textAnchor="middle">{lines(n.label).map((l,i)=><tspan key={i} x={NW/2} dy={i?16:0}>{l}</tspan>)}</text></g>)}
  </svg></div>
  {!readOnly&&<><nav><Botao type="button" onClick={add}>Incluir etapa</Botao>{slug&&<label>Identificador <Caixa value={name} onChange={e=>rename(e.target.value)} placeholder="ex.: revisao-de-pedido"/></label>}{states.map(s=><Botao type="button" key={s} onClick={()=>run(op,{...extra,...(slug?{slug:name}:{}),diagram:d,state:s})}>{s==='Publicado'?'Publicar':'Salvar rascunho'}</Botao>)}{dirty&&<small role="status">Alterações não salvas</small>}</nav>
  {sel&&<fieldset><legend>Etapa selecionada</legend><label>Nome <Caixa value={sel.label} maxLength={80} onChange={e=>change(sel.id,{label:e.target.value})}/></label><label>Tipo <Selecao value={sel.type} onChange={e=>change(sel.id,{type:e.target.value})}>{types.map(t=><option key={t}>{t}</option>)}</Selecao></label>
   {fields.map(f=><label key={f.name}>{f.label} <Caixa value={sel[f.name]??''} onChange={e=>change(sel.id,{[f.name]:e.target.value})}/></label>)}
   <Botao type="button" onClick={()=>{set(o=>({nodes:o.nodes.filter(n=>n.id!==sel.id),edges:o.edges.filter(e=>e.from!==sel.id&&e.to!==sel.id)}));choose(null)}}>Remover etapa</Botao></fieldset>}
  <details><summary>Ligações ({d.edges.length})</summary><ul>{d.edges.map((e,i)=><li key={i}>{by[e.from]?.label} → {by[e.to]?.label} {e.label&&`· ${e.label}`} {e.back&&'· devolução'} <Botao type="button" aria-label={`Remover ligação ${by[e.from]?.label} para ${by[e.to]?.label}`} onClick={()=>set(o=>({...o,edges:o.edges.filter((_,j)=>j!==i)}))}>Remover</Botao></li>)}</ul>
   <form className="decision" aria-label="Incluir ligação" onSubmit={link}>{[['from','De'],['to','Para']].map(([k,l])=><label key={k}>{l} <Selecao name={k} required><option value="">Selecione</option>{d.nodes.map(n=><option key={n.id} value={n.id}>{n.label}</option>)}</Selecao></label>)}<label>Texto <Caixa name="label" maxLength={40}/></label>{back&&<label><Caixa type="checkbox" name="back"/> Devolução</label>}<Botao>Incluir ligação</Botao></form></details></>}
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
 const [at,go]=useState(''),ponta='seta'+useId().replace(/\W/g,''),[text,find]=useState(''),[kind,only]=useState(''),[depth,reach]=useState(1),[sure,strict]=useState(false)
 if(!nodes.length)return <p>Nenhum nó visível. Carregue um arquivo ou leia os registros do projeto.</p>
 const by=Object.fromEntries(nodes.map(n=>[n.id,n])),center=by[at]?at:nodes[0].id,E=edges.filter(e=>!sure||e.how==='observada'),level={[center]:0};let front=[center]
 for(let d=1;d<=depth;d++){const next=[];for(const e of E)for(const [a,b,s] of [[e.from,e.to,1],[e.to,e.from,-1]])if(front.includes(a)&&!(b in level)){level[b]=(level[a]===0?s:Math.sign(level[a]))*d;next.push(b)}front=next}
 const show=nodes.filter(n=>n.id in level&&(n.id===center||!kind||n.kind===kind)),cols={};for(const n of show)(cols[level[n.id]]??=[]).push(n)
 const keys=Object.keys(cols).map(Number).sort((a,b)=>a-b),pos={},max=12;let hidden=0
 keys.forEach((k,c)=>{const L=cols[k].sort((a,b)=>(deg[b.id]||0)-(deg[a.id]||0));hidden+=Math.max(0,L.length-max);L.slice(0,max).forEach((n,r)=>{pos[n.id]={x:16+c*210,y:36+r*62}})})
 const tall=Math.max(...keys.map(k=>Math.min(max,cols[k].length))),W=keys.length*210+10,H=tall*62+40;for(const k of keys){const n=Math.min(max,cols[k].length);cols[k].slice(0,max).forEach(m=>{pos[m.id].y+=(tall-n)*31})}
 const seen=E.filter(e=>pos[e.from]&&pos[e.to]),found=text.trim().length>1?nodes.filter(n=>(!kind||n.kind===kind)&&(n.name+' '+n.id).toLocaleLowerCase('pt-BR').includes(text.trim().toLocaleLowerCase('pt-BR'))):[],hit=found.slice(0,8),kinds=[...new Set(nodes.map(n=>n.kind))].sort()
 return <div className="fluxo grafo"><nav><label>Procurar nó <Caixa value={text} onChange={e=>find(e.target.value)}/></label><label>Tipo <Selecao value={kind} onChange={e=>only(e.target.value)}><option value="">Todos</option>{kinds.map(k=><option key={k}>{k}</option>)}</Selecao></label>
   <label>Distância <Selecao value={depth} onChange={e=>reach(+e.target.value)}>{[1,2,3].map(n=><option key={n}>{n}</option>)}</Selecao></label><label><Caixa type="checkbox" checked={sure} onChange={e=>strict(e.target.checked)}/> Só observadas</label></nav>
  {hit.length>0&&<nav aria-label="Nós encontrados">{hit.map(n=><Botao type="button" key={n.id} onClick={()=>{go(n.id);find('')}}>{n.kind} · {n.name}</Botao>)}</nav>}
  {found.length>hit.length&&<p>Mais {found.length-hit.length} resultados. Escolha o tipo ou escreva mais.</p>}
  <p role="status">No centro: <b>{by[center].name}</b> ({by[center].kind}). Origem {by[center].origin}, revisão {by[center].revision}.{hidden>0&&` ${hidden} nós fora do desenho; use os filtros.`}</p>
  <div className="fluxo-scroll" role="region" tabIndex={0} aria-label="Mapa de relações"><svg width={W} height={H} viewBox={`0 0 ${W} ${H}`}><defs><marker id={ponta} viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L8 4L0 8z" fill="#9fb4cf"/></marker></defs>
   {keys.map((k,c)=><text key={k} x={16+c*210} y={20}>{k===0?'Centro':k<0?`Quem usa${k<-1?` · ${-k}`:''}`:`Usa${k>1?` · ${k}`:''}`}</text>)}
   {seen.map(e=>{const a=pos[e.from],b=pos[e.to],r=b.x>a.x,x1=r?a.x+170:a.x,x2=r?b.x:b.x+170,m=(x1+x2)/2;return <g key={e.id} className={e.how==='inferida'?'back':''}><title>{by[e.from].name} {e.rel} {by[e.to].name}</title><path className="edge" markerEnd={`url(#${ponta})`} d={a.x===b.x?`M${a.x+170} ${a.y+20}h16V${b.y+28}h-14`:`M${x1} ${a.y+23}C${m} ${a.y+23} ${m} ${b.y+23} ${x2} ${b.y+23}`}/></g>})}
   {show.filter(n=>pos[n.id]).map(n=><g key={n.id} className="node" data-on={n.id===center?'':undefined} transform={`translate(${pos[n.id].x} ${pos[n.id].y})`} tabIndex={0} role="button" aria-label={`${n.kind}: ${n.name}. Levar ao centro`} onClick={()=>go(n.id)} onKeyDown={e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();go(n.id)}}}><title>{n.kind}: {n.name}</title><rect width={170} height={46} rx={7}/><text x={10} y={19} className="kind">{n.kind}</text><text x={10} y={36}>{n.name.length>22?n.name.slice(0,21)+'…':n.name}</text></g>)}</svg></div>
  <p className="legend">Linha contínua: relação observada. Linha tracejada: relação inferida.</p>
  <details><summary>Relações em lista ({seen.length})</summary><div style={{overflowX:'auto'}} tabIndex={0} role="region" aria-label="Relações em lista"><table className="evo-table"><thead><tr>{['De','Relação','Para','Tipo','Confiança','Origem'].map(h=><th key={h} scope="col">{h}</th>)}</tr></thead>
   <tbody>{seen.map(e=><tr key={e.id}><td><Botao type="button" onClick={()=>go(e.from)}>{by[e.from].name}</Botao></td><td>{e.rel}</td><td><Botao type="button" onClick={()=>go(e.to)}>{by[e.to].name}</Botao></td><td>{e.how}</td><td>{e.confidence}</td><td>{e.origin}</td></tr>)}</tbody></table></div></details></div>
}

// ---------- Conversa: ordem de leitura igual à do tempo; quem fala e o tipo aparecem em texto ----------
function Conversa({messages,run}){
 const end=useRef(null);useEffect(()=>{if(end.current)end.current.scrollTop=end.current.scrollHeight},[messages.length])
 if(!messages.length)return <p>Nenhuma mensagem ainda.</p>
 return <ol className="conversa" ref={end} tabIndex={0} aria-label="Mensagens">{messages.map(m=><li key={m.id} data-kind={m.kind}><header><b>{m.by==='sistema'?'Aviso':m.by}</b> <span>{m.kind==='agente'?'agente · ':''}{m.at.slice(11,16)}</span></header><p>{m.gone?<em>{m.text}</em>:m.text}</p>{m.note&&<small>{m.note}</small>}{m.mine&&!m.gone&&<Botao type="button" onClick={async()=>{if(await confirmar({titulo:'Apagar a mensagem?',texto:'O texto some para todo mundo. Fica só o aviso de que havia uma mensagem.',botao:'Apagar mensagem',perigo:true}))run('remove',{id:m.id})}}>Apagar</Botao>}</li>)}</ol>
}
// ---------- Gráfico: barras ou linha com o valor escrito; a tabela traz os mesmos números ----------
const pt=v=>v===null||v===undefined?'sem dado':typeof v==='number'?v.toLocaleString('pt-BR',{maximumFractionDigits:2}):String(v)
function Tabela({d,pick}){
 return <div style={{overflowX:'auto'}} tabIndex={0} role="region" aria-label={'Tabela '+d.title}><table className="evo-table"><thead><tr>{d.columns.map(c=><th key={c} scope="col">{c}</th>)}</tr></thead>
  <tbody>{d.rows.length?d.rows.map((r,i)=><tr key={i}>{r.map((v,j)=><td key={j}>{j===0&&pick&&d.dims?<Botao type="button" onClick={()=>pick(r.slice(0,d.dims))}>{pt(v)}</Botao>:pt(v)}</td>)}</tr>):<tr><td colSpan={d.columns.length}>Sem dados neste período.</td></tr>}
  {d.total&&d.rows.length>0&&<tr className="soma">{d.total.map((v,j)=><td key={j}>{pt(v)}</td>)}</tr>}</tbody></table></div>
}
function Grafico({d}){
 const n=d.dims,L=d.rows.filter(r=>typeof r[n]==='number').slice(0,30),top=Math.max(...L.map(r=>Math.abs(r[n])),1e-9)
 if(!L.length)return null
 if(d.chart==='linha'){const W=360,H=120,X=i=>10+i*(W-20)/Math.max(1,L.length-1),Y=v=>H-18-Math.max(0,v)/top*(H-36);return <svg className="linha" viewBox={`0 0 ${W} ${H}`} role="img" aria-label={`${d.columns[n]}: de ${pt(L[0][n])} a ${pt(L.at(-1)[n])}, máximo ${pt(top)}`}><path d={L.map((r,i)=>`${i?'L':'M'}${X(i)} ${Y(r[n])}`).join('')}/>{L.map((r,i)=><circle key={i} cx={X(i)} cy={Y(r[n])} r={3}><title>{r[0]}: {pt(r[n])}</title></circle>)}<text x={10} y={H-3}>{L[0][0]}</text>{L.length>1&&<text x={W-10} y={H-3} textAnchor="end">{L.at(-1)[0]}</text>}<text x={W-10} y={12} textAnchor="end">máx. {pt(top)}</text></svg>}
 return <ol className="barras" aria-label={d.columns[n]}>{L.slice(0,10).map((r,i)=><li key={i}><span>{r.slice(0,n).join(' · ')||d.columns[n]}</span><i aria-hidden="true"><b style={{width:Math.abs(r[n])/top*100+'%'}}/></i><span>{pt(r[n])}</span></li>)}</ol>
}
function Quadro({w,pick}){
 if(w.error)return <p>{w.error}</p>
 const n=w.dims,v=w.total||w.rows[0]||[]
 return <>{w.chart==='indicador'?<div className="indicadores">{w.columns.slice(n).map((c,i)=><p key={c}><b>{pt(v[n+i])}</b><span>{c}</span></p>)}</div>:w.chart!=='nenhum'?<><p className="nota">{w.columns[n]}</p><Grafico d={w}/></>:null}
  {w.chart==='nenhum'?<Tabela d={w} pick={pick}/>:n>0&&<details><summary>Ver números</summary><Tabela d={w} pick={pick}/></details>}
  <p className="nota">{w.sample} registros · {w.updated}{w.filtered?'':' · sem filtro de período'}{Object.keys(w.missing).length>0&&' · vazios: '+Object.entries(w.missing).map(([k,n])=>`${k} ${n}`).join(', ')}{w.cut&&` · ${w.rows.length} de ${w.groups} grupos`}</p></>
}
// ---------- Painel: arrastar ou usar os botões; no modo TV não há detalhamento nem edição ----------
function Painel({id,title,rev,widgets:W,days,tv,panels,can,run}){
 const [over,hover]=useState(null),go=a=>run('list',{panel:id,days,tv,...a}),keep=useRef(go);keep.current=go
 useEffect(()=>{if(!tv)return;const t=setInterval(()=>keep.current({}),60000),k=e=>{if(e.key==='Escape')keep.current({tv:false})};addEventListener('keydown',k);return()=>{clearInterval(t);removeEventListener('keydown',k)}},[tv])
 const move=(w,a)=>run('panel_move',{id,rev,widget:w.id,...a})
 return <div className="painel" data-tv={tv?'':undefined}><header><h3>{title}</h3><nav>{!tv&&panels.length>1&&<label>Painel <Selecao value={id} onChange={e=>go({panel:e.target.value})}>{panels.map(p=><option key={p.id} value={p.id}>{p.name}</option>)}</Selecao></label>}
   <label>Período <Selecao value={days} onChange={e=>go({days:+e.target.value})}>{[[0,'Tudo'],[7,'7 dias'],[30,'30 dias'],[90,'90 dias'],[365,'1 ano']].map(([v,t])=><option key={v} value={v}>{t}</option>)}</Selecao></label>
   <Botao type="button" onClick={()=>go({})}>Atualizar</Botao><Botao type="button" onClick={()=>go({tv:!tv})}>{tv?'Sair do modo TV':'Modo TV'}</Botao></nav></header>
  <div className="grade">{W.map((w,i)=><section key={w.id} aria-label={w.title} data-w={w.width} data-over={over===i?'':undefined} draggable={can} onDragStart={e=>e.dataTransfer.setData('text/plain',w.id)} onDragOver={e=>{if(can){e.preventDefault();hover(i)}}} onDragLeave={()=>hover(null)} onDrop={e=>{e.preventDefault();hover(null);const m=W.find(k=>k.id===e.dataTransfer.getData('text/plain'));if(can&&m&&m.id!==w.id)move(m,{to:i})}}>
   <h4>{w.title}</h4><Quadro w={w} pick={tv?null:g=>run('drill',{id:w.report,block:w.block,group:g,days})}/>
   {can&&<nav aria-label={'Organizar '+w.title}><Botao type="button" disabled={!i} aria-label={'Mover antes: '+w.title} onClick={()=>move(w,{to:i-1})}>←</Botao><Botao type="button" disabled={i===W.length-1} aria-label={'Mover depois: '+w.title} onClick={()=>move(w,{to:i+1})}>→</Botao><Botao type="button" aria-label={'Mudar largura: '+w.title} onClick={()=>move(w,{to:i,width:w.width%3+1})}>Largura {w.width}</Botao></nav>}</section>)}</div></div>
}
function NovoPainel({blocks,run}){
 const [name,set]=useState(''),[pick,choose]=useState([])
 return <form className="decision" aria-label="Novo painel" onSubmit={e=>{e.preventDefault();run('panel_save',{name,widgets:pick.map(p=>({report:p.split('#')[0],block:+p.split('#')[1],width:1}))})}}><label>Nome do painel<Caixa required minLength={3} value={name} onChange={e=>set(e.target.value)}/></label>
  <fieldset><legend>Quadros</legend>{blocks.map(b=><label key={b.id}><Caixa type="checkbox" checked={pick.includes(b.id)} onChange={e=>choose(p=>e.target.checked?[...p,b.id]:p.filter(x=>x!==b.id))}/> {b.name}</label>)}</fieldset><Botao disabled={!pick.length}>Criar painel</Botao></form>
}
// ---------- Construtor: listas fechadas; a validação e o acesso ficam no servidor ----------
const novo=(k,S)=>({title:S[k].label,source:k,join:'',dims:[],measures:[{name:'Quantidade',expr:'contagem()'}],filters:[],pivot:'',chart:'barras',total:true,limit:50})
function Construtor({sources:S,ops,charts,grains,reports,run}){
 const first=Object.keys(S)[0],[d,set]=useState({title:'',header:'',footer:'',logo:true,landscape:false,blocks:[novo(first,S)]}),[id,pick]=useState(''),[n,go]=useState(0)
 const b=d.blocks[n]||d.blocks[0],cols=[...S[b.source].columns,...(b.join?S[b.join].columns.filter(c=>!S[b.source].columns.some(k=>k.name===c.name)):[])],by=Object.fromEntries(cols.map(c=>[c.name,c]))
 const top=v=>set(o=>({...o,...v})),put=v=>set(o=>({...o,blocks:o.blocks.map((k,i)=>i===n?{...k,...v}:k)})),edit=(key,i,v)=>put({[key]:b[key].map((k,j)=>j===i?{...k,...v}:k)}),drop=(key,i)=>put({[key]:b[key].filter((_,j)=>j!==i)})
 const Col=({value,set:s,label,only})=><label>{label}<Selecao value={value} onChange={e=>s(e.target.value)}>{cols.filter(c=>!only||c.type===only).map(c=><option key={c.name} value={c.name}>{c.label}</option>)}</Selecao></label>
 return <div className="construtor"><fieldset><legend>Relatório</legend>{reports.length>0&&<label>Abrir<Selecao value={id} onChange={e=>{const r=reports.find(k=>k.id===e.target.value);pick(e.target.value);go(0);if(r)set(structuredClone(r.definition))}}><option value="">Novo relatório</option>{reports.map(r=><option key={r.id} value={r.id}>{r.name}</option>)}</Selecao></label>}
   <label>Título do relatório<Caixa value={d.title} onChange={e=>top({title:e.target.value})}/></label><label>Cabeçalho<Caixa value={d.header} onChange={e=>top({header:e.target.value})}/></label><label>Rodapé<Caixa value={d.footer} onChange={e=>top({footer:e.target.value})}/></label><label><Caixa type="checkbox" checked={d.logo} onChange={e=>top({logo:e.target.checked})}/> Mostrar logotipo</label><label><Caixa type="checkbox" checked={d.landscape} onChange={e=>top({landscape:e.target.checked})}/> Página deitada</label></fieldset>
  <nav aria-label="Blocos">{d.blocks.map((k,i)=><Botao type="button" key={i} aria-pressed={i===n} onClick={()=>go(i)}>{i+1}. {k.title}</Botao>)}{d.blocks.length<6&&<Botao type="button" onClick={()=>{set(o=>({...o,blocks:[...o.blocks,novo(first,S)]}));go(d.blocks.length)}}>Novo bloco</Botao>}{d.blocks.length>1&&<Botao type="button" onClick={()=>{set(o=>({...o,blocks:o.blocks.filter((_,i)=>i!==n)}));go(0)}}>Remover bloco</Botao>}</nav>
  <fieldset><legend>Dados</legend><label>Fonte<Selecao value={b.source} onChange={e=>put(novo(e.target.value,S))}>{Object.entries(S).map(([k,s])=><option key={k} value={k}>{s.label}</option>)}</Selecao></label>{S[b.source].joins.length>0&&<label>Relacionar com<Selecao value={b.join} onChange={e=>put({join:e.target.value,dims:[],filters:[],pivot:''})}><option value="">Nenhuma</option>{S[b.source].joins.map(k=><option key={k} value={k}>{S[k].label}</option>)}</Selecao></label>}<label>Título do bloco<Caixa value={b.title} onChange={e=>put({title:e.target.value})}/></label></fieldset>
  <fieldset><legend>Agrupar por</legend>{b.dims.map((g,i)=><div key={i}>{Col({label:'Grupo '+(i+1),value:g.col,set:v=>edit('dims',i,{col:v,grain:by[v].type==='data'?'dia':''})})}{by[g.col]?.type==='data'&&<label>Período<Selecao value={g.grain} onChange={e=>edit('dims',i,{grain:e.target.value})}>{grains.map(k=><option key={k}>{k}</option>)}</Selecao></label>}<Botao type="button" onClick={()=>drop('dims',i)}>Remover grupo {i+1}</Botao></div>)}{b.dims.length<4&&<Botao type="button" onClick={()=>put({dims:[...b.dims,{col:cols.find(c=>c.type==='texto').name,grain:''}]})}>Incluir grupo</Botao>}
   {b.dims.length>0&&<label>Colunas da tabela dinâmica<Selecao value={b.pivot} onChange={e=>put({pivot:e.target.value})}><option value="">Não usar</option>{cols.filter(c=>c.type==='texto'&&!b.dims.some(g=>g.col===c.name)).map(c=><option key={c.name} value={c.name}>{c.label}</option>)}</Selecao></label>}</fieldset>
  <fieldset><legend>Cálculos</legend>{b.measures.map((m,i)=><div key={i}><label>Nome do cálculo {i+1}<Caixa value={m.name} onChange={e=>edit('measures',i,{name:e.target.value})}/></label><label>Fórmula {i+1}<Caixa value={m.expr} onChange={e=>edit('measures',i,{expr:e.target.value})}/></label>{b.measures.length>1&&<Botao type="button" onClick={()=>drop('measures',i)}>Remover cálculo {i+1}</Botao>}</div>)}{b.measures.length<8&&<Botao type="button" onClick={()=>put({measures:[...b.measures,{name:'Cálculo '+(b.measures.length+1),expr:'contagem()'}]})}>Incluir cálculo</Botao>}
   <details><summary>Funções e colunas</summary><p>contagem(), distintos(coluna), preenchidos(coluna), contar_se(coluna,'valor'), soma, media, mediana, p95, minimo e maximo. Aceita + - * / e parênteses.</p><p>{cols.map(c=>`${c.name} (${c.type})`).join(', ')}</p></details></fieldset>
  <fieldset><legend>Filtros</legend>{b.filters.map((f,i)=><div key={i}>{Col({label:'Coluna do filtro '+(i+1),value:f.col,set:v=>edit('filters',i,{col:v})})}<label>Condição<Selecao value={f.op} onChange={e=>edit('filters',i,{op:e.target.value})}>{ops.map(o=><option key={o}>{o}</option>)}</Selecao></label>{!['preenchido','vazio'].includes(f.op)&&<label>Valor<Caixa value={f.value} onChange={e=>edit('filters',i,{value:e.target.value})}/></label>}<Botao type="button" onClick={()=>drop('filters',i)}>Remover filtro {i+1}</Botao></div>)}{b.filters.length<8&&<Botao type="button" onClick={()=>put({filters:[...b.filters,{col:cols[0].name,op:'igual',value:''}]})}>Incluir filtro</Botao>}</fieldset>
  <fieldset><legend>Aparência</legend><label>Gráfico<Selecao value={b.chart} onChange={e=>put({chart:e.target.value})}>{charts.map(k=><option key={k}>{k}</option>)}</Selecao></label><label><Caixa type="checkbox" checked={b.total} onChange={e=>put({total:e.target.checked})}/> Mostrar total</label></fieldset>
  <nav><Botao type="button" onClick={()=>run('preview',{definition:d})}>Ver prévia</Botao><Botao type="button" onClick={async()=>{const r=await run('save_report',{definition:d,...(id?{id}:{})});if(r)pick(r.id)}}>{id?'Gravar nova versão':'Gravar relatório'}</Botao></nav></div>
}
export const widgets={ArquivoEquipe,Painel,NovoPainel,Construtor,Kanban,Gantt,Fluxo,Cascata,Grafo,Conversa,DesenhoFluxo,EscolheCaminho,HistoriaFluxo}
