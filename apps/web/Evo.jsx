// Tela descrita pelo servidor: seções com lista paginada, registros, tabelas e operações, sem HTML bruto.
import React,{useContext,useEffect,useId,useRef,useState} from 'react'
import {AreaTexto,Botao,Caixa,Selecao} from './componentes/base.jsx'
import {Permission} from './permissao.js'
import {Controle,Entregue,Field,conferir} from './campos.jsx'
import {confirmar} from './Dialogo.jsx'
import {Detalhes,Procura,Tabela,Valor,trechos} from './Pecas.jsx'
import {Colecao,Resultado,Tela,baixar,usePagina,Paginas} from './Colecao.jsx'
import {Acoes} from './Acoes.jsx'
import Elo from './Elo.jsx'
import {rotaDe} from './telas.js'
import {nomeado} from './nomes.js'
import {Preview} from './Markdown.jsx'
import {chama} from './chamada.js'
import {textoSalvo} from './Escrever.jsx'
import {widgets} from './Widgets.jsx'
import {umClique,useEtapas} from './Etapas.jsx'

async function collect(form,fields){
 const f=new FormData(form),out={}
 for(const x of fields){
  if(x.type==='checkbox')out[x.name]=f.has(x.name)
  else if(['file','textfile'].includes(x.type)){
   const file=f.get(x.name)
   if(!file?.size)continue
   if(file.size>1200000)throw Error('Arquivo acima de 1,2 MB')
   if(x.type==='textfile')out[x.name]=await file.text()
   else{const b=new Uint8Array(await file.arrayBuffer());let s='';for(let i=0;i<b.length;i+=8192)s+=String.fromCharCode(...b.subarray(i,i+8192));out[x.name]=btoa(s);out[x.name+'_name']=file.name}
  }
  else if(x.type==='multi')out[x.name]=f.getAll(x.name)
  else{
   const v=f.get(x.name)
   if(v===''||v===null){if(!x.optional&&x.type!=='textarea')out[x.name]='';continue}
   out[x.name]=x.type==='number'?Number(v):x.type==='json'?JSON.parse(v):v
  }
 }
 return out
}
const deOpcao=o=>typeof o==='object'?{id:o.id,name:o.name}:{id:o,name:o}
// Campo com mais opções do que cabem: a escolha vira busca no servidor.
function Longa({x,liga,caminho,mudar,valor}){
 const t=useContext(Tela),[n,nomear]=useState(()=>x.options.map(deOpcao).find(o=>o.id===valor)?.name||'')
 return <Procura liga={liga} valor={valor} nome={n} mudar={(id,o)=>{nomear(o?.nome||'');mudar(id,o)}} procurar={q=>chama(t.session,t.area,'colecao',{caminho:[...caminho,x.name,'options'],busca:q.slice(0,80),tamanho:50,contexto:t.contexto||{}}).then(r=>r.itens.map(deOpcao))}/>
}
function Escolha({x,caminho}){
 const [v,muda]=useState(x.value||'')
 return <Controle label={x.label} name={x.name} ajuda={x.help} obrigatorio={!x.optional}>{liga=><><Caixa type="hidden" name={x.name} value={v} data-falta={!x.optional&&!v||undefined}/><Longa {...{x,liga,caminho}} valor={v} mudar={muda}/></>}</Controle>
}
function Varias({x,caminho}){
 const [mais,somar]=useState([]),id=useId(),todas=[...mais,...x.options.map(deOpcao).filter(o=>!mais.some(m=>m.id===o.id))]
 return <fieldset className="varios"><legend>{x.label}</legend>{x.help&&<p className="ajuda">{x.help}</p>}{x.opcoes_total&&<div className="campo"><label htmlFor={id}>Procurar entre {x.opcoes_total} opções</label><Longa {...{x,caminho}} liga={{id}} valor="" mudar={(i,o)=>o&&somar(l=>[{id:i,name:o.nome,marcado:true},...l.filter(y=>y.id!==i)])}/></div>}
  <div className="marcas">{todas.length?todas.map(o=><label key={o.id}><Caixa type="checkbox" name={x.name} value={o.id} defaultChecked={o.marcado||(x.value||[]).includes(o.id)}/> {nomeado(o.name)}</label>):'Ainda não há opções cadastradas.'}</div></fieldset>
}
function Input({x,caminho}){
 if(x.type==='checkbox')return <div className="campo marcar"><label><Caixa type="checkbox" name={x.name} defaultChecked={!!x.value}/> {x.label}</label>{x.help&&<p className="ajuda">{x.help}</p>}</div>
 if(x.type==='multi')return <Varias {...{x,caminho}}/>
 if(x.opcoes_total)return <Escolha {...{x,caminho}}/>
 if(x.type==='markdown')return <Field name={x.name} label={x.label} type="markdown" ajuda={x.help} optional={x.optional} value={x.value||''} maxLength={x.max} modelo={x.modelo} rascunho={x.rascunho} compacta={x.compacta}/>
 return <Controle label={x.label} name={x.name} ajuda={x.help} obrigatorio={!x.optional}>{liga=>x.options?<Selecao {...liga} name={x.name} defaultValue={x.value} required={!x.optional}><option value="">{x.options.length?'Selecione':'Ainda não há opções'}</option>
   {x.options.map(o=>typeof o==='string'?<option key={o} value={o}>{nomeado(o)}</option>:<option key={o.id} value={o.id}>{nomeado(o.name)}</option>)}</Selecao>
  :['textarea','json'].includes(x.type)?<AreaTexto {...liga} name={x.name} rows={x.rows||4} defaultValue={x.value} required={!x.optional}/>
  :<Caixa {...liga} name={x.name} type={x.type==='textfile'?'file':x.type||'text'} defaultValue={x.value} required={!x.optional} min={x.min} max={x.max} step={x.step||(x.type==='number'?'any':undefined)} accept={x.accept}/>}</Controle>
}
export function EvoForm({f,run,caminho=[]}){
 const [error,fail]=useState(''),[erros,setErros]=useState({}),trava=useRef(false)
 const et=useEtapas({itens:f.fields.map(x=><Input key={x.name} x={x} caminho={[...caminho,'forms',f.title,'fields']}/>),opcional:i=>!!i.props.x.optional&&!i.props.x.a_vista,chave:[location.pathname,...caminho,f.title,JSON.stringify(f.extra||{})].join('|')})
 return <form className="decision" aria-label={f.title} noValidate onClickCapture={umClique} onInput={e=>et.anota(e.currentTarget)} onSubmit={async e=>{
  e.preventDefault();fail('');const form=e.currentTarget
  if(trava.current||et.avanca(form,setErros))return
  const ruins=conferir(form);setErros(ruins);if(Object.keys(ruins).length)return et.aponta(ruins)
  let args;try{args=await collect(form,f.fields)}catch(x){return fail(x instanceof SyntaxError?'O texto não está no formato JSON. Confira aspas, vírgulas e chaves.':x.message)}
  trava.current=true
  try{if(f.confirm&&!await pergunta(f))return;if(await run(f.op,{...f.extra,...args})){textoSalvo(form);et.pronto()}}finally{trava.current=false}
 }}><Entregue erros={erros}>{et.corpo}</Entregue>{error&&<p role="alert">{error}</p>}<div className="acoes"><Botao>{et.ultimo?f.title:'Continuar'}</Botao>{et.voltar}</div></form>
}
const pergunta=a=>confirmar({titulo:a.title+'?',texto:typeof a.confirm==='string'?a.confirm:'A mudança vale assim que você confirmar e fica registrada no histórico.',botao:a.title})
function Linhas({t,caminho}){
 const l=usePagina({de:[...caminho,'table','rows'],itens:t.rows,tamanho:25})
 return <><Tabela titulo={t.caption} colunas={t.columns} linhas={l.itens}/>{l.tudo>25&&<Paginas {...l} nome={['linha','linhas']}/>}</>
}
// Impressão digital sai da frase e vai para os detalhes, com botão de copiar.
const HASH=/(?:sha256:)?\b[0-9a-f]{16,64}\b…?/g
function separa(linhas){
 const visiveis=[],tecnico={}
 for(const l of linhas){const h=l.match(HASH);if(!h){visiveis.push(l);continue}
  const resto=l.replace(HASH,'').replace(/^[\s·:]+|[\s·:]+$/g,'').replace(/·\s*·/g,'·');h.forEach((x,i)=>{let k=(resto.split('·')[0].trim()||'Impressão digital').slice(0,60);while(k in tecnico)k+=' ';tecnico[k]=x})
  if(resto.includes('·')||resto.split(' ').length>2)visiveis.push(resto)}
 return [visiveis,tecnico]
}
// Antes de começar, a tela mostra custo, prazo e quem decide. Mudou um campo, a estimativa cai e precisa ser vista de novo.
function Estimado({f,run,caminho}){
 const [d,ver]=useState(null),[ocupado,wait]=useState(false),alvo=useRef(null)
 useEffect(()=>{if(d)alvo.current?.focus()},[d])
 const olha=async(_,args)=>{const r=await run(f.antes.op,args,true);ver(r&&{r,args});return null}
 const vai=async()=>{wait(true);try{if(await run(f.op,d.args))ver(null)}finally{wait(false)}}
 return <div onInput={()=>ver(null)}><EvoForm f={{...f,op:f.antes.op,title:f.antes.titulo}} run={olha} caminho={caminho}/>
  {d&&<div className="estimativa" role="region" aria-label={'Antes de começar · '+f.title} tabIndex={-1} ref={alvo}><dl>{[['Custo estimado',d.r.custo],['De onde vem',d.r.base],['Limite',d.r.maximo],['Prazo',d.r.prazo],['Quem decide',d.r.quem_decide.join('. ')]].map(([k,v])=><React.Fragment key={k}><dt>{k}</dt><dd>{v}</dd></React.Fragment>)}</dl>{d.r.aviso&&<p className="atencao">{d.r.aviso}</p>}<div className="acoes"><Botao type="button" className="principal" disabled={ocupado} onClick={vai}>{f.antes.segue}</Botao></div></div>}</div>
}
const Operacao=({f,...p})=>f.antes?<Estimado f={f} {...p}/>:<EvoForm f={f} {...p}/>
function Card({c,run,caminho}){
 const [linhas,tecnico]=separa(c.lines.map(nomeado)),titulo=nomeado(c.title)
 return <article className="evo-card item" aria-label={titulo}><header><h4>{titulo}{c.badge&&<small> {nomeado(c.badge)}</small>}</h4></header>
  {linhas.map((l,i)=><p key={i}>{trechos(l)}</p>)}{c.atalho&&<p><Elo para={rotaDe(c.atalho.tela)}>{c.atalho.nome}</Elo></p>}{c.table&&<Linhas t={c.table} caminho={caminho}/>}{c.widget&&<Widget w={c.widget} run={run}/>}
  {c.markdown&&<Preview value={c.markdown} label={'Texto · '+titulo} indice={false}/>}
  {c.imagem&&<img src={c.imagem.src} alt={c.imagem.alt} style={{maxWidth:'100%',height:'auto'}}/>}
  {c.code&&<pre tabIndex={0} aria-label={'Conteúdo · '+titulo}>{c.code}</pre>}
  {c.actions.length>0&&<nav aria-label={'Ações de '+titulo}>{c.actions.map((a,i)=><Botao type="button" key={i} aria-label={a.title+' · '+titulo} onClick={async()=>{if(!a.confirm||await pergunta(a))run(a.op,a.extra)}}>{a.title}</Botao>)}</nav>}
  {c.forms.map((f,i)=><details key={i} className="operacao"><summary>{f.title}</summary><Operacao f={f} run={run} caminho={caminho}/></details>)}{Object.keys(tecnico).length>0&&<Detalhes itens={tecnico}/>}</article>
}
function Widget({w,run}){const W=widgets[w.name];return W?<W {...w} run={run}/>:<p>Componente {w.name} indisponível.</p>}
const limpo=t=>t.replace(/ · \d+$/,'')
const nomes=t=>{const n=limpo(t).toLowerCase();return [n,n]}
export default function Evo({data,send}){
 const [result,show]=useState(null),alvo=useRef(null),raiz=useId(),pode=useContext(Permission)
 useEffect(()=>{if(result)alvo.current?.scrollIntoView({block:'nearest'})},[result])
 async function run(op,args={},quieto=false){
  const r=await send(op,args)
  if(!r)return null
  if(r.content&&r.name)baixar(r.content,r.name)
  if(!quieto)show({op,r})
  return r
 }
 const vai=(i,form)=>{const s=document.getElementById(raiz+i);if(!s)return;s.open=true;if(form!==undefined){const d=s.querySelectorAll(':scope > .operacao')[form];if(d){d.open=true;d.scrollIntoView({block:'start'});d.querySelector('input,select,textarea,button')?.focus({preventScroll:true});return}}s.scrollIntoView({block:'start'});s.querySelector('summary').focus({preventScroll:true})}
 // Ação principal: o primeiro formulário da tela que grava.
 let principal;data.sections.some((s,i)=>s.forms.some((f,j)=>!pode?.leituras?.includes(f.op)&&(principal={i,j,f})))
 return <section className="evo"><h2>{data.title}</h2>{data.intro&&<p>{data.intro}</p>}
  {principal&&<Acoes><Botao type="button" className="principal" onClick={()=>vai(principal.i,principal.j)}>{principal.f.title}…</Botao></Acoes>}
  {data.sections.length>3&&<nav className="nesta-tela" aria-label="Nesta tela">{data.sections.map((s,i)=><Botao type="button" className="ligacao" key={s.title} onClick={()=>vai(i)}>Ir para {limpo(s.title)}</Botao>)}</nav>}
  {result&&<div ref={alvo}><Resultado r={result.r.content?{arquivo:result.r.name,...(result.r.info||{})}:result.r} fechar={()=>show(null)}/></div>}
  {data.sections.map((s,i)=>{const caminho=['sections',s.title];return <details key={s.title} id={raiz+i} className="bloco" open={s.open!==false}><summary><strong>{s.title}</strong></summary>{s.text&&<p>{nomeado(s.text)}</p>}
   {s.widget&&<Widget w={s.widget} run={run}/>}{s.table&&<Linhas t={s.table} caminho={caminho}/>}
   {s.forms.map((f,i)=><details key={i} className="operacao" open={!!f.open}><summary>{f.title}</summary><EvoForm f={f} run={run} caminho={caminho}/></details>)}
   {s.empty&&<p className="ajuda">Nenhum registro.</p>}
   {s.cards.length>0&&<Colecao de={[...caminho,'cards']} chave="key" nome={nomes(s.title)} classe="evo-cards">{c=><Card key={c.key||c.title+c.lines[0]} c={c} run={run} caminho={[...caminho,'cards',String(c.key||c.title)]}/>}</Colecao>}</details>})}
 </section>
}
