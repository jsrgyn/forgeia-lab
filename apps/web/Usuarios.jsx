import React,{useEffect,useRef,useState} from 'react'
import {Botao,Caixa,Selecao} from './componentes/base.jsx'
import {post} from './api.js'
import {local} from './metrics.mjs'
import {ir,comRegistro} from './rotas.js'
import {rotaDe} from './telas.js'
import {Acoes} from './Acoes.jsx'
import {Input} from './Acesso.jsx'
import {Dialog,avisar} from './Dialogo.jsx'
import {Campo,Dados,Estado,Procura} from './Pecas.jsx'
import Lista,{Quadro} from './Lista.jsx'
import Formulario from './Formulario.jsx'
import Ficha,{useRegistro} from './Ficha.jsx'
import {ProfilePicker} from './Perfis.jsx'
import {Vindo,origem,voltar} from './Dependencias.jsx'

const day=v=>v?new Date(v.length>10?v:v+'T12:00:00').toLocaleDateString('pt-BR'):''
const when=v=>v?local(v):'Nunca'

// Senha provisória: aparece uma vez, com o que fazer com ela.
function Secret({made,close,session}){
  const de=origem(session),volta=de&&made.id&&<Botao type="button" className="principal" onClick={()=>{close();voltar(session,de.item,{id:made.id,nome:made.nome})}}>Voltar para {de.titulo||'a tela anterior'}</Botao>
  const [copied,mark]=useState(''),title=useRef(null)
  // A senha só aparece uma vez: a página vai até ela, onde quer que a pessoa esteja.
  useEffect(()=>{title.current?.focus({preventScroll:true});title.current?.scrollIntoView({block:'center'})},[made])
  return <section className="segredo"><h2 ref={title} tabIndex={-1}>Senha provisória</h2>
    {made.senha?<><p>Entregue o login e a senha à pessoa por um meio seguro. A senha vale {made.horas} horas, só para o primeiro acesso, e <strong>não aparece de novo</strong>.</p>
      <dl><dt>Login</dt><dd>{made.login}</dd><dt>Senha</dt><dd><code>{made.senha}</code></dd></dl>
      <div className="acoes"><Botao onClick={()=>navigator.clipboard.writeText(made.senha).then(()=>mark('Senha copiada.')).catch(()=>mark('Não foi possível copiar. Selecione o texto.'))}>Copiar senha</Botao>{volta||<Botao onClick={close}>Já entreguei</Botao>}</div><p role="status">{copied}</p></>:
      <><p>Usuário criado. Na simulação não há senha: a pessoa aparece na lista de escolha da entrada.</p>{volta||<Botao onClick={close}>Entendi</Botao>}</>}</section>
}
// Fábricas de uma pessoa: função, perfis e alcance de cada uma.
function Links({options,value,change}){
  const free=options.fabricas.filter(f=>!value.some(v=>v.fabrica===f.id)),[next,pick]=useState('')
  const set=(i,d)=>change(value.map((v,n)=>n===i?{...v,...d}:v))
  return <>{value.map((v,i)=>{const f=options.fabricas.find(x=>x.id===v.fabrica);return <fieldset key={v.fabrica} className="escolha fabrica"><legend>{f?.nome||'Fábrica'}</legend>
      <div className="campo"><label htmlFor={'funcao-'+v.fabrica}>Função no processo</label><Selecao id={'funcao-'+v.fabrica} value={v.funcao} onChange={e=>set(i,{funcao:e.target.value})}><option value="">Nenhuma</option>{options.funcoes.map(x=><option key={x}>{x}</option>)}</Selecao>
        <p className="ajuda">Decide etapas: quem aprova, revisa ou testa. Não abre telas.</p></div>
      <ProfilePicker profiles={options.perfis} places={f?.lugares||{}} value={{ids:v.perfis,scopes:v.alcance}} change={x=>set(i,{perfis:x.ids,alcance:x.scopes})}/>
      <Botao type="button" onClick={()=>change(value.filter((_,n)=>n!==i))}>Tirar desta fábrica</Botao></fieldset>})}
    {free.length>0&&<div className="campo"><label htmlFor="mais-fabrica">{value.length?'Incluir em outra fábrica':'Fábrica'}</label><div className="com-botao"><Selecao id="mais-fabrica" value={next} onChange={e=>pick(e.target.value)}><option value="">Selecione</option>{free.map(f=><option key={f.id} value={f.id}>{f.nome}</option>)}</Selecao>
      <Botao type="button" disabled={!next} onClick={()=>{change([...value,{fabrica:next,funcao:'',perfis:[],alcance:{}}]);pick('')}}>Incluir</Botao></div></div>}</>
}
function useOptions(session){
  const [data,set]=useState(null),[failed,fail]=useState('')
  useEffect(()=>{post('users/opcoes',{},session.csrf).then(set).catch(e=>fail(e.message))},[session.csrf])
  return [data,failed]
}
const ADMIN='Cuida de usuários, perfis e parâmetros de todas as fábricas. Dentro de uma fábrica, só vê os dados se participar dela.'
const DADOS=[{nome:'nome',rotulo:'Nome completo',obrigatorio:true,max:120},{nome:'email',rotulo:'E-mail',tipo:'email',obrigatorio:true,max:254,ajuda:'Serve para entrar. Nada é enviado.'},{nome:'login',rotulo:'Login',obrigatorio:true,max:40,ajuda:'Trocar o login não muda o histórico.'}]
const fabricas=options=>({nome:'fabricas',rotulo:'Fábricas',desenha:({valor,mudar})=><Links options={options} value={valor} change={mudar}/>})
const administra={nome:'administrador',rotulo:'Administrador da instância',tipo:'sim',largo:true,ajuda:ADMIN}

function Fresh({session,done,close,copia}){
  const [options,failed]=useOptions(session),tocou=useRef(false),muda=useRef(null)
  const de=useRegistro(id=>post('users/ver',{id},session.csrf),copia)
  if(!options||copia&&!de.dado)return failed||de.erro?<Estado tipo="erro" texto={failed||de.erro}/>:<Estado tipo="carregando"/>
  const sugere=nome=>{if(!tocou.current&&nome.trim())post('users/sugerir',{nome},session.csrf).then(r=>{if(!tocou.current)muda.current?.(v=>({...v,login:r.login}))}).catch(()=>{})}
  const inicio=copia?{fabricas:de.dado.vinculos.map(v=>({fabrica:v.fabrica,funcao:v.funcao,perfis:v.perfis||[],alcance:v.alcance||{}})),administrador:false}:{fabricas:options.fabricas.length===1?[{fabrica:options.fabricas[0].id,funcao:'',perfis:[],alcance:{}}]:[],administrador:false}
  return <Formulario titulo={copia?'Novo usuário com o acesso de '+de.dado.nome:'Novo usuário'} botao="Criar usuário" fechar={close} inicial={{nome:'',email:'',login:'',...inicio}}
    grupos={[{titulo:'Dados',campos:[{...DADOS[0],saiu:sugere},DADOS[1],{...DADOS[2],ajuda:'Sugerido a partir do nome. Você pode mudar.',puxa:()=>{tocou.current=true}}]},{titulo:'Acesso',campos:[administra,fabricas(options)]}]}
    salvar={v=>post('users/criar',v,session.csrf)} depois={done}>{(v,setV)=>{muda.current=setV}}</Formulario>
}
const lido=async(id,session)=>post('users/ver',{id},session.csrf)
function Data({data,session,done}){
  return <Formulario grupos={[{campos:DADOS}]} inicial={{nome:data.nome,email:data.email||'',login:data.login||''}} versao={data.versao} botao="Salvar dados"
    reler={async()=>{const d=await lido(data.id,session);return {valores:{nome:d.nome,email:d.email||'',login:d.login||''},versao:d.versao}}}
    salvar={(v,versao)=>post('users/salvar',{id:data.id,versao,...v},session.csrf)} depois={()=>done('Dados salvos.')}><p className="ajuda">Cadastro criado em {local(data.criado)}.</p></Formulario>
}
const acesso=d=>({administrador:d.administrador,fabricas:d.vinculos.map(v=>({fabrica:v.fabrica,funcao:v.funcao,perfis:v.perfis||[],alcance:v.alcance||{}}))})
function Reach({data,session,done}){
  const [options,failed]=useOptions(session),[edit,setEdit]=useState(false)
  if(edit)return options?<Formulario grupos={[{campos:[...(data.dono?[]:[administra]),{...fabricas(options),mostra:v=>v.map(x=>options.fabricas.find(f=>f.id===x.fabrica)?.nome+': '+(x.perfis.map(p=>options.perfis.find(o=>o.id===p)?.name).join(', ')||'sem perfil')+(x.funcao?', função '+x.funcao:'')).join('; ')}]}]} inicial={acesso(data)} versao={data.versao} botao="Salvar acesso" fechar={()=>setEdit(false)}
      reler={async()=>{const d=await lido(data.id,session);return {valores:acesso(d),versao:d.versao}}} salvar={(v,versao)=>post('users/acesso',{id:data.id,versao,administrador:data.administrador,...v},session.csrf)} depois={()=>done('Acesso salvo. Vale na próxima ação da pessoa.')}/>:<Estado tipo={failed?'erro':'carregando'} texto={failed}/>
  return <><p>{data.dono?'Dono da instância. Já soma tudo o que os perfis dão.':data.administrador?'Administrador da instância. Já soma tudo o que os perfis dão.':'Não administra a instância.'}</p>
    {!data.vinculos.length&&<p>Não participa de nenhuma fábrica. Mude o acesso para incluir.</p>}
    {data.vinculos.map(v=><section key={v.fabrica}><h3>{v.nome}</h3>
      <Dados itens={[['Função no processo',(v.funcao||'Nenhuma')+(v.responde?' · responde por ela':'')],['Perfis',v.nomes.join(', ')||'Nenhum'],...Object.entries(v.alcance_nomes).map(([k,x])=>['Alcance de '+k,x.join(', ')])]}/>
      {v.bloqueado&&<p role="alert">Bloqueado só nesta fábrica. <Botao type="button" onClick={()=>post('users/desbloquear',{id:data.id,fabrica:v.fabrica},session.csrf).then(()=>done('Desbloqueado.')).catch(e=>avisar(e.message))}>Desbloquear</Botao></p>}
      <h3>O que pode fazer</h3>{v.efetivo.length?<ul>{v.efetivo.map(x=><li key={x}>{x}</li>)}</ul>:<p>Nada, enquanto não tiver um perfil.</p>}</section>)}
    {data.eu?<p>Ninguém muda o próprio acesso. Peça a outro administrador.</p>:data.situacao==='Inativo'?<p>Reative o usuário para mudar o acesso.</p>:<Botao type="button" className="principal" onClick={()=>setEdit(true)}>Mudar acesso</Botao>}</>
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
      <fieldset className="escolha"><legend>O que fazer com elas</legend><label><Caixa type="radio" name="_destino" checked={to==='substituto'} onChange={()=>setTo('substituto')}/> Passar para um substituto</label><label><Caixa type="radio" name="_destino" checked={to==='ninguem'} onChange={()=>setTo('ninguem')}/> Deixar sem responsável</label></fieldset>
      {to==='substituto'?<Pessoa rotulo="Substituto" ajuda="Só pessoas ativas nas mesmas fábricas." {...{data,session}}/>:<p role="alert" className="erro">Ninguém vai responder por estes itens. O aviso fica na lista de usuários até alguém assumir.</p>}</>}</>}</Dialog>
}
function Pessoa({rotulo,ajuda,data,session}){
  const [v,muda]=useState('')
  return <Campo rotulo={rotulo} ajuda={ajuda} obrigatorio>{liga=><Procura liga={liga} name="substituto" valor={v} nome={v&&nomes.get(v)} mudar={(id,o)=>{if(o)nomes.set(id,o.nome);muda(id)}} vazio="Ninguém ativo encontrado." procurar={q=>post('users/candidatos',{id:data.id,busca:q},session.csrf).then(r=>r.pessoas)}/>}</Campo>
}
const nomes=new Map()
function Record({id,session,secret,mudou}){
  const r=useRegistro(x=>lido(x,session),id),data=r.dado,[ask,setAsk]=useState('')
  const load=async t=>{if(t)avisar(t);mudou();await r.reler()}
  const run=(op,text)=>async()=>{const x=await post('users/'+op,{id,...(op==='reativar'?{versao:data.versao}:{})},session.csrf);if(x.senha)secret(x);await load(text)}
  const on=data?.situacao==='Ativo',n=data?.responsabilidades.length||0,fim={...{data,session},close:()=>setAsk('')}
  const acoes=!data||data.eu?[]:[{nome:'Reativar',principal:true,some:on,fazer:()=>setAsk('reativar')},{nome:'Suspender',some:!on||data.dono,fazer:()=>setAsk('suspender')},{nome:'Inativar',some:data.situacao==='Inativo'||data.dono,fazer:()=>setAsk('inativar')},
    {nome:'Redefinir senha',some:!on,motivo:data.dono?'só o próprio dono define a senha dele.':'',fazer:()=>setAsk('senha')},{nome:'Encerrar sessões',some:!on||!data.uso.sessoes.length,fazer:()=>setAsk('encerrar')},{nome:'Duplicar',fazer:()=>ir(comRegistro('novo',rotaDe('Usuários')+'?de='+id))}]
  return <Ficha {...r} resumido={data&&{ultimas:data.historico.map(h=>({titulo:h.acao[0].toUpperCase()+h.acao.slice(1),quando:local(h.quando)+' · por '+h.quem}))}} titulo={data?.nome} resumo={data?.eu&&'Este é o seu cadastro. Sua senha e suas sessões ficam em Minha conta.'} situacao={data?.situacao} acoes={acoes}
    abas={data?{dados:{nome:'Dados',mostra:()=><Data key={data.versao} {...{data,session}} done={load}/>},acesso:{nome:'Acesso',mostra:()=><Reach key={data.versao} {...{data,session}} done={load}/>},uso:{nome:'Uso',mostra:()=><Use data={data}/>},
      responsabilidades:{nome:'Responsabilidades',mostra:()=>n?<><Duties items={data.responsabilidades}/><Botao type="button" onClick={()=>setAsk('transferir')}>Passar a outra pessoa</Botao></>:<p>Nada sob responsabilidade desta pessoa.</p>},historico:{nome:'Histórico',mostra:()=><History data={data}/>}}:{}}>
    {data&&<>{(data.dono||data.administrador||data.volta)&&<p>{[data.dono?'Dono da instância':data.administrador&&'Administrador',data.volta&&'volta prevista em '+day(data.volta)].filter(Boolean).join(' · ')}</p>}
    {!on&&n>0&&<p role="alert" className="erro">{n} item(ns) sem responsável ativo. Passe a outra pessoa na aba Responsabilidades.</p>}</>}
    {['suspender','inativar'].includes(ask)&&<Stop kind={ask} {...fim} done={load}/>}
    {ask==='reativar'&&<Dialog title={`Reativar ${data.nome}?`} confirm="Reativar" close={()=>setAsk('')} run={run('reativar','Usuário reativado. Ele precisa entrar de novo.')}><p>A pessoa volta com os mesmos perfis. As sessões antigas não voltam. O que foi passado ao substituto continua com ele.</p></Dialog>}
    {ask==='senha'&&<Dialog title={`Redefinir a senha de ${data.nome}?`} confirm="Gerar senha provisória" danger close={()=>setAsk('')} run={run('senha','Senha provisória gerada.')}><p>A senha atual deixa de valer e as sessões terminam agora. Você verá a senha provisória uma vez.</p></Dialog>}
    {ask==='encerrar'&&<Dialog title={`Encerrar as sessões de ${data.nome}?`} confirm="Encerrar sessões" close={()=>setAsk('')} run={run('encerrar','Sessões encerradas.')}><p>A pessoa precisa entrar de novo em todos os navegadores. A senha não muda.</p></Dialog>}
    {ask==='transferir'&&<Dialog title="Passar as responsabilidades?" confirm="Passar tudo" close={()=>setAsk('')} run={async v=>{const x=await post('users/transferir',{id,substituto:v.substituto},session.csrf);await load(`${x.passadas} item(ns) passado(s).${x.soltas.length?` ${x.soltas.length} ficou(aram): a função no processo só passa a quem tem a mesma função.`:''}`)}}><p>Os {n} itens passam a outra pessoa. Autoria e decisões anteriores não mudam.</p><Pessoa rotulo="Quem assume" {...{data,session}}/></Dialog>}</Ficha>
}
const Avisos=({d})=>d?.avisos.length?<section className="atencao" role="alert"><h2>Precisa de atenção</h2><ul>{d.avisos.map(a=><li key={a.id}><Botao type="button" className="ligacao" onClick={()=>ir(comRegistro(a.id))}>{a.nome}</Botao> · {a.situacao}{a.soltas?` · deixou ${a.soltas} item(ns) sem responsável`:''}{a.volta?` · volta prevista em ${day(a.volta)}`:''}</li>)}</ul></section>:null
export default function Users({session,registro,consulta}){
  const [made,setMade]=useState(null),[vez,recarrega]=useState(0),mudou=()=>recarrega(n=>n+1),fecha=()=>{voltar(session)||ir(comRegistro())}
  const lista=<Lista nome={['usuário','usuários']} ler={p=>post('users/lista',p,session.csrf)} aberto={registro} vez={vez} busca="Buscar por nome, login ou e-mail" topo={d=><Avisos d={d}/>} padrao={{ordem:'nome'}}
    colunas={[{chave:'nome',nome:'Nome',ordem:true,abaixo:u=>u.fabricas.join(', ')||'Sem fábrica'},{chave:'login',nome:'Login',ordem:true},{chave:'perfis',nome:'Perfis',mostra:u=>u.perfis.join(', ')||'Nenhum'},{chave:'situacao',nome:'Situação',ordem:true,mostra:u=>u.situacao+(u.dono?' · Dono':'')},{chave:'ultimo_acesso',nome:'Último acesso',ordem:true,mostra:u=>when(u.ultimo_acesso)},{chave:'ultima_atividade',nome:'Última atividade',ordem:true,mostra:u=>when(u.ultima_atividade)}]}
    filtros={[{chave:'situacao',nome:'Situação',todos:'Todas'},{chave:'perfil',nome:'Perfil'},{chave:'fabrica',nome:'Fábrica',todos:'Todas'}]} vazio={{titulo:'Nenhum usuário ainda',texto:'Crie o primeiro com o botão Novo usuário.'}}/>
  return <><Acoes principal={{nome:'Novo usuário',fazer:()=>ir(comRegistro('novo'))}} outras={[{nome:'Perfis',fazer:()=>ir(rotaDe('Perfis'))}]}/>
    {made&&<div className="padrao"><Secret session={session} made={made} close={()=>setMade(null)}/></div>}
    <Quadro lista={lista} registro={registro==='novo'?<article className="registro" aria-label="Novo usuário"><Vindo session={session}/><Fresh key={consulta.de||''} session={session} copia={consulta.de} close={fecha} done={(r,v)=>{setMade({...r,nome:v.nome});mudou();return ir(comRegistro(),{forcar:true})}}/></article>:registro?<Record key={registro} id={registro} session={session} secret={setMade} mudou={mudou}/>:null}/></>
}
