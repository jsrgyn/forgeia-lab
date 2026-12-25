import Evo,{EVO_AREAS} from './Evo.jsx'
import SqlStudio from './SqlStudio.jsx'
import Bindings from './Bindings.jsx'
import Profiles from './Profiles.jsx'
import FileLibrary from './FileLibrary.jsx'
import Google from './Google.jsx'
import Retrieval from './Retrieval.jsx'
import Interop from "./Interop.jsx"
import DirectionKit from "./DirectionKit.jsx"
import LegalKit from "./LegalKit.jsx"
import OpsKit from "./OpsKit.jsx"
import FinanceKit from "./FinanceKit.jsx"
import DataKit from "./DataKit.jsx"
import SalesKit from "./SalesKit.jsx"
import Technical from './Technical.jsx'
import DevKit from './DevKit.jsx'
import DesignKit from './DesignKit.jsx'
import MarketingKit from './MarketingKit.jsx'
import SocialKit from './SocialKit.jsx'
import Documents from './Documents.jsx'
import AudioLab from './AudioLab.jsx'
import Video from './Video.jsx'
import Studio from './Studio.jsx'
import TextReview from './TextReview.jsx'
import Gateway from './Gateway.jsx'
import CentralMCP from './CentralMCP.jsx'
import ApiCentral from './ApiCentral.jsx'
import Kits from './Kits.jsx'
import Orchestration from './Orchestration.jsx'
import Runtimes from './Runtimes.jsx'
import BI from './BI.jsx'
import Support from './Support.jsx'
import QA from './QA.jsx'
import Design from './Design.jsx'
import Databases from './Databases.jsx'
import Editorial from './Editorial.jsx'
import Services from './Services.jsx'
import Notify from './Notify.jsx'
import Mail from './Mail.jsx'
import Inbox from './Inbox.jsx'
import Webhooks from './Webhooks.jsx'
import Clients from './Clients.jsx'
import Integrations from './Integrations.jsx'
import Portable from './Portable.jsx'
import Units from './Units.jsx'
import Software from './Software.jsx'
import CodeAgent from './CodeAgent.jsx'
import Coordination from './Coordination.jsx'
import Durable from './Durable.jsx'
import Designer from './Designer.jsx'
import Memories from './Memories.jsx'
import Routing from './Routing.jsx'
import Models from './Models.jsx'
import LocalAI from './LocalAI.jsx'
import Connections from './Connections.jsx'
import Roster from './Roster.jsx'
import Skills from './Skills.jsx'
import Library from './Library.jsx'
import React,{useContext,useEffect,useRef,useState} from 'react'
import {Permission,allowed} from './permissao.js'
import {ProfilePicker} from './Perfis.jsx'
import {local} from './metrics.mjs'

export function Field({label,name,options,optional=false,value='',type='text'}){
  return <label>{label}{options?<select name={name} defaultValue={value} required={!optional}>
    <option value="">Selecione</option>{options.map(o=>typeof o==='string'?<option key={o}>{o}</option>:<option key={o.id} value={o.id}>{o.name}</option>)}
  </select>:<input name={name} defaultValue={value} required={!optional} type={type}/>}</label>
}
export function Form({op,send,children,title,extra={},confirm=false}){
  // Sem permissão de gravar, o formulário nem aparece: a API recusaria do mesmo jeito.
  if(!allowed(useContext(Permission),op))return null
  return <form className="decision" onSubmit={e=>{
    e.preventDefault()
    if(confirm&&!window.confirm(title+' · Confirmar no laboratório?'))return
    const fields=Object.fromEntries([...new FormData(e.currentTarget)].filter(([,v])=>v!==''))
    send(op,{...extra,...fields})
  }}>{children}<button>{title}</button></form>
}
function Structure({data,send}){
  const [q,search]=useState('')
  const [id,pick]=useState('')
  const [kind,setKind]=useState('Setor')
  const nodes=data.nodes.filter(x=>!x.archived)
  const selected=nodes.find(x=>x.id===id)
  const choices=k=>nodes.filter(x=>data.types[k].includes(x.kind))
  function tree(parent){
    return nodes.filter(x=>parent===null?!nodes.some(n=>n.id===x.parent):x.parent===parent).map(x=><li key={x.id}>
      <button aria-pressed={id===x.id} onClick={()=>pick(x.id)}>{x.kind} · {x.name}</button> {x.owner_name}
      <ul>{tree(x.id)}</ul></li>)
  }
  const matches=nodes.filter(n=>n.name.toLowerCase().includes(q.toLowerCase()))
  return <>
    <label>Buscar estrutura <input type="search" value={q} onChange={e=>search(e.target.value)}/></label>
    {!matches.length?<p>Nenhum item encontrado.</p>:q?<nav>{matches.map(n=><button key={n.id} onClick={()=>pick(n.id)}>{n.kind} · {n.name}</button>)}</nav>:<ul>{tree(null)}</ul>}
    {data.editable&&<details><summary>Novo item</summary>
      <label>Tipo<select value={kind} onChange={e=>setKind(e.target.value)}>{Object.keys(data.types).map(k=><option key={k}>{k}</option>)}</select></label>
      <Form send={send} op="create" extra={{kind}} title="Criar">
        <Field name="name" label="Nome"/><Field name="owner" label="Responsável" options={data.people}/>
        {kind!=='Unidade'&&<Field name="parent" label="Superior" options={choices(kind)}/>}
      </Form></details>}
    {data.editable&&<details><summary>Alocar demanda</summary><p>Leva a demanda ao lugar que cuida dela. Quem tem alcance limitado só vê as demandas do seu lugar.</p>
      <Form send={send} op="allocate" title="Alocar"><Field name="name" label="Código da demanda"/><Field name="target" label="Lugar" options={nodes.map(n=>({id:n.id,name:n.kind+' · '+n.name}))}/></Form></details>}
    {selected&&<div key={id} className="job"><h3>{selected.name}</h3>
      <p>Pendências diretas · {data.pending.filter(x=>x.node===id).map(x=>x.code).join(', ')||'Nenhuma'}</p>
      {data.links.filter(x=>x.node===id).map(x=><p key={x.id}>{x.duty} · {x.person||nodes.find(n=>n.id===x.target)?.name} · {x.scope} · {x.since} até {x.until_day||'sem término'}</p>)}
      {data.editable&&<>
        <button onClick={()=>send('preview',{id})}>Prévia de impacto</button>
        <Form send={send} op="edit" extra={{id}} title="Salvar alterações"><Field name="name" label="Nome atual" value={selected.name}/><Field name="owner" label="Responsável atual" value={selected.owner_name} options={data.people}/></Form>
        {selected.parent&&<Form send={send} op="move" extra={{id}} title="Mover" confirm><Field name="parent" label="Novo superior" options={choices(selected.kind).filter(x=>x.id!==id)}/></Form>}
        <details><summary>Associação ou delegação</summary>
          <Form send={send} op="link" extra={{id}} title="Vincular">
            <Field name="duty" label="Função" options={['Membro','Líder','Orquestrador','Delegação']}/>
            <Field name="owner" label="Pessoa" options={data.people} optional/>
            <Field name="target" label="Equipe para delegação" options={nodes.filter(x=>x.kind==='Equipe'&&x.id!==id)} optional/>
            <Field name="scope" label="Escopo"/><Field name="since" label="Início" type="date"/><Field name="until" label="Fim" type="date" optional/>
          </Form>
        </details>
        <Form send={send} op="archive" extra={{id}} title="Arquivar" confirm><Field name="target" label="Destino da transferência" options={nodes.filter(x=>x.kind===selected.kind&&x.id!==id)} optional/></Form>
      </>}
    </div>}
  </>
}
function Person({r,data,send}){
  const [value,change]=useState({ids:r.roles,scopes:r.scopes})
  return <details><summary>{r.name} · {r.profiles.join(', ')||'Sem perfil'} · {r.blocked?'Bloqueado':'Ativo'}</summary>
    <p>{r.sector} · Acesso efetivo — {r.effective.join(', ')||'Nenhum'}</p>
    {r.admin?<p>É administrador da instância: já soma tudo o que os outros perfis dão nesta fábrica.</p>:<form className="decision" onSubmit={e=>{e.preventDefault();send('profiles',{subject:r.person,profiles:value.ids,scopes:value.scopes})}}>
      <ProfilePicker profiles={data.profiles} places={data.places} value={value} change={change}/><button>Salvar perfis</button></form>}
    <Form op="admin" extra={{subject:r.person,on:!r.admin}} title={r.admin?'Retirar Administrador':'Tornar Administrador'} send={send} confirm/>
    {[[r.blocked?'unblock':'block',r.blocked?'Desbloquear':'Bloquear'],['revoke','Revogar sessões']].map(([op,title])=><Form key={op} {...{op,title,send}} extra={{subject:r.person}} confirm/>)}
  </details>
}
function Access({data,send}){
  const {people,profiles,accounts,actions,rules}=data,name=k=>people.find(p=>p.id===k)?.name||profiles.find(p=>p.id===k)?.name||k
  return <>
    <h2>Pessoas e acesso · {accounts[0].project}</h2>
    <p>O perfil abre portas. A função no processo decide etapas e é conferida à parte. A mudança vale na próxima ação da pessoa, sem novo login. Ninguém muda o próprio acesso.</p>
    {accounts.map(r=><Person key={r.person+JSON.stringify([r.roles,r.scopes,r.admin])} {...{r,data,send}}/>)}
    <h3>Regras adicionais</h3>
    <p>Uma negação prevalece sobre o que os perfis permitem. O acesso do administrador não é limitado por regra.</p>
    <Form op="rule" title="Salvar regra" send={send} confirm>
      <Field label="Pessoa ou perfil" name="subject" options={[...people,...profiles]}/>
      <Field label="Ação" name="action" options={actions.filter(x=>x!=='Acesso')}/>
      <Field label="Unidade" name="unit" options={['*','Unidade padrão']}/>
      <Field label="Setor" name="sector" options={['*',...new Set(accounts.map(x=>x.sector))]}/>
      <Field label="Classificação" name="classification" options={['*','Interna','Restrita']}/>
      <Field label="Efeito" name="effect" options={['Negar','Permitir']}/>
    </Form>
    {rules.length?rules.map((r,i)=><p key={i}>{[name(r.subject),r.action,r.unit,r.sector,r.classification,r.allowed?'Permitir':'Negar'].join(' · ')}</p>):'Sem regras adicionais.'}
  </>
}
function Recovery({data}){
 const r=data.status
 const stale=!r.time||Date.now()-Date.parse(r.time)>70*60000
 return <section><h2>Central de recuperação</h2>
   <p>Operação restrita · PostgreSQL, documentos, versões, vínculos e execuções. Nenhuma chave disponível no portal.</p>
   <p role={stale||r.category?'alert':'status'}>{r.state||'Sem comprovante'} {r.category} {stale&&' · Verifique o agendamento e a última cópia.'}</p>
   {r.time&&<article>{r.environment} · {new Date(r.time).toLocaleString('pt-BR')} · {r.seconds??'—'} s</article>}
   {r.snapshotAge!==undefined&&<p>Idade da cópia no ensaio {r.snapshotAge} s · filas suspensas</p>}
   <h3>Console local do operador</h3>
   <pre>sh recovery38 list{'\n'}sh recovery38 backup{'\n'}sh recovery38 test ID{'\n'}sh recovery38 restore ID</pre>
   <p>Confira FORGEIA_ENV no terminal. Restaure em destino vazio e reconcilie os efeitos antes de liberar filas. Consulte docs/ciclo-3/etapa-38.md.</p>
 </section>
}
const modules={...Object.fromEntries(EVO_AREAS.map(a=>[a,Evo])),'Biblioteca SQL':SqlStudio,'Integrações · Google Workspace':Google,'Biblioteca de arquivos':FileLibrary,'Personalidades e especializações':Profiles,'Conhecimento e RAG':Bindings,'Conhecimento · RAG':Retrieval,'Interoperabilidade':Interop,'Kit de Direção':DirectionKit,'Kit Jurídico':LegalKit,'Kit de Operações':OpsKit,'Kit de Finanças':FinanceKit,'Kit de Dados':DataKit,'Kit de Vendas':SalesKit,'Kit de Social & Conteúdo':SocialKit,'Kit de Marketing':MarketingKit,'Kit de Design':DesignKit,'Kit de Programação':DevKit,'Ferramentas técnicas':Technical,'Documentos locais':Documents,'Áudio local':AudioLab,'Vídeo local':Video,'Estúdio de imagem':Studio,'Revisão de texto':TextReview,'Gateway de IA':Gateway,'Central MCP':CentralMCP,'Central de APIs':ApiCentral,'Personas e kits':Kits,'Orquestração':Orchestration,'Runtimes e formatos':Runtimes,'Analistas e BI':BI,'Suporte e logs':Support,'QA e evidências':QA,'Design e UX':Design,'Bancos de dados':Databases,'Serviços e Git':Services,'Notificações':Notify,'E-mail':Mail,'Entrada de incidentes':Inbox,'Webhooks de saída':Webhooks,'Clientes da API':Clients,'Central de integrações':Integrations,'Recuperação':Recovery,'Portabilidade':Portable,'Nova unidade':Units,'Fábrica de Software':Software,'Programação':CodeAgent,'Coordenação':Coordination,'Execução durável':Durable,'IA · Políticas de seleção':Routing,'IA · Modelos e perfis':Models,'IA · Local':LocalAI,'IA · Conexões':Connections,'Pessoas e agentes':Roster,'Biblioteca':Library,'Estrutura':Structure,'Pessoas e acesso':Access}
export default function Admin({post,session,initial,rights}){
  const open=k=>!rights?.modulos||k in rights.modulos
  const [area,setArea]=useState(initial||(open('Estrutura')?'Estrutura':Object.keys(modules).find(open)))
  const [selectedAgent,selectAgent]=useState('')
  const [data,setData]=useState()
  const [error,fail]=useState('')
  const [message,notify]=useState('')
  const [busy,wait]=useState(false)
  const opened=useRef(area)
  // Filtros da vista (ex.: plano aberto) sobrevivem às gravações e zeram ao trocar de módulo.
  const shown=useRef({})
  opened.current=area
  const [find,setFind]=useState('')
  // Módulos fechados neste ambiente, com o motivo. O menu avisa antes do clique.
  const [shut,setShut]=useState({})
  useEffect(()=>{post('admin/'+session.project,{area:'Estrutura',op:'modules'},session.csrf).then(r=>setShut(r.modules)).catch(()=>{})},[])
  // Áreas com arquivos ou textos longos têm rota e limite próprios; as demais seguem limitadas a 8 KB.
  const route=()=>({'Conhecimento · RAG':'rag/','Documentos locais':'documents/','Biblioteca editorial':'editor/','Runtimes e formatos':'runtimes/'})[area]||(['Biblioteca SQL','Personalidades e especializações','Biblioteca de arquivos',...EVO_AREAS].includes(area)?'evo/':'admin/')
  // Consulta sem recarregar o módulo (prévia, resultado de execução).
  async function ask(op,args={}){
    fail('')
    try{return await post(route()+session.project,{area,op,args,expected:data?.version||0},session.csrf)}catch(e){fail(e.message)}
  }
  async function send(op='list',args={}){
    const request=(action,params)=>post(route()+session.project,{area,op:action,args:params,expected:data?.version||0},session.csrf)
    wait(true);fail('');notify('')
    if(op==='list'&&Object.keys(args).length)shown.current=args
    try{
      let result
      if(area==='Portabilidade'&&op==='promote')return await post('promotion/'+session.project,args,session.csrf)
      if(area==='Portabilidade'&&op!=='list')return await request(op,args)
      if(op!=='list'){
        result=await request(op,args)
        notify(data?.view?'Concluído.':['Interoperabilidade','Kit Jurídico','Kit de Operações','Kit de Finanças','Kit de Dados','Kit de Vendas','Central de APIs','Central MCP','Gateway de IA','Revisão de texto','Estúdio de imagem','Vídeo local','Áudio local','Documentos locais','Ferramentas técnicas','Kit de Programação','Kit de Design','Kit de Marketing','Kit de Social & Conteúdo'].includes(area)?'':result.refused?'Recusado: '+result.refused:['preview','run','experiment','compose','start','resume','compare','simulate','reserve','settle','search','contract','review','import','signoff','inject','authorize','purge','export','bi','ai','validate','migrate','rollback'].includes(op)?JSON.stringify(result):'Registro salvo.')
      }
      const fresh=await request('list',data?.view||op==='list'?shown.current:{})
      // Ignora a resposta de um módulo que foi trocado durante a carga.
      if(opened.current===area)setData(fresh)
      return result
    }catch(e){if(opened.current===area)fail(e.message)}
    finally{if(opened.current===area)wait(false)}
  }
  useEffect(()=>{setData(null);shown.current={};send()},[area])
  const Panel=area==='Biblioteca editorial'?Editorial:initial==='Designer'?Designer:initial==='Memórias'?Memories:area==='Skills'?Skills:modules[area]
  // O menu fica fora do bloqueio: trocar de módulo durante a carga não pode perder o clique.
  return <><div>{!initial&&<label>Localizar módulo<input type="search" value={find} onChange={e=>setFind(e.target.value)}/></label>}{!initial&&<nav aria-label="Módulos">{Object.keys(modules).filter(k=>open(k)&&(k===area||k.toLowerCase().includes(find.toLowerCase()))).filter(k=>k!=='E-mail'||session.job==='Produto').filter(k=>k!=='Entrada de incidentes'||session.job==='Autoria').map(k=><button key={k} aria-pressed={k===area} title={shut[k]?.reason} onClick={()=>{if(k!==area){setData(null);setArea(k)}}}>{k}{shut[k]&&' · indisponível'}</button>)}</nav>}
    </div><fieldset disabled={busy}><button onClick={()=>send()}>Atualizar módulo</button>
    <p role="status">{busy?'Carregando…':message}</p>{error&&<p role="alert">{error}</p>}
    {data?.unavailable&&<section><h2>{area}</h2><p role="status">Indisponível neste ambiente. {data.unavailable.reason}</p><p><strong>O que falta:</strong> {data.unavailable.needs}</p></section>}
    {data&&!data.unavailable&&<Permission.Provider value={data.can}>{data.can&&!data.can.gravar&&<p>Seu perfil só consulta este módulo.</p>}<Panel trial={session.trial} selectedAgent={selectedAgent} navigate={(next,id)=>{selectAgent(id||'');setData(null);setArea(next)}} data={data} send={send} ask={ask}/><details><summary>Auditoria</summary>
    {data.audit.length?data.audit.map(x=><p key={x.seq}>{local(x.created)} · {x.actor} · {x.action}</p>):'Sem alterações.'}</details></Permission.Provider>}
  </fieldset></>
}
