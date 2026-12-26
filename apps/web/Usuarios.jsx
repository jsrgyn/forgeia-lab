import {Acoes} from './Acoes.jsx'
import React,{useEffect,useRef,useState} from 'react'
import {post} from './api.js'
import {local} from './metrics.mjs'
import {Card,Input,Failure,useSend} from './Acesso.jsx'
import {ir} from './rotas.js'
import {rotaDe} from './telas.js'
import {Dialog} from './Conta.jsx'
import {ProfilePicker} from './Perfis.jsx'

const day=v=>v?new Date(v.length>10?v:v+'T12:00:00').toLocaleDateString('pt-BR'):''
const when=v=>v?local(v):'Nunca'

// Escolha de pessoa com busca. `search` devolve a lista; só pessoas ativas chegam aqui.
export function UserPicker({label,name,search,help,error}){
  const [q,setQ]=useState(''),[list,setList]=useState(null),[chosen,choose]=useState(null),[at,move]=useState(-1),[failed,fail]=useState(''),turn=useRef(0),id='campo-'+name
  useEffect(()=>{
    if(chosen)return
    const n=++turn.current,t=setTimeout(()=>search(q).then(r=>{if(n===turn.current){setList(r.pessoas);move(-1);fail('')}}).catch(e=>{if(n===turn.current)fail(e.message)}),q?250:0)
    return ()=>clearTimeout(t)
  },[q,chosen])
  function key(e){
    if(!list?.length||chosen){if(e.key==='Enter'&&!chosen)e.preventDefault();return}
    if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();move((at+(e.key==='ArrowDown'?1:list.length-1)+list.length)%list.length)}
    if(e.key==='Enter'&&at>=0){e.preventDefault();choose(list[at])}
  }
  const notes=[help&&id+'-ajuda',(error||failed)&&id+'-erro'].filter(Boolean).join(' ')
  return <div className="campo pessoa"><label htmlFor={id}>{label}</label><input type="hidden" name={name} value={chosen?.id||''}/>
    {chosen?<div className="com-botao"><input id={id} readOnly value={`${chosen.nome} · ${chosen.funcao}`}/><button type="button" onClick={()=>{choose(null);setQ('')}}>Trocar</button></div>:
      <><input id={id} role="combobox" aria-expanded={!!list?.length} aria-controls={id+'-lista'} aria-autocomplete="list" aria-activedescendant={at>=0?`${id}-${at}`:undefined} aria-invalid={!!error||undefined} aria-describedby={notes||undefined} autoComplete="off" placeholder="Digite o nome" value={q} onChange={e=>{setQ(e.target.value);setList(null);move(-1)}} onKeyDown={key}/>
        <ul id={id+'-lista'} role="listbox" aria-label={label}>{(list||[]).map((p,i)=><li key={p.id} id={`${id}-${i}`} role="option" aria-selected={i===at} onClick={()=>choose(p)}>{p.nome}<small>{p.funcao}</small></li>)}</ul>
        <p role="status" className="ajuda">{!list?'Buscando…':list.length?'':'Ninguém ativo encontrado.'}</p></>}
    {help&&<p id={id+'-ajuda'} className="ajuda">{help}</p>}{(error||failed)&&<p id={id+'-erro'} className="erro">{error||failed}</p>}</div>
}
// Senha provisória: aparece uma vez, com o que fazer com ela.
function Secret({made,close}){
  const [copied,mark]=useState(''),title=useRef(null)
  // A senha só aparece uma vez: a página vai até ela, onde quer que a pessoa esteja.
  useEffect(()=>{title.current?.focus({preventScroll:true});title.current?.scrollIntoView({block:'center'})},[made])
  return <section className="segredo"><h2 ref={title} tabIndex={-1}>Senha provisória</h2>
    {made.senha?<><p>Entregue o login e a senha à pessoa por um meio seguro. A senha vale {made.horas} horas, só para o primeiro acesso, e <strong>não aparece de novo</strong>.</p>
      <dl><dt>Login</dt><dd>{made.login}</dd><dt>Senha</dt><dd><code>{made.senha}</code></dd></dl>
      <div className="acoes"><button onClick={()=>navigator.clipboard.writeText(made.senha).then(()=>mark('Senha copiada.')).catch(()=>mark('Não foi possível copiar. Selecione o texto.'))}>Copiar senha</button><button onClick={close}>Já entreguei</button></div><p role="status">{copied}</p></>:
      <><p>Usuário criado. Na simulação não há senha: a pessoa aparece na lista de escolha da entrada.</p><button onClick={close}>Entendi</button></>}</section>
}
// Fábricas de uma pessoa: função, perfis e alcance de cada uma.
function Links({options,value,change}){
  const free=options.fabricas.filter(f=>!value.some(v=>v.fabrica===f.id)),[next,pick]=useState('')
  const set=(i,d)=>change(value.map((v,n)=>n===i?{...v,...d}:v))
  return <>{value.map((v,i)=>{const f=options.fabricas.find(x=>x.id===v.fabrica);return <fieldset key={v.fabrica} className="escolha fabrica"><legend>{f?.nome||'Fábrica'}</legend>
      <div className="campo"><label htmlFor={'funcao-'+v.fabrica}>Função no processo</label><select id={'funcao-'+v.fabrica} value={v.funcao} onChange={e=>set(i,{funcao:e.target.value})}><option value="">Nenhuma</option>{options.funcoes.map(x=><option key={x}>{x}</option>)}</select>
        <p className="ajuda">Decide etapas: quem aprova, revisa ou testa. Não abre telas.</p></div>
      <ProfilePicker profiles={options.perfis} places={f?.lugares||{}} value={{ids:v.perfis,scopes:v.alcance}} change={x=>set(i,{perfis:x.ids,alcance:x.scopes})}/>
      <button type="button" onClick={()=>change(value.filter((_,n)=>n!==i))}>Tirar desta fábrica</button></fieldset>})}
    {free.length>0&&<div className="campo"><label htmlFor="mais-fabrica">{value.length?'Incluir em outra fábrica':'Fábrica'}</label><div className="com-botao"><select id="mais-fabrica" value={next} onChange={e=>pick(e.target.value)}><option value="">Selecione</option>{free.map(f=><option key={f.id} value={f.id}>{f.nome}</option>)}</select>
      <button type="button" disabled={!next} onClick={()=>{change([...value,{fabrica:next,funcao:'',perfis:[],alcance:{}}]);pick('')}}>Incluir</button></div></div>}</>
}
function useOptions(session){
  const [data,set]=useState(null),[failed,fail]=useState('')
  useEffect(()=>{post('users/opcoes',{},session.csrf).then(set).catch(e=>fail(e.message))},[session.csrf])
  return [data,failed]
}
function Boss({value,change}){return <div className="escolha"><label><input type="checkbox" checked={value} onChange={e=>change(e.target.checked)}/> Administrador da instância</label><p className="ajuda">Cuida de usuários, perfis e parâmetros de todas as fábricas. Dentro de uma fábrica, só vê os dados se participar dela.</p></div>}

function Fresh({session,done,close}){
  const [options,failed]=useOptions(session),[value,change]=useState([]),[boss,setBoss]=useState(false),[login,setLogin]=useState(''),touched=useRef(false)
  useEffect(()=>{if(options?.fabricas.length===1&&!value.length)change([{fabrica:options.fabricas[0].id,funcao:'',perfis:[],alcance:{}}])},[options])
  const s=useSend(async v=>done(await post('users/criar',{nome:v.nome,email:v.email,login:v.login,administrador:boss,fabricas:value},session.csrf)))
  function suggest(e){if(!touched.current&&e.target.value.trim())post('users/sugerir',{nome:e.target.value},session.csrf).then(r=>{if(!touched.current)setLogin(r.login)}).catch(()=>{})}
  if(!options)return failed?<Failure text={failed}/>:<p>Carregando…</p>
  return <form className="ficha" onSubmit={s.submit} noValidate><h2>Novo usuário</h2><Failure text={s.message}/>
    <Input label="Nome completo" name="nome" required maxLength={120} autoComplete="off" onBlur={suggest} error={s.errors.nome}/>
    <Input label="E-mail" name="email" type="email" required maxLength={254} autoComplete="off" help="Serve para entrar. Nada é enviado." error={s.errors.email}/>
    <Input label="Login" name="login" required maxLength={40} autoComplete="off" value={login} onChange={e=>{touched.current=true;setLogin(e.target.value)}} help="Sugerido a partir do nome. Você pode mudar." error={s.errors.login}/>
    <Boss value={boss} change={setBoss}/><Links {...{options,value,change}}/>
    <div className="acoes"><button className="principal" disabled={s.busy}>{s.busy?'Criando…':'Criar usuário'}</button><button type="button" onClick={close}>Cancelar</button></div></form>
}
function Data({data,session,done}){
  const s=useSend(async v=>{await post('users/salvar',{id:data.id,versao:data.versao,...v},session.csrf);done('Dados salvos.')})
  return <form className="ficha" onSubmit={s.submit} noValidate><Failure text={s.message}/>
    <Input label="Nome completo" name="nome" required maxLength={120} defaultValue={data.nome} error={s.errors.nome}/>
    <Input label="E-mail" name="email" type="email" required maxLength={254} defaultValue={data.email||''} error={s.errors.email}/>
    <Input label="Login" name="login" required maxLength={40} defaultValue={data.login||''} help="Trocar o login não muda o histórico." error={s.errors.login}/>
    <p className="ajuda">Cadastro criado em {local(data.criado)}.</p><button className="principal" disabled={s.busy}>{s.busy?'Salvando…':'Salvar dados'}</button></form>
}
function Reach({data,session,done}){
  const [options,failed]=useOptions(session),[edit,setEdit]=useState(false),[value,change]=useState(()=>data.vinculos.map(v=>({fabrica:v.fabrica,funcao:v.funcao,perfis:v.perfis||[],alcance:v.alcance||{}}))),[boss,setBoss]=useState(data.administrador)
  const s=useSend(async()=>{await post('users/acesso',{id:data.id,versao:data.versao,administrador:boss,fabricas:value},session.csrf);done('Acesso salvo. Vale na próxima ação da pessoa.')})
  if(edit)return options?<form className="ficha" onSubmit={s.submit} noValidate><Failure text={s.message}/>{!data.dono&&<Boss value={boss} change={setBoss}/>}<Links {...{options,value,change}}/>
    <div className="acoes"><button className="principal" disabled={s.busy}>{s.busy?'Salvando…':'Salvar acesso'}</button><button type="button" onClick={()=>setEdit(false)}>Cancelar</button></div></form>:failed?<Failure text={failed}/>:<p>Carregando…</p>
  return <><p>{data.dono?'Dono da instância. Já soma tudo o que os perfis dão.':data.administrador?'Administrador da instância. Já soma tudo o que os perfis dão.':'Não administra a instância.'}</p>
    {!data.vinculos.length&&<p>Não participa de nenhuma fábrica. Mude o acesso para incluir.</p>}
    {data.vinculos.map(v=><article key={v.fabrica}><h3>{v.nome}</h3>
      <dl><dt>Função no processo</dt><dd>{v.funcao||'Nenhuma'}{v.responde?' · responde por ela':''}</dd><dt>Perfis</dt><dd>{v.nomes.join(', ')||'Nenhum'}</dd>{Object.entries(v.alcance_nomes).map(([k,x])=><React.Fragment key={k}><dt>Alcance de {k}</dt><dd>{x.join(', ')}</dd></React.Fragment>)}</dl>
      {v.bloqueado&&<p role="alert">Bloqueado só nesta fábrica. <button onClick={()=>post('users/desbloquear',{id:data.id,fabrica:v.fabrica},session.csrf).then(()=>done('Desbloqueado.')).catch(e=>done('',e.message))}>Desbloquear</button></p>}
      <h4>O que pode fazer</h4>{v.efetivo.length?<ul>{v.efetivo.map(x=><li key={x}>{x}</li>)}</ul>:<p>Nada, enquanto não tiver um perfil.</p>}</article>)}
    {data.eu?<p>Ninguém muda o próprio acesso. Peça a outro administrador.</p>:data.situacao==='Inativo'?<p>Reative o usuário para mudar o acesso.</p>:<button className="principal" onClick={()=>setEdit(true)}>Mudar acesso</button>}</>
}
export function Usage({uso}){
  const top=Math.max(1,...uso.por_dia.map(d=>d.acessos)),total=uso.por_dia.reduce((n,d)=>n+d.acessos,0)
  return <><dl><dt>Último acesso</dt><dd>{when(uso.ultimo_login)}</dd><dt>Última atividade</dt><dd>{when(uso.ultima_atividade)}</dd><dt>Acessos em 30 dias</dt><dd>{total}</dd><dt>Saídas em 30 dias</dt><dd>{uso.saidas}</dd><dt>Senhas erradas em 30 dias</dt><dd>{uso.falhas}</dd></dl>
    <h3>Acessos por dia</h3><div className="dias" role="img" aria-label={`Acessos por dia nos últimos 30 dias. Total ${total}, no máximo ${total?top:0} em um dia.`}>{uso.por_dia.map(d=><i key={d.dia} title={`${day(d.dia)}: ${d.acessos}`} style={{height:d.acessos?Math.max(6,d.acessos/top*64):2}}/>)}</div>
    <details><summary>Ver em números</summary>{total?<ul className="lista">{uso.por_dia.filter(d=>d.acessos).reverse().map(d=><li key={d.dia}>{day(d.dia)}<strong>{d.acessos}</strong></li>)}</ul>:<p>Nenhum acesso no período.</p>}</details></>
}
function Use({data}){
  return <><Usage uso={data.uso}/><h3>Ações por módulo em 30 dias</h3>{data.uso.por_modulo.length?<ul className="lista">{data.uso.por_modulo.map(m=><li key={m.modulo}>{m.modulo}<strong>{m.acoes}</strong></li>)}</ul>:<p>Nenhuma ação registrada.</p>}
    <h3>Sessões abertas</h3>{data.uso.sessoes.length?<ul className="lista">{data.uso.sessoes.map(s=><li key={s.id}><div>{s.place}<p className="ajuda">Aberta em {local(s.opened)} · último uso em {local(s.seen)}</p></div></li>)}</ul>:<p>Nenhuma.</p>}
    <p className="ajuda">São contados acessos e ações, não as telas abertas. Cada acesso fica por {data.uso.retencao} dias. A pessoa vê os próprios números em Minha conta.</p></>
}
const grouped=list=>Object.entries(list.reduce((o,x)=>({...o,[x.grupo]:[...(o[x.grupo]||[]),x]}),{}))
function Duties({items,many}){return grouped(items).map(([k,v])=><details key={k} open={!many&&v.length<8}><summary>{k} · {v.length}</summary><ul>{v.map(x=><li key={x.fabrica+x.id}>{x.nome}<small> · {x.fabrica_nome}</small></li>)}</ul></details>)}
const History=({data})=>data.historico.length?<ul className="lista">{data.historico.map((h,i)=><li key={i}><div><strong>{h.acao[0].toUpperCase()+h.acao.slice(1)}</strong><p className="ajuda">{local(h.quando)} · por {h.quem}</p>{h.info.length>0&&<dl>{h.info.map((x,n)=><React.Fragment key={n}><dt>{x.nome}</dt><dd>{x.valor}</dd></React.Fragment>)}</dl>}</div></li>)}</ul>:<p>Nenhuma mudança registrada.</p>

function Stop({data,session,kind,close,done}){
  const n=data.responsabilidades.length,[to,setTo]=useState('substituto'),off=kind==='inativar'
  return <Dialog title={`${off?'Inativar':'Suspender'} ${data.nome}?`} confirm={off?'Inativar usuário':'Suspender acesso'} danger close={close} run={async v=>{const r=await post('users/'+kind,{id:data.id,versao:data.versao,motivo:v.motivo,...(off||!v.volta?{}:{volta:v.volta}),...(n?{destino:to}:{}),...(n&&to==='substituto'?{substituto:v.substituto}:{})},session.csrf)
      await done(`${off?'Usuário inativado':'Acesso suspenso'}. ${r.encerradas} sessão(ões) encerrada(s).${r.passadas?` ${r.passadas} responsabilidade(s) passada(s).`:''}${r.soltas.length?` Atenção: ${r.soltas.length} ficou(aram) sem responsável.`:''}`)}}>{errors=><>
    <p>{off?'A pessoa sai das listas de escolha e não entra mais. O nome continua no histórico. Dá para reativar.':'As sessões terminam agora e a pessoa não entra até você reativar.'} As decisões já registradas não mudam.</p>
    <Input label="Motivo" name="motivo" required maxLength={300} help="Fica no histórico do cadastro." error={errors.motivo}/>
    {!off&&<Input label="Volta prevista (opcional)" name="volta" type="date" help="É um lembrete. A volta não é automática." error={errors.volta}/>}
    {n>0&&<><h3>{n===1?'1 responsabilidade em aberto':n+' responsabilidades em aberto'}</h3><Duties items={data.responsabilidades} many/>
      <fieldset className="escolha"><legend>O que fazer com elas</legend><label><input type="radio" name="_destino" checked={to==='substituto'} onChange={()=>setTo('substituto')}/> Passar para um substituto</label><label><input type="radio" name="_destino" checked={to==='ninguem'} onChange={()=>setTo('ninguem')}/> Deixar sem responsável</label></fieldset>
      {to==='substituto'?<UserPicker label="Substituto" name="substituto" search={q=>post('users/candidatos',{id:data.id,busca:q},session.csrf)} help="Só pessoas ativas nas mesmas fábricas."/>:<p role="alert" className="erro">Ninguém vai responder por estes itens. O aviso fica na lista de usuários até alguém assumir.</p>}</>}</>}</Dialog>
}
const TABS={dados:'Dados',acesso:'Acesso',uso:'Uso',responsabilidades:'Responsabilidades',historico:'Histórico'}
function Record({id,session,close,secret}){
  const [data,setData]=useState(null),[failed,fail]=useState(''),[message,notify]=useState(''),[tab,setTab]=useState('dados'),[ask,setAsk]=useState('')
  const load=(text,bad)=>{fail(bad||'');return post('users/ver',{id},session.csrf).then(d=>{setData(d);if(text!==undefined)notify(text)}).catch(e=>fail(e.message))}
  useEffect(()=>{load()},[id])
  const run=(op,text)=>async()=>{const r=await post('users/'+op,{id,...(op==='reativar'?{versao:data.versao}:{})},session.csrf);if(r.senha)secret(r);await load(text)}
  if(!data)return <><button onClick={close}>Voltar à lista</button><Failure text={failed}/>{!failed&&<p>Carregando…</p>}</>
  const on=data.situacao==='Ativo',n=data.responsabilidades.length
  function key(e){const k=Object.keys(TABS),i=k.indexOf(tab),to=e.key==='ArrowRight'?k[(i+1)%k.length]:e.key==='ArrowLeft'?k[(i+k.length-1)%k.length]:'';if(to){setTab(to);document.getElementById('aba-'+to)?.focus()}}
  return <><button onClick={close}>Voltar à lista</button>
    <h2>{data.nome}</h2><p className="selo">{data.situacao}{data.dono?' · Dono da instância':data.administrador?' · Administrador':''}{data.volta?' · volta prevista em '+day(data.volta):''}</p>
    <p role="status">{message}</p><Failure text={failed}/>
    {!on&&n>0&&<p role="alert" className="erro geral">{n} item(ns) sem responsável ativo. Passe a outra pessoa na aba Responsabilidades.</p>}
    {data.eu?<p>Este é o seu cadastro. Sua senha e suas sessões ficam em Minha conta.</p>:<div className="acoes">
      {on?<>{!data.dono&&<button onClick={()=>setAsk('suspender')}>Suspender</button>}<button onClick={()=>setAsk('senha')}>Redefinir senha</button><button disabled={!data.uso.sessoes.length} onClick={()=>setAsk('encerrar')}>Encerrar sessões</button></>:<button className="principal" onClick={()=>setAsk('reativar')}>Reativar</button>}
      {data.situacao!=='Inativo'&&!data.dono&&<button onClick={()=>setAsk('inativar')}>Inativar</button>}</div>}
    <div role="tablist" aria-label="Ficha do usuário" className="abas" onKeyDown={key}>{Object.entries(TABS).map(([k,v])=><button key={k} id={'aba-'+k} role="tab" aria-selected={tab===k} aria-controls="painel" tabIndex={tab===k?0:-1} onClick={()=>setTab(k)}>{v}</button>)}</div>
    <div id="painel" role="tabpanel" aria-labelledby={'aba-'+tab} key={tab+data.versao}>
      {tab==='dados'&&<Data {...{data,session}} done={load}/>}{tab==='acesso'&&<Reach {...{data,session}} done={load}/>}{tab==='uso'&&<Use data={data}/>}{tab==='historico'&&<History data={data}/>}
      {tab==='responsabilidades'&&(n?<><Duties items={data.responsabilidades}/><button onClick={()=>setAsk('transferir')}>Passar a outra pessoa</button></>:<p>Nada sob responsabilidade desta pessoa.</p>)}</div>
    {['suspender','inativar'].includes(ask)&&<Stop kind={ask} {...{data,session}} close={()=>setAsk('')} done={load}/>}
    {ask==='reativar'&&<Dialog title={`Reativar ${data.nome}?`} confirm="Reativar" close={()=>setAsk('')} run={run('reativar','Usuário reativado. Ele precisa entrar de novo.')}><p>A pessoa volta com os mesmos perfis. As sessões antigas não voltam. O que foi passado ao substituto continua com ele.</p></Dialog>}
    {ask==='senha'&&<Dialog title={`Redefinir a senha de ${data.nome}?`} confirm="Gerar senha provisória" danger close={()=>setAsk('')} run={run('senha','Senha provisória gerada.')}><p>A senha atual deixa de valer e as sessões terminam agora. Você verá a senha provisória uma vez.</p></Dialog>}
    {ask==='encerrar'&&<Dialog title={`Encerrar as sessões de ${data.nome}?`} confirm="Encerrar sessões" close={()=>setAsk('')} run={run('encerrar','Sessões encerradas.')}><p>A pessoa precisa entrar de novo em todos os navegadores. A senha não muda.</p></Dialog>}
    {ask==='transferir'&&<Dialog title="Passar as responsabilidades?" confirm="Passar tudo" close={()=>setAsk('')} run={async v=>{const r=await post('users/transferir',{id,substituto:v.substituto},session.csrf);await load(`${r.passadas} item(ns) passado(s).${r.soltas.length?` ${r.soltas.length} ficou(aram): a função no processo só passa a quem tem a mesma função.`:''}`)}}><p>Os {n} itens passam a outra pessoa. Autoria e decisões anteriores não mudam.</p><UserPicker label="Quem assume" name="substituto" search={q=>post('users/candidatos',{id,busca:q},session.csrf)}/></Dialog>}</>
}
export default function Users({session,registro}){
  const [data,setData]=useState(null),[failed,fail]=useState(''),[filter,setFilter]=useState({busca:'',situacao:'',perfil:'',fabrica:'',pagina:1}),[made,setMade]=useState(null),turn=useRef(0),open=registro,setOpen=id=>ir(rotaDe('Usuários',id))
  const load=()=>{const n=++turn.current;return post('users/lista',filter,session.csrf).then(d=>{if(n===turn.current){setData(d);fail('')}}).catch(e=>{if(n===turn.current)fail(e.message)})}
  useEffect(()=>{if(open)return;const t=setTimeout(load,filter.busca?250:0);return ()=>clearTimeout(t)},[filter,open])
  const set=d=>setFilter({...filter,pagina:1,...d}),pages=data?Math.max(1,Math.ceil(data.total/data.por_pagina)):1,filtered=filter.busca||filter.situacao||filter.perfil||filter.fabrica
  const select=(label,name,list,all='Todas')=><div className="campo"><label htmlFor={'f-'+name}>{label}</label><select id={'f-'+name} value={filter[name]} onChange={e=>set({[name]:e.target.value})}><option value="">{all}</option>{list.map(x=>typeof x==='string'?<option key={x}>{x}</option>:<option key={x.id} value={x.id}>{x.nome}</option>)}</select></div>
  return <Card title="Usuários" tag="Administração"><div className="largo">
    {made&&<Secret made={made} close={()=>setMade(null)}/>}
    {open==='novo'?<Fresh session={session} close={()=>setOpen('')} done={r=>{setMade(r);setOpen('')}}/>:open?<Record key={open} id={open} session={session} secret={setMade} close={()=>setOpen('')}/>:<>
      <p>O perfil diz o que a pessoa abre. A função diz em que etapa ela decide. Não há exclusão: quem sai fica inativo, e o histórico continua.</p>
      <Acoes><button type="button" onClick={()=>ir(rotaDe('Perfis'))}>Perfis</button><button type="button" className="principal" onClick={()=>setOpen('novo')}>Novo usuário</button></Acoes><Failure text={failed}/>
      {data?.avisos.length>0&&<section className="avisos" role="alert"><h2>Precisa de atenção</h2><ul>{data.avisos.map(a=><li key={a.id}><button className="ligacao" onClick={()=>setOpen(a.id)}>{a.nome}</button> · {a.situacao}{a.soltas?` · deixou ${a.soltas} item(ns) sem responsável`:''}{a.volta?` · volta prevista em ${day(a.volta)}`:''}</li>)}</ul></section>}
      <div className="filtros" role="search"><div className="campo"><label htmlFor="f-busca">Buscar por nome, login ou e-mail</label><input id="f-busca" type="search" value={filter.busca} maxLength={80} onChange={e=>set({busca:e.target.value})}/></div>
        {data&&<>{select('Situação','situacao',data.situacoes)}{select('Perfil','perfil',data.perfis,'Todos')}{select('Fábrica','fabrica',data.fabricas)}</>}</div>
      {!data?!failed&&<p>Carregando…</p>:<><p role="status">{data.total===1?'1 usuário':data.total+' usuários'}</p>
        {!data.usuarios.length?<p>{filtered?'Ninguém com estes filtros. Limpe a busca para ver todos.':'Nenhum usuário ainda. Crie o primeiro.'}</p>:<div className="rolagem" role="region" tabIndex={0} aria-label="Lista de usuários"><table className="matriz pessoas"><thead><tr>{['Nome','Login','Perfis','Situação','Último acesso','Última atividade'].map(h=><th key={h} scope="col">{h}</th>)}</tr></thead>
          <tbody>{data.usuarios.map(u=><tr key={u.id}><th scope="row"><button className="ligacao" onClick={()=>setOpen(u.id)}>{u.nome}</button><small>{u.fabricas.join(', ')||'Sem fábrica'}</small></th><td data-label="Login">{u.login||'—'}</td><td data-label="Perfis">{u.perfis.join(', ')||'Nenhum'}</td><td data-label="Situação">{u.situacao}{u.dono?' · Dono':''}</td><td data-label="Último acesso">{when(u.ultimo_acesso)}</td><td data-label="Última atividade">{when(u.ultima_atividade)}</td></tr>)}</tbody></table></div>}
        {pages>1&&<nav className="acoes" aria-label="Páginas"><button disabled={data.pagina<2} onClick={()=>setFilter({...filter,pagina:data.pagina-1})}>Anterior</button><span>Página {data.pagina} de {pages}</span><button disabled={data.pagina>=pages} onClick={()=>setFilter({...filter,pagina:data.pagina+1})}>Próxima</button></nav>}</>}</>}
  </div></Card>
}
