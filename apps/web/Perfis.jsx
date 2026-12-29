import React,{useEffect,useState} from 'react'
import {Etiqueta} from './componentes/selo.jsx'
import {Botao,Caixa,Selecao} from './componentes/base.jsx'
import {post} from './api.js'
import {Card,Input,Failure,useSend} from './Acesso.jsx'
import {Dialog} from './Dialogo.jsx'
import {categorias,telas,podeParte,PAGINA} from './telas.js'

const WRITE='grava'
// Recursos nas linhas, ações nas colunas. Marca com texto: não depende de cor.
function Matrix({data,value,change}){
  const kept=change?data.recursos:data.recursos.filter(r=>value[r.id]?.length)
  function flip(r,a){
    const now=new Set(value[r]||[])
    if(now.has(a)){now.delete(a);if(a==='Ler')now.clear()}else{now.add(a);now.add('Ler')}
    change({...value,[r]:data.acoes.filter(x=>now.has(x))})
  }
  if(!kept.length)return <p>Este perfil não abre nenhum recurso.</p>
  return <div className="rolagem" role="region" tabIndex={0} aria-label="Matriz de permissões"><table className="matriz">
    <caption>{change?'Marque o que o perfil pode. Marcar uma ação marca também Ler.':'O que este perfil pode em cada recurso.'}</caption>
    <thead><tr><th scope="col">Recurso</th>{data.acoes.map(a=><th key={a} scope="col">{a}{!data.leitura.includes(a)&&<small>{WRITE}</small>}</th>)}</tr></thead>
    <tbody>{kept.map(r=><tr key={r.id}><th scope="row">{r.nome}<small>{r.sobre}</small></th>
      {data.acoes.map(a=>{const on=(value[r.id]||[]).includes(a);return <td key={a}>{change?<Caixa type="checkbox" checked={on} aria-label={`${r.nome} · ${a}`} onChange={()=>flip(r.id,a)}/>:on?<span className="sim">Sim</span>:<span className="nao" aria-label="Não">–</span>}</td>})}</tr>)}</tbody></table></div>
}
function Preview({session,id,close}){
  const [data,set]=useState(null),[failed,fail]=useState('')
  useEffect(()=>{post('profiles/ver',{id},session.csrf).then(set).catch(e=>fail(e.message))},[id])
  // As telas saem do mesmo registro do menu, com o que o servidor diz que o perfil abre.
  const mostra=grava=>categorias.map(c=>[c.nome,telas.filter(t=>t.categoria===c.chave&&t.partes.some(p=>podeParte(p,data,{editorial:true})&&(p.modulo?!!data.modulos[p.modulo]?.gravar:data.gravam.includes(PAGINA[p.pagina]||p.pagina))===grava)).map(t=>t.nome)]).filter(([,l])=>l.length)
  return <section aria-live="polite"><h3>Ver como {data?.perfil.nome||'este perfil'}</h3><Failure text={failed}/>
    {!data?!failed&&<p>Carregando…</p>:<>
      <p>Só uma prévia do menu e das ações. Você continua com a sua identidade e nada é aberto.</p>
      {[[true,'Pode usar','Nenhuma tela com gravação'],[false,'Só consulta','Nenhuma']].map(([g,t,n])=>{const l=mostra(g);return <React.Fragment key={t}><h4>{t}</h4>{l.length?<dl>{l.map(([c,x])=><React.Fragment key={c}><dt>{c}</dt><dd>{x.join(', ')}</dd></React.Fragment>)}</dl>:<p>{n}</p>}</React.Fragment>})}</>}
    <Botao type="button" onClick={close}>Fechar prévia</Botao></section>
}
function Adjust({data,profile,session,done,close}){
  const [grid,setGrid]=useState(profile.matriz)
  const s=useSend(async v=>{await post('profiles/ajustar',{id:profile.id,nome:v.nome,resumo:v.resumo,alcance:v.alcance||profile.alcance,matriz:grid,versao:profile.versao},session.csrf);done(`Perfil ${v.nome.trim()} salvo. Vale na próxima ação de quem o usa.`)})
  return <form className="ficha" onSubmit={s.submit} noValidate><Failure text={s.message}/>
    <Input label="Nome do perfil" name="nome" required maxLength={60} defaultValue={profile.nome} error={s.errors.nome}/>
    <Input label="Para que serve" name="resumo" maxLength={300} defaultValue={profile.resumo} error={s.errors.resumo}/>
    <div className="campo"><label htmlFor="campo-alcance">Alcance</label><Selecao id="campo-alcance" name="alcance" defaultValue={profile.alcance} disabled={profile.pessoas>0}>{data.alcances.map(a=><option key={a.id} value={a.id}>{a.nome}</option>)}</Selecao>
      <p className="ajuda">{profile.pessoas>0?'O alcance só muda enquanto ninguém usa o perfil.':'Quando o alcance é por escolha, os escritórios, setores ou agentes são indicados para cada pessoa.'}</p></div>
    {s.errors.matriz&&<p className="erro">{s.errors.matriz}</p>}
    <Matrix data={data} value={grid} change={setGrid}/>
    <div className="acoes"><Botao className="principal" disabled={s.busy}>{s.busy?'Salvando…':'Salvar perfil'}</Botao><Botao type="button" onClick={close}>Cancelar</Botao></div></form>
}
export default function Profiles({session,go}){
  const [data,setData]=useState(null),[failed,fail]=useState(''),[message,notify]=useState(''),[id,pick]=useState('operador'),[mode,setMode]=useState('')
  const load=text=>{fail('');return post('profiles/lista',{},session.csrf).then(d=>{setData(d);if(text)notify(text)}).catch(e=>fail(e.message))}
  useEffect(()=>{load()},[session.csrf])
  const p=data?.perfis.find(x=>x.id===id)||data?.perfis[0]
  const close=()=>setMode('')
  return <Card title="Perfis" tag="Administração">
    <p>O perfil abre portas: diz o que a pessoa vê e em que pode mexer. A função no processo decide etapas: quem aprova, revisa ou testa uma entrega. Uma não substitui a outra. Aprovar entrega sempre exige a função Operações e nunca é feito por quem escreveu.</p>
    <p>Uma pessoa pode ter vários perfis, que se somam. Uma negação explícita vence.</p>
    <p role="status">{message}</p><Failure text={failed}/>
    {failed&&!data&&<Botao onClick={()=>load()}>Tentar de novo</Botao>}
    {!data?!failed&&<p>Carregando…</p>:<div className="duas">
      <nav aria-label="Perfis">{[['Prontos',true],['Da sua instância',false]].map(([title,ready])=>{const list=data.perfis.filter(x=>x.pronto===ready);return <React.Fragment key={title}><h2>{title}</h2>
        {list.length?list.map(x=><Botao key={x.id} type="button" aria-pressed={x.id===p.id} onClick={()=>{pick(x.id);close();notify('')}}>{x.nome}<small>{x.pessoas===1?'1 pessoa':x.pessoas+' pessoas'}</small></Botao>):<p>Nenhum ainda. Copie um perfil pronto e ajuste.</p>}</React.Fragment>})}</nav>
      <article key={p.id}><h2>{p.nome}</h2><p className="selo">{p.pronto?'Pronto · só leitura':'Da sua instância'} · {p.alcance_nome}</p>
        <p>{p.resumo}</p><p><strong>Não pode:</strong> {p.nao}</p>
        {mode==='ajustar'?<Adjust key={p.versao} {...{data,session,close}} profile={p} done={t=>{close();load(t)}}/>:<>
          <div className="acoes">{p.id!=='administrador'&&<Botao onClick={()=>setMode('copiar')}>Copiar e ajustar</Botao>}
            <Botao onClick={()=>setMode('ver')}>Ver como este perfil</Botao>
            {!p.pronto&&<><Botao onClick={()=>setMode('ajustar')}>Ajustar</Botao><Botao onClick={()=>setMode('arquivar')}>Arquivar</Botao></>}</div>
          {mode==='ver'&&<Preview {...{session,close}} id={p.id}/>}
          {p.id==='administrador'&&<p>Vale para a instância inteira e soma tudo o que os outros perfis dão, além de usuários e perfis. É concedido no cadastro da pessoa.</p>}
          <Matrix data={data} value={p.matriz}/></>}
      </article></div>}
    {mode==='copiar'&&<Dialog title={`Copiar ${p.nome}?`} confirm="Criar cópia" close={close} run={async v=>{const r=await post('profiles/copiar',{base:p.id,nome:v.nome,resumo:v.resumo},session.csrf);await load('Cópia criada. Ajuste e salve.');pick(r.id);setTimeout(()=>setMode('ajustar'))}}>{errors=><>
      <p>A cópia começa com as mesmas ações. Ninguém muda de acesso até você dar o novo perfil a uma pessoa.</p>
      <Input label="Nome do novo perfil" name="nome" required maxLength={60} error={errors.nome}/><Input label="Para que serve" name="resumo" maxLength={300} defaultValue={p.resumo} error={errors.resumo}/></>}</Dialog>}
    {mode==='arquivar'&&<Dialog title={`Arquivar ${p.nome}?`} confirm="Arquivar perfil" danger close={close} run={async()=>{await post('profiles/arquivar',{id:p.id},session.csrf);pick('operador');await load('Perfil arquivado.')}}><p>{p.pessoas?`${p.pessoas} pessoa(s) usam este perfil. Troque o perfil delas antes.`:'Ele sai da lista de escolha. O registro das mudanças continua.'}</p></Dialog>}
  </Card>
}
// Perfis de uma pessoa em uma fábrica, com o alcance logo abaixo de cada perfil que pede escolha.
export function ProfilePicker({profiles,places,value,change}){
  const {ids,scopes}=value
  function flip(p){const on=ids.includes(p.id),next={...scopes};if(on)delete next[p.id];change({ids:on?ids.filter(i=>i!==p.id):[...ids,p.id],scopes:next})}
  function place(p,x){const now=scopes[p.id]||[];change({ids,scopes:{...scopes,[p.id]:now.includes(x)?now.filter(i=>i!==x):[...now,x]}})}
  return <fieldset className="escolha"><legend>Perfis</legend>{profiles.map(p=><div key={p.id}><label><Caixa type="checkbox" checked={ids.includes(p.id)} onChange={()=>flip(p)}/> {p.name}</label><p className="ajuda">{p.summary}</p>
    {ids.includes(p.id)&&places[p.scope]&&<fieldset className="alcance"><legend>{{escritorios:'Escritórios',setores:'Setores',agentes:'Agentes'}[p.scope]} de {p.name}</legend>
      {places[p.scope].length?places[p.scope].map(x=><label key={x.id}><Caixa type="checkbox" checked={(scopes[p.id]||[]).includes(x.id)} onChange={()=>place(p,x.id)}/> {x.name}</label>):<p>Nada cadastrado ainda. Cadastre primeiro na Estrutura.</p>}</fieldset>}</div>)}</fieldset>
}
