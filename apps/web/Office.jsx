import React,{useState,useEffect,useRef} from 'react'
import Modulo from './Modulo.jsx'
import {confirmar} from './Dialogo.jsx'
import {Dados} from './Pecas.jsx'
import {Colecao,Item,Tela} from './Colecao.jsx'
import {zone as fuso} from './metrics.mjs'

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
  <strong>{a.name}</strong><span><i className="ponto" style={{background:color}}/>{a.state}</span>{a.message&&<small>{a.message}</small>}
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
 const [mode,choose]=useState('Ao vivo'),[at,seek]=useState(0),[zone,timezone]=useState(fuso)
 const [time,tick]=useState(Date.now()),[error,fail]=useState(''),[tool,configure]=useState('')
 const map=useRef(null),gesture=useRef(null)
 const [mobile,rotate]=useState(()=>matchMedia('(max-width:650px) and (orientation:portrait)').matches)
 const [expanded,expand]=useState(false),[motion,reduce]=useState(false)
 useEffect(()=>{
  const media=matchMedia('(max-width:650px) and (orientation:portrait)')
  const update=()=>rotate(media.matches)
  media.addEventListener('change',update)
  return ()=>media.removeEventListener('change',update)
 },[])
 useEffect(()=>{
  const node=map.current
  if(!node)return
  const observer=new IntersectionObserver(entries=>entries.forEach(e=>e.target.classList.toggle('freeze',!e.isIntersecting)))
  node.querySelectorAll('.desk').forEach(d=>observer.observe(d))
  function distance(e){const [a,b]=e.touches;return Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY)}
  function pinch(e){
    if(e.touches.length!==2){gesture.current=null;return}
    e.preventDefault()
    if(!gesture.current)gesture.current={d:Math.max(distance(e),1),zoom}
    scale(Math.min(2,Math.max(.6,gesture.current.zoom*distance(e)/gesture.current.d)))
  }
  node.addEventListener('touchmove',pinch,{passive:false})
  node.addEventListener('touchend',pinch)
  return ()=>{observer.disconnect();node.removeEventListener('touchmove',pinch);node.removeEventListener('touchend',pinch)}
 },[page,mode,data,query,sector,state,list,zoom])
 async function display(){
   try{
     await post('display/'+session.project,{mode},session.csrf)
     location.replace('/?tv')
   }catch(e){fail(e.message)}
 }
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
 // O mapa precisa de todos os agentes. O servidor entrega cem por vez.
 async function ler(){
  const d=await request('Fábrica ao vivo')
  for(let pagina=2;d.people.length<(d.cortes?.people||0);pagina++){const r=await request('Fábrica ao vivo','colecao',{caminho:['people'],pagina,tamanho:100});if(!r.itens.length)break;d.people.push(...r.itens)}
  return d
 }
 const last=rows.at(-1)?.seq
 useEffect(()=>{
  if(!online||mode!=='Ao vivo')return
  let alive=true
  ler().then(d=>{if(alive){set(d);fail('')}}).catch(e=>{if(alive)fail(e.message)})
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
 const people=mode==='Demonstração'?data.demo:data.people
 const areas=[...new Set(people.map(x=>x.area))]
 const visible=people.filter(a=>(!sector||a.area===sector)&&(!state||state===a.state)&&(a.name+' '+a.function).toLowerCase().includes(query.toLowerCase()))
 const chunk=visible.slice(page*12,page*12+12)
 const person=people.find(a=>a.id===selected)
 const frozen=!online||!!error
 const reset=()=>{go(0);open('')}
 async function disable(e){
  e.preventDefault()
  const target=new FormData(e.currentTarget).get('target')
  if(!await confirmar({titulo:'Inativar '+person.name+'?',texto:`${person.jobs.length} tarefa(s) passam para o agente escolhido. ${person.name} deixa de receber trabalho.`,botao:'Inativar',perigo:true}))return
  try{
   await request('Pessoas e agentes','disable',{id:person.id,target},data.version)
   set(await ler());open('')
  }catch(e){fail(e.message)}
 }
 return <div className={'office '+(frozen||motion?'freeze':'')}>
  <header><div><h2>Fábrica ao vivo</h2><p>{mode==='Ao vivo'?'Quem está trabalhando agora e no quê.':mode==='Demonstração'?'Agentes de exemplo. Nada aqui é real.':'Volte no tempo, um evento por vez.'}</p></div><Clock time={time} zone={zone}/></header>
  <p role="status">{frozen?'Desconectado · quadro congelado':'Sincronizado'} · Última atualização {new Date(data.clock*1000).toLocaleTimeString('pt-BR',{timeZone:zone})} {error}</p>
  <nav><label>Exibição<select value={mode} onChange={e=>{choose(e.target.value);reset();focus('');configure('')}}>{['Ao vivo','Demonstração','Reprodução histórica'].map(x=><option key={x}>{x}</option>)}</select></label>
   <label>Fuso horário<select value={zone} onChange={e=>timezone(e.target.value)}>{['UTC',...Intl.supportedValuesOf('timeZone')].map(x=><option key={x}>{x}</option>)}</select></label>
  </nav>
  {mode==='Reprodução histórica'?<><label>Evento<input type="range" min="0" max={Math.max(0,rows.length-1)} value={at} onChange={e=>seek(+e.target.value)}/></label><p>{rows[at]?.utc} · {rows[at]?.code} · {rows[at]?.summary||'Sem eventos'}</p></>:<>
  <div className="office-summary">
   {areas.map(area=><article key={area}>{area}<strong>{visible.filter(x=>x.area===area).length}</strong></article>)}
   <article>Fila<strong data-queue>{mode==='Demonstração'?people.filter(x=>x.state==='Esperando fila').length:data.fila}</strong></article>
  </div>
  <nav>
   {mobile&&<button onClick={()=>expand(!expanded)}>{expanded?'Ocultar mapa':'Abrir mapa'}</button>}
   <button aria-pressed={motion} onClick={()=>reduce(!motion)}>Reduzir movimento</button>
   <button disabled={frozen} onClick={display}>TV · encerrar sessão e exibir totais</button>
  </nav>
  <div hidden={mobile&&!expanded}>
  <nav><input aria-label="Buscar agente"  placeholder="Buscar agente" value={query} onChange={e=>{search(e.target.value);reset()}}/>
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
  <details><summary>Legenda</summary>{states.map((s,i)=><span key={s}><i className="ponto" style={{background:colors[i]}}/>{s}</span>)}</details>
  </div>
  {person&&<aside className="sheet" aria-label="Ficha do agente"><button onClick={()=>open('')}>Fechar ficha</button><h3>{person.name}</h3>
   <Dados itens={[['Função',person.function],['Responsável',person.human],['Situação',person.state],['Ferramenta',person.tool||'nenhuma'],['Habilidades',person.skills],['Modelo',person.model],['Prazo',person.deadline?new Date(person.deadline*1000).toLocaleString('pt-BR'):'não definido']]}/>
   {person.profile&&<p>Personalidade {person.profile.principal} · Especializações {person.profile.specializations.join(', ')||'nenhuma'} · {person.profile.evaluations.map(e=>e.title+' '+e.score+'/100').join(' · ')||'sem avaliação medida'}</p>}
   {person.history.length>0&&<><h4>Últimos trabalhos</h4><ul>{person.history.map((j,i)=><li key={i}>{j.code} v{j.version} · {j.state}</li>)}</ul></>}
   {mode==='Ao vivo'&&data.canEdit&&<form onSubmit={disable}>
    <label>Transferir {person.jobs.length} tarefa(s)<select name="target" required={!!person.jobs.length}><option value="">Sem destino</option>{people.filter(x=>x.function===person.function&&x.level===person.level&&x.id!==person.id).map(x=><option key={x.id} value={x.id}>{x.name}</option>)}</select></label>
    <button disabled={frozen}>Inativar</button>
   </form>}
  </aside>}
  {mode==='Ao vivo'&&<>
   <Tela.Provider value={{data,session,area:'Fábrica ao vivo'}}>
   <Colecao de="work" nome={['trabalho','trabalhos']} titulo={'Fila · próximo trabalho '+(data.proximo||'nenhum')} filtros={{state:'Situação',specialty:'Especialidade'}} vazio={['Nada na fila','Quando um agente receber trabalho, aparece aqui.']}>{j=><Item key={j.id} titulo={`${j.code} · ${j.specialty}`} selo={j.state} linhas={[`Há ${Math.max(0,Math.floor((time-Date.parse(j.available))/1000))} s na fila`]}/>}</Colecao>
   <Colecao de="demands" chave="code" nome={['demanda','demandas']} titulo="Demandas" filtros={{state:'Situação'}} vazio={['Nenhuma demanda','As demandas da fábrica aparecem aqui.']}>{d=><Item key={d.code} titulo={d.code} selo={d.state} linhas={[`Parada há ${Math.max(0,Math.floor((time-Date.parse(d.utc))/60000))} min`,d.reason]}/>}</Colecao>
   {!!data.plans?.length&&<section aria-label="Planos dos orquestradores"><h3>Planos dos orquestradores</h3>
    {data.plans.map(p=><details key={p.id} open={p===data.plans[0]}><summary>{p.title} · {p.status} · {p.done}/{p.total} tarefas aprovadas <progress max={p.total} value={p.done} aria-label="Tarefas aprovadas"/></summary>
     <ul>{p.tree.map(n=><li key={n.orchestrator}><strong>{n.orchestrator}</strong><ul>{n.tasks.map((t,i)=><li key={i}>{t.title} · {t.persona} · {t.agent} · {t.status}</li>)}</ul></li>)}</ul></details>)}</section>}</Tela.Provider>
   {data.canEdit&&<nav>{['Estrutura','Pessoas e agentes','Designer','Biblioteca'].map(k=><button key={k} onClick={()=>configure(tool===k?'':k)}>{k}</button>)}</nav>}
   {tool&&<Modulo key={tool} session={session} area={tool} embutido/>}
  </>}
  </>}
 </div>
}
