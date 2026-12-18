import React,{useState,useEffect,useRef} from 'react'
import Admin from './Admin.jsx'
import './office.css'

const states=['Livre','Lendo','Planejando','Programando','Testando','Conversando','Bloqueado','Esperando humano','Pausado','Falha','Desconectado','Esperando fila']
const colors=['#99dcc5','#b0cdfd','#eac78a','#98ecd8','#b9d4ff','#d8b6fc','#ffac9e','#ffc989','#e7d4ae','#ff988d','#c5cedc','#bdd1e5']
function Desk({a,open,list}){
 const color=colors[states.indexOf(a.state)]
 return <button className="desk" data-state={a.state} onClick={()=>open(a.id)} aria-label={a.name+' · '+a.state}>
  {!list&&<svg viewBox="0 0 144 104" aria-hidden="true">
   <rect x="13" y="12" width="118" height="59" rx="9" fill="#111e2f"/>
   <rect x="13" y="8" width="118" height="56" rx="8" fill="#d7b69a"/>
   <rect x="53" y="18" width="38" height="15" rx="4" fill="#52657c"/>
   <rect x="43" y="12" width="58" height="15" rx="4" fill="#132436"/>
   <path d="M49 22H95" stroke={color} strokeWidth="3"/>
   <rect x="48" y="38" width="48" height="15" rx="4" fill="#30455b"/>
   <path d="M52 43H92M52 48H92" stroke="#a3bacd" strokeDasharray="3 2"/>
   <circle cx="28" cy="24" r="9" fill="#f4eee0"/><circle cx="28" cy="24" r="6" fill="#815038"/>
   <path d="M110 40h14v16h-14z" fill="#fff2d5"/>
   <rect x="45" y="65" width="54" height="36" rx="15" fill="#0e1a28"/>
   <g className="person"><path d="M44 72Q72 45 100 72L93 90H51Z" fill={color}/>
   <g className="hands" fill="#e2aa80"><circle cx="51" cy="53" r="7"/><circle cx="93" cy="53" r="7"/></g>
   <circle cx="72" cy="69" r="19" fill="#e2aa80"/>
   <path d="M53 69Q50 51 67 54Q88 42 91 67Q89 89 69 88Q53 86 53 69" fill={'hsl('+parseInt(a.id.slice(0,4),16)%360+' 32% 24%)'}/>
   <path d="M52 69Q72 35 92 69" stroke={color} strokeWidth="4" fill="none"/>
   </g>
  </svg>}
  <strong>{a.name}</strong><span style={{color}}>{a.state}</span>{a.message&&<small>{a.message}</small>}
 </button>
}
function Clock({time,zone}){
 const value=new Intl.DateTimeFormat('pt-BR',{timeZone:zone,timeStyle:'medium',hour12:false}).format(time)
 const [h,m,s]=value.split(':').map(Number)
 return <div className="wall"><svg width="64" height="64" viewBox="-32 -32 64 64" aria-hidden="true">
  <circle r="29" fill="#edf6f7" stroke="#83ddcb" strokeWidth="3"/>
  {Array.from({length:12},(_,i)=><path key={i} d="M0 -24V-21" transform={'rotate('+i*30+')'} stroke="#172438"/>)}
  {[30*h+m/2,m*6,s*6].map((angle,i)=><line key={i} x1="0" y1="2" x2="0" y2={-13-i*5} stroke={i===2?'#cb462f':'#13283c'} strokeWidth={3-i} transform={'rotate('+angle+')'}/>)}
 </svg><strong>{value}</strong></div>
}
export default function Office({post,session,rows,online}){
 const [data,set]=useState(null),[query,search]=useState(''),[sector,focus]=useState(''),[state,filter]=useState('')
 const [list,view]=useState(false),[zoom,scale]=useState(1),[page,go]=useState(0),[selected,open]=useState('')
 const [mode,choose]=useState('Ao vivo'),[at,seek]=useState(0),[zone,timezone]=useState('America/Sao_Paulo')
 const [time,tick]=useState(Date.now()),[error,fail]=useState(''),[tool,configure]=useState('')
 const map=useRef(null)
 const [departed,depart]=useState('')
 const previous=useRef([])
 useEffect(()=>{
  if(!data)return
  const gone=previous.current.find(a=>!data.people.some(b=>b.id===a.id))
  previous.current=data.people
  if(gone)depart(gone.name)
 },[data])
 useEffect(()=>{
  if(!departed)return
  const t=setTimeout(()=>depart(''),1400)
  return ()=>clearTimeout(t)
 },[departed])
 const request=(area,op='list',args={},expected=0)=>post('admin/'+session.project,{area,op,args,expected},session.csrf)
 const last=rows.at(-1)?.seq
 useEffect(()=>{
  if(!online||mode!=='Ao vivo')return
  let alive=true
  request('Fábrica ao vivo').then(d=>{if(alive){set(d);fail('')}}).catch(e=>{if(alive)fail(e.message)})
  return ()=>{alive=false}
 },[last,online,mode,session])
 useEffect(()=>{
  if(!online||!data||error)return
  const offset=data.clock*1000-Date.now()
  tick(Date.now()+offset)
  const timer=setInterval(()=>tick(Date.now()+offset),1000)
  return ()=>clearInterval(timer)
 },[online,data,error])
 if(!data)return <p role="status">{error||'Carregando escritório…'}</p>
 const people=mode==='Demonstração'?Array.from({length:100},(_,i)=>({id:(i*311+1).toString(16).padStart(4,'0'),name:'Exemplo '+(i+1),area:['Engenharia','Qualidade','Produto','Operações'][i%4],state:'Livre',jobs:[],history:[]})):data.people
 const areas=[...new Set(people.map(x=>x.area))]
 const visible=people.filter(a=>(!sector||a.area===sector)&&(!state||state===a.state)&&(a.name+' '+a.function).toLowerCase().includes(query.toLowerCase()))
 const chunk=visible.slice(page*12,page*12+12)
 const person=people.find(a=>a.id===selected)
 const frozen=!online||!!error
 const reset=()=>{go(0);open('')}
 async function disable(e){
  e.preventDefault()
  const target=new FormData(e.currentTarget).get('target')
  if(!confirm('Inativar '+person.name+' e transferir '+person.jobs.length+' tarefa(s)?'))return
  try{
   await request('Pessoas e agentes','disable',{id:person.id,target},data.version)
   set(await request('Fábrica ao vivo'));open('')
  }catch(e){fail(e.message)}
 }
 return <div className={'office '+(frozen?'freeze':'')}>
  <header><div><small>{mode.toUpperCase()}</small><h2>Fábrica ao vivo</h2></div><Clock time={time} zone={zone}/></header>
  <p role="status">{frozen?'Desconectado · quadro congelado':'Sincronizado'} · Última atualização {new Date(data.clock*1000).toLocaleTimeString('pt-BR')} {error}</p>
  <nav><label>Exibição<select value={mode} onChange={e=>{choose(e.target.value);reset();focus('');configure('')}}>{['Ao vivo','Demonstração','Reprodução histórica'].map(x=><option key={x}>{x}</option>)}</select></label>
   <label>Fuso IANA<select value={zone} onChange={e=>timezone(e.target.value)}>{['UTC',...Intl.supportedValuesOf('timeZone')].map(x=><option key={x}>{x}</option>)}</select></label>
  </nav>
  {mode==='Reprodução histórica'?<><label>Evento<input type="range" min="0" max={Math.max(0,rows.length-1)} value={at} onChange={e=>seek(+e.target.value)}/></label><p>{rows[at]?.utc} · {rows[at]?.code} · {rows[at]?.summary||'Sem eventos'}</p></>:<>
  <nav><input aria-label="Buscar agente" placeholder="Buscar agente" value={query} onChange={e=>{search(e.target.value);reset()}}/>
   <label>Estado<select value={state} onChange={e=>{filter(e.target.value);reset()}}><option value="">Todos</option>{states.map(x=><option key={x}>{x}</option>)}</select></label>
   <button onClick={()=>view(!list)}>{list?'Ver salas':'Modo lista'}</button>
   <button aria-label="Ampliar" onClick={()=>scale(Math.min(2,zoom+.2))}>＋</button>
   <button aria-label="Reduzir" onClick={()=>scale(Math.max(.6,zoom-.2))}>−</button>
  </nav>
  <nav><button onClick={()=>{focus('');scale(1);reset();search('');filter('')}}>Mapa geral</button>{areas.map(x=><button key={x} aria-pressed={x===sector} onClick={()=>{focus(x);reset()}}>{x}</button>)}</nav>
  {departed&&mode==='Ao vivo'&&<div className="leaving" role="status">{departed} · saída confirmada</div>}
  <div className="plan" tabIndex="0" aria-label="Mapa navegável" ref={map} onKeyDown={e=>{if(e.key.startsWith('Arrow')){e.preventDefault();map.current.scrollBy(({ArrowRight:[100,0],ArrowLeft:[-100,0],ArrowDown:[0,100],ArrowUp:[0,-100]})[e.key][0],({ArrowRight:0,ArrowLeft:0,ArrowDown:100,ArrowUp:-100})[e.key])}}}>
   <div className={list?'listing':'rooms'} style={{zoom}}>
    {areas.map(area=>{const room=chunk.filter(x=>x.area===area)
     return room.length?<div className="room" key={area}><h4>{area}</h4>{room.map(a=><Desk key={a.id} {...{a,open,list}}/>)}</div>:null})}
    {!chunk.length&&<p>Sem agentes neste recorte.</p>}
   </div>
  </div>
  <nav><button disabled={!page} onClick={()=>go(page-1)}>Anterior</button>{visible.length} agentes · página {page+1}<button disabled={(page+1)*12>=visible.length} onClick={()=>go(page+1)}>Próxima</button></nav>
  <details><summary>Legenda</summary>{states.map((s,i)=><span key={s} style={{color:colors[i]}}>● {s}</span>)}</details>
  {person&&<aside className="sheet"><button onClick={()=>open('')}>Fechar ficha</button><h3>{person.name}</h3>
   <p>{person.function} · {person.human} · {person.state}</p>
   <p>Ferramenta {person.tool||'nenhuma'} · Habilidades {person.skills} · Modelo {person.model}</p>
   <p>Prazo {person.deadline?new Date(person.deadline*1000).toLocaleString('pt-BR'):'não definido'}</p>
   {person.history.map((j,i)=><p key={i}>{j.code} v{j.version} · {j.state}</p>)}
   {mode==='Ao vivo'&&data.canEdit&&<form onSubmit={disable}>
    <label>Transferir {person.jobs.length} tarefa(s)<select name="target" required={!!person.jobs.length}><option value="">Sem destino</option>{people.filter(x=>x.function===person.function&&x.level===person.level&&x.id!==person.id).map(x=><option key={x.id} value={x.id}>{x.name}</option>)}</select></label>
    <button disabled={frozen}>Inativar</button>
   </form>}
  </aside>}
  {mode==='Ao vivo'&&<>
   <h3>Fila · próximo trabalho {data.work.find(j=>j.state==='fila')?.code||'nenhum'}</h3>
   {data.work.map(j=><p key={j.id}>{j.code} · {j.specialty} · {j.state} · {Math.max(0,Math.floor((time-Date.parse(j.available))/1000))} s</p>)}
   {data.demands.map(d=><p key={d.code}>{d.code} · {d.state} · {Math.max(0,Math.floor((time-Date.parse(d.utc))/60000))} min · {d.reason}</p>)}
   {data.canEdit&&<nav>{['Estrutura','Pessoas e agentes','Designer','Biblioteca'].map(k=><button key={k} onClick={()=>configure(tool===k?'':k)}>{k}</button>)}</nav>}
   {tool&&<Admin key={tool} {...{post,session}} initial={tool}/>}
  </>}
  </>}
 </div>
}
