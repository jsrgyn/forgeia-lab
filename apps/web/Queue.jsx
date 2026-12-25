import Live from './Live.jsx'
import Admin from './Admin.jsx'
import Board,{pages} from './Board.jsx'
import {dashboard,local,published} from './metrics.mjs'
import Jobs from './Jobs.jsx'
import React,{useEffect,useState} from 'react'

const fields={problema:'Problema',objetivo:'Objetivo',perfis:'Perfis',fluxo:'Fluxo',regras:'Regras',referencias:'Referências',prioridade:'Prioridade',responsavel:'Responsável',dependencias:'Dependências'}
const print=v=>Array.isArray(v)?v.join(', '):v
function Compare({events}){
  const [left,setLeft]=useState(Math.max(0,events.length-2))
  const [right,setRight]=useState(events.length-1)
  const columns=[events[left],events[right]]
  return <details><summary>Comparar versões</summary>
    <div className="compare">{columns.map((item,i)=><div key={i}>
      <select aria-label={'Versão '+(i+1)} value={i?right:left} onChange={e=>(i?setRight:setLeft)(+e.target.value)}>
        {events.map((e,n)=><option key={n} value={n}>v{e.version} · {e.action}</option>)}
      </select>
      <p>{item.state} · {item.actor}</p>
      {Object.entries(fields).map(([k,label])=><p key={k}><b>{label}</b> {JSON.stringify(columns[0].content[k])!==JSON.stringify(columns[1].content[k])&&"Alterado · "}{print(item.content[k])||'—'}</p>)}
      <p>{item.evidence}</p><span>SHA-256 {item.hash}</span>
    </div>)}</div>
  </details>
}
export default function Queue({session,post,rights,page,setPage,alerts}){
  const demands=!rights.paginas||rights.paginas.includes('Demandas')
  const [data,setData]=useState(null)
  const [filters,setFilters]=useState({})
  const [cut,setCut]=useState('')
  const [error,setError]=useState('')
  const [selected,setSelected]=useState('')
  const [action,setAction]=useState('')
  const [busy,setBusy]=useState(false)
  const [message,setMessage]=useState('')
  const [token,setToken]=useState('')
  const request=body=>post('backlog/'+session.project,body,session.csrf)
  async function load(cmd){
    if(!demands)return
    setBusy(true);setMessage('');setError('')
    try{
      if(cmd){
        const result=await (cmd.symptom!==undefined?post('defects/'+session.project,cmd,session.csrf):request(cmd))
        setAction('')
        setMessage(result.code+' · v'+result.version+' · '+result.state)
        setSelected(result.code)
      }
      setData(await request({action:'Consultar'}))
      setAction('')
    }catch(e){setError(e.message)}
    finally{setBusy(false)}
  }
  // Mudou o perfil ou o alcance: o que estava na tela some antes da nova leitura.
  useEffect(()=>{setData(null);setSelected('');load()},[JSON.stringify([rights.paginas,rights.limitado])])
  useEffect(()=>{
    if(!busy&&!action&&!error&&data){
      const timer=setTimeout(()=>load(),page==='Agentes'?3500:30000)
      return ()=>clearTimeout(timer)
    }
  },[data,busy,action,error,page])
  useEffect(()=>{
    const el=document.getElementById(action?'decision':'detail')
    if(el&&el.focus)el.focus()
  },[selected,action])
  function choose(name){
    setToken(crypto.randomUUID())
    setAction(name);setMessage('')
  }
  const events=data?.items[selected]||[]
  const last=events.at(-1)
  const editing=['Cadastrar','Editar'].includes(action)
  function submit(e){
    e.preventDefault()
    const f=Object.fromEntries(new FormData(e.currentTarget))
    const cmd={code:f.code||selected,expected:action==='Cadastrar'?0:last.version,key:token,action,reason:f.reason,evidence:f.evidence}
    if(editing){
      cmd.content=Object.fromEntries(Object.keys(fields).map(k=>[k,f[k]]))
      cmd.content.dependencias=f.dependencias.split(',').map(x=>x.trim()).filter(Boolean)
    }
    const question=session.factory+' / '+session.module+' · '+cmd.code+' · v'+cmd.expected+' → v'+(cmd.expected+1)+' · '+place
    if(window.confirm(question+'\n'+impact+'\nConfirmar '+action+'?'))load(cmd)
  }
  const place=session.trial?'Laboratório local simulado':'Laboratório local'
  const target=data?.targets[last?.state||'Início']?.[action]
  const impact=action==='Registrar defeito'?'Registrar relato sem alterar a versão ou aplicar correção.':
    action+' → '+target+(editing?' ou Bloqueada se faltarem regras ou dependências.':'')+
    (['Editar','Rejeitar','Devolver','Cancelar','Bloquear','Falhar','Retomar'].includes(action)?' Invalida aprovações vigentes.':'')+
    (['Rejeitar','Cancelar'].includes(action)?' Encerra a demanda.':'')+
    (action==='Devolver'?' Retorna à autoria para correção.':'')+
    (target===published?' Registra publicação simulada na janela semanal, sem implantação real.':'')
  function open(code){setSelected(code);choose('')}
  function navigate(name,label=''){setPage(name);setCut(label);open('')}
  return <fieldset disabled={busy} className="queue">
    <nav aria-label="Portal">{pages.filter(name=>rights.paginas?rights.paginas.includes(name):!['Administração','Processos','Operação','Pedidos'].includes(name)).map(name=><button key={name} aria-pressed={page===name} onClick={()=>navigate(name)}>{name}</button>)}</nav>
    <h2>{page}</h2>
    <span>{session.factory} / {session.module} · {session.name} · {data?.role}</span>
    {!!alerts&&<p className="notice">Conhecimento · {alerts} alerta(s) de atualização crítica</p>}
    {rights.limitado?.length>0&&<p>Você vê só o que está no seu alcance em {rights.limitado.join(', ')}.</p>}
    {page==='Pedidos'?<Admin key='pedidos' initial='Portal do solicitante' {...{post,session,rights}}/>:page==='Operação'?<Live session={session} post={post}/>:page==='Processos'?<Admin key='designer' initial='Designer' {...{post,session,rights}}/>:page==='Administração'?<Admin {...{post,session,rights}}/>:page!=='Conhecimento'&&<>
    <nav><button onClick={()=>load()}>Atualizar</button>
      {(data?.can?data.can.criar:data?.role==='Autoria')&&<button onClick={()=>{setSelected('');choose('Cadastrar')}}>Nova demanda</button>}
    </nav>
    {busy&&<p role="status">Carregando…</p>}
    {error&&<p role="alert">{error}</p>}
    {page==='Versões'&&data?.selection&&<Selection data={data} session={session} load={load}/>}
    {data&&<Board {...{data,page,selected,filters,cut,open}} model={dashboard(data,filters)}
      change={f=>{setFilters(f);setCut('');open('')}} drill={label=>navigate('Demandas',label)}/>}
    <p role="status">{message}</p>
    {last&&<>
      <h3 id="detail" tabIndex="-1">{selected} · v{last.version} · {last.state}</h3>
      <nav>{Object.keys(data.options[selected]).map(a=><button key={a} onClick={()=>choose(a)} aria-pressed={a===action}>{a}</button>)}
      {last.state===published&&data.can?.defeito!==false&&<button onClick={()=>choose('Registrar defeito')}>Registrar defeito</button>}</nav>
      {data.missing?.[selected]&&<p className="notice">Falta uma pessoa com a função {data.missing[selected]} para a próxima etapa. {session.admin?'Cadastre ou ajuste a função de alguém em Pessoas e acesso, na Administração.':'Peça a '+rights.quem+'.'} A decisão continua exigindo outra pessoa.</p>}
      <h4>Linha do tempo e decisões</h4>
      <ol>{events.map(e=><li key={e.version}>{local(e.utc)} · v{e.version} · {e.actor} · {e.action} → {e.state}<p>Motivo · {e.reason}</p></li>)}</ol>
      {data.defects.filter(d=>d.code===selected).map((d,i)=><p key={i}>Defeito · {local(d.utc)} · {d.actor} · {d.symptom}</p>)}
      {Object.entries({'Critérios':['Especificar'],'Commits e implementação':['Programar'],'Testes':['Programar','Integrar','Validar'],'Manual':['Documentar']}).map(([label,actions])=>{
        const proofs=events.filter(e=>actions.includes(e.action)||(label==='Testes'&&e.role==='QA'))
        return <p key={label}><b>{label}</b>{proofs.map(e=>'v'+e.version+' · '+e.evidence).join(' / ')||'Sem dados'}</p>
      })}
      {Object.entries(fields).map(([k,label])=><p key={k}><b>{label}</b> {print(last.content[k])|| (k==='regras'?'Regra ausente':'—')}</p>)}
      <Compare events={events} key={selected+last.version}/>
      <Jobs key={selected+":"+last.version} session={session} post={post} item={last} edit={()=>choose("Editar")}/>
      <details><summary>Evidências e decisões · {events.length}</summary>
        {[...events].reverse().map(e=><details key={e.version}><summary>v{e.version} · {e.action} · {e.actor} / {e.role}</summary>
          <p>{e.utc} · {e.source} → {e.state}</p><p>Motivo · {e.reason}</p><p>Evidência · {e.evidence}</p>
          <span>Versão examinada {e.reviewedVersion} · {e.reviewedHash}</span>
          {Object.keys(e.invalidated).length>0&&<p>Decisões invalidadas · {Object.keys(e.invalidated).join(', ')}</p>}
        </details>)}
      </details>

    </>}
    {action==='Registrar defeito'?<form className="decision" id="decision" tabIndex="-1" onSubmit={e=>{
      e.preventDefault()
      if(window.confirm(session.factory+' · '+selected+' v'+last.version+' · '+place+' · '+impact))
        load({code:selected,version:last.version,key:token,symptom:new FormData(e.currentTarget).get('symptom')})
    }}><label>Defeito observado<input name="symptom" required maxLength={500}/></label><button>Confirmar registro</button></form>:
    action&&<form className="decision" id="decision" tabIndex="-1"  key={action+selected} onSubmit={submit}>
      <h3>{action} · {selected||'Clientes'} · v{last?.version||0} · {place}</h3>
      <p>{impact}</p>
      {action==='Cadastrar'&&<label>Código<input name="code" placeholder="D05" required pattern="D[0-9]{2,6}"/></label>}
      {editing&&Object.entries(fields).map(([k,label])=><label key={k}>{label}
        {k==='prioridade'?<select name={k} defaultValue={last?.content[k]||'Média'}><option>Alta</option><option>Média</option><option>Baixa</option></select>:
          <input name={k} maxLength={350} defaultValue={print(last?.content[k])} required={!['regras','dependencias'].includes(k)} placeholder={k==='dependencias'?'D01, D02':''}/>}</label>)}
      <label>Motivo<input name="reason" required maxLength={350}/></label>
      <label>Evidência · {last?data.options[selected][action]:'Ficha da demanda'}<input name="evidence" required maxLength={500}/></label>
      <button>Confirmar · {action}</button>
    </form>}
    </>}
  </fieldset>
}


function Selection({data,session,load}){
  const s=data.selection
  const action=s.enabled?'Desativar seleção':'Ativar seleção'
  function submit(e){
    e.preventDefault()
    const reason=new FormData(e.currentTarget).get('reason')
    const effect=s.enabled?'Voltar à lista anterior':'Exibir somente elegíveis para congelamento'
    if(window.confirm(action+' · '+session.factory+' · revisão '+s.revision+' · Laboratório local. '+effect+'?'))
      load({action,expected:s.revision,reason,key:crypto.randomUUID()})
  }
  return <div className="job">
    <h3>Seleção por organização · {s.enabled?'Ativa':'Desligada'}</h3>
    <span>{session.factory} · {s.org} · revisão {s.revision}</span>
    {s.actor&&<p>Última alteração · {s.actor} · {local(s.created)} · {s.reason}</p>}
    {!s.ready&&<p role="alert">Preenchimento incompleto ou histórico inválido. Verifique a projeção.</p>}
    {s.enabled&&<p>Somente elegíveis. Abra a demanda para congelar a versão. Nenhuma publicação automática.</p>}
    {data.role==='Operações'&&<form key={s.revision} onSubmit={submit}>
      <label>Motivo da alteração <input required name="reason" maxLength={350}/></label>
      <button disabled={!s.ready&&!s.enabled}>{action}</button>
    </form>}
  </div>
}
