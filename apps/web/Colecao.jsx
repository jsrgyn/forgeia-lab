// Peças das telas de módulo: lista paginada, registro que abre no lugar, botão com efeito explicado e resultado legível.
import React,{createContext,useContext,useEffect,useId,useRef,useState} from 'react'
import {Passos} from './componentes/paginacao.jsx'
import {Etiqueta} from './componentes/selo.jsx'
import {Botao,Caixa,Selecao} from './componentes/base.jsx'
import {Permission,allowed} from './permissao.js'
import {Detalhes,Estado,Procura,Valor,trechos} from './Pecas.jsx'
import {Campo} from './Pecas.jsx'
import {Field,Marcas} from './campos.jsx'
import {confirmar} from './Dialogo.jsx'
import {ir,comRegistro} from './rotas.js'
import {sem} from './telas.js'
import {nomeado} from './nomes.js'
import {chama} from './chamada.js'
import {Acoes} from './Acoes.jsx'
import {zone} from './metrics.mjs'

export const Tela=createContext(null),SEM={data:{}}
const textos=(v,n=0)=>v===null||v===undefined||typeof v==='boolean'?'':typeof v!=='object'?String(v):n>2?'':Object.entries(v).filter(([k])=>k!=='forms'&&k!=='actions').map(([,x])=>textos(x,n+1)).join(' ')
// Valor de filtro escrito como o servidor escreve.
const igual=v=>v===true?'True':v===false?'False':String(v)
const quando=x=>x?.created??x?.at??x?.criado
const novos=(l,pronta)=>l.length&&l.every(x=>quando(x)!==undefined&&quando(x)!==null)?[...l].sort((a,b)=>String(quando(b)).localeCompare(String(quando(a)),undefined,{numeric:true})):pronta?l:[...l].reverse()
// Mapa por identificador e lista servem do mesmo jeito como opções.
const opcoesDe=v=>Array.isArray(v)?v:Object.entries(v||{}).map(([id,name])=>({id,name}))
export const lugar=(d,caminho)=>caminho.reduce((v,k)=>Array.isArray(v)?v.find((x,i)=>String(['id','key','title','titulo','name','nome','alias'].map(c=>x?.[c]).find(y=>y||y===0)??i)===k):v?.[k],d)

// Página de uma lista do módulo. Lista curta é resolvida na tela; a que o servidor cortou é pedida a ele.
export function usePagina({de,itens,chave='id',tamanho=10,ordem='natural',facetas=[],junto=[],so,fixos={}}){
  const t=useContext(Tela)||SEM,caminho=[].concat(de),total=t.data.cortes?.[caminho.join('/')],longe=total!==undefined&&!so
  const [p,set]=useState({pagina:1,tamanho,busca:'',filtros:{}}),[r,resposta]=useState(null),[erro,fail]=useState(''),[lendo,wait]=useState(false),vez=useRef(0)
  const muda=m=>set(a=>({...a,pagina:1,...m}))
  const pedido={caminho,chave,pagina:p.pagina,tamanho:p.tamanho,busca:p.busca.trim(),filtros:{...p.filtros,...fixos},facetas,junto,...(ordem==='recentes'?{ordem}:{}),...(t.contexto?{contexto:t.contexto}:{})}
  const marca=JSON.stringify(pedido),veio=p.pagina===1&&!pedido.busca&&p.tamanho===tamanho&&!Object.values(pedido.filtros).some(Boolean)&&!facetas.length&&!junto.length&&(itens||lugar(t.data,caminho)||[]).length>=Math.min(total||0,tamanho)
  // A primeira página já veio com o módulo: só pede ao servidor quando a pessoa busca, filtra ou muda de página.
  useEffect(()=>{
    if(!longe)return
    if(veio){vez.current++;resposta(null);wait(false);return}
    const n=++vez.current,espera=setTimeout(async()=>{wait(true);try{const x=await chama(t.session,t.area,'colecao',pedido);if(n===vez.current){resposta(x);fail('')}}catch(e){if(n===vez.current)fail(e.message)}finally{if(n===vez.current)wait(false)}},r?250:0)
    return ()=>clearTimeout(espera)
  },[marca,longe,t.data])
  if(longe){
    const perto=(itens||lugar(t.data,caminho)||[]).slice(0,p.tamanho)
    return {p,muda,erro,lendo,itens:r?r.itens:Array.isArray(perto)?perto:[],total:r?r.total:total,paginas:r?.paginas||Math.ceil(total/p.tamanho),pagina:r?.pagina||1,opcoes:r?.opcoes||{},junto:r?.junto,tudo:total}
  }
  const cru=itens||lugar(t.data,caminho)||[],todos=(Array.isArray(cru)?cru:Object.entries(cru).map(([id,x])=>Array.isArray(x)?{id,itens:x}:x&&typeof x==='object'?{id,...x}:{id,name:String(x)})).filter(x=>Object.entries(fixos).every(([k,v])=>igual(x[k])===v)),q=sem(p.busca).trim(),opcoes=Object.fromEntries(facetas.map(f=>[f,[...new Set(todos.map(x=>x[f]).filter(v=>v!==undefined&&v!==null&&v!=='').map(igual))].sort()]))
  let l=todos.filter(x=>(!q||sem(nomeado(textos(x))).includes(q))&&Object.entries(p.filtros).every(([k,v])=>!v||igual(x[k])===v));if(ordem==='recentes')l=novos(l,t.data.prontas?.includes(caminho[0]))
  const paginas=Math.max(1,Math.ceil(l.length/p.tamanho)),pagina=Math.min(p.pagina,paginas)
  return {p,muda,erro,lendo:false,itens:l.slice((pagina-1)*p.tamanho,pagina*p.tamanho),total:l.length,paginas,pagina,opcoes,tudo:todos.length}
}
/* `fixos` é o recorte que a própria tela faz, como {active:'True'}.
   nome: [singular, plural]; children(item, junto) desenha o registro. filtros: {campo:'Rótulo'}.
   `aberto` traz um registro pelo endereço, esteja ou não na página. */
export function Colecao({de,itens,nome,titulo,chave='id',tamanho=10,ordem,filtros={},fixos,junto,aberto,vazio,classe='fichas',so,desenha,children}){
  const t=useContext(Tela)||SEM,facetas=Object.keys(filtros),l=usePagina({de,itens,chave,tamanho,ordem,facetas,junto,so,fixos}),raiz=useId(),{p}=l,busca=l.tudo>p.tamanho||l.tudo>tamanho||p.busca||Object.values(p.filtros).some(Boolean)
  const [fixo,fixar]=useState(null),dentro=l.itens.some(x=>String(x[chave])===String(aberto))
  useEffect(()=>{let vivo=true;if(!aberto||dentro){fixar(null);return}
    const perto=(itens||lugar(t.data,[].concat(de))||[]).find?.(x=>String(x[chave])===String(aberto))
    if(perto){fixar({x:perto});return}
    if(t.data.cortes?.[[].concat(de).join('/')]!==undefined&&!so)chama(t.session,t.area,'colecao',{caminho:[].concat(de),chave,id:String(aberto),junto:junto||[]}).then(r=>vivo&&fixar(r.itens[0]?{x:r.itens[0],junto:r.junto}:null)).catch(()=>{})
    return ()=>{vivo=false}},[aberto,dentro,t.data])
  const lista=desenha?null:<>{fixo&&children(fixo.x,fixo.junto||t.data)}{l.itens.map(x=>children(x,l.junto||t.data))}</>
  return <section className="colecao" aria-label={nome[1]} aria-busy={l.lendo}>{titulo&&<h3>{titulo}</h3>}
    {busca?<div className="consulta" role="search"><div className="campo procurar"><label htmlFor={raiz}>Buscar em {nome[1]}</label><Caixa id={raiz} type="search" maxLength={80} value={p.busca} onChange={e=>l.muda({busca:e.target.value})}/></div>
      {facetas.map(f=><div className="campo" key={f}><label htmlFor={raiz+f}>{filtros[f]}</label><Selecao id={raiz+f} value={p.filtros[f]||''} onChange={e=>l.muda({filtros:{...p.filtros,[f]:e.target.value}})}><option value="">Todos</option>{(l.opcoes[f]||[]).map(o=><option key={o} value={o}>{o==='True'?'Sim':o==='False'?'Não':nomeado(o).replace(/ \(62\)$/,'')}</option>)}</Selecao></div>)}</div>:null}
    {l.erro&&<Estado tipo="erro" texto={l.erro}/>}
    {!l.total?!l.erro&&<Estado titulo={p.busca||Object.values(p.filtros).some(Boolean)?'Nada encontrado':vazio?.[0]||'Nada por aqui ainda'} texto={p.busca||Object.values(p.filtros).some(Boolean)?`Nenhum registro de ${nome[1]} com esta busca.`:vazio?.[1]}/>:desenha?desenha(l.itens):<div className={classe}>{lista}</div>}
    <Paginas {...l} nome={nome}/></section>
}
export function Paginas({p,muda,total,pagina,paginas,nome}){
  if(paginas<2&&p.tamanho===10||!total)return null
  return <nav className="paginas" aria-label={'Páginas de '+nome[1]}><p role="status">{(pagina-1)*p.tamanho+1}–{Math.min(total,pagina*p.tamanho)} de {total} {total===1?nome[0]:nome[1]}</p>
    <label>Por página<Selecao value={p.tamanho} onChange={e=>muda({tamanho:+e.target.value})}>{[10,25,50,100].map(n=><option key={n}>{n}</option>)}</Selecao></label>
    <Passos pagina={pagina} paginas={paginas} mudar={n=>muda({pagina:n})}/></nav>
}
// Um registro: nome, situação e dados essenciais à vista. O resto abre no mesmo lugar.
export function Item({nome,titulo:cru,selo,linhas=[],acoes,detalhe,rotulo='Ver registro',id,tecnico,children}){
  const t=useContext(Tela)||SEM,porRota=id!==undefined,[livre,abrir]=useState(false),on=porRota?String(t.registro)===String(id):livre,alvo=useId(),titulo=nomeado(cru)
  const vira=()=>porRota?ir(comRegistro(on?'':id)):abrir(!on)
  return <article className="item" aria-label={nome||titulo} data-aberto={on||undefined}><header><h4>{titulo}</h4>{selo&&<Etiqueta situacao={selo}>{selo}</Etiqueta>}</header>
    {linhas.filter(Boolean).map((l,i)=><p key={i}>{trechos(nomeado(l))}</p>)}{children}
    {(acoes||detalhe)&&<div className="acoes">{detalhe&&<Botao type="button" aria-expanded={on} aria-controls={alvo} onClick={vira}>{on?'Fechar registro':rotulo}</Botao>}{acoes}</div>}
    {detalhe&&<div id={alvo} hidden={!on} className="dentro">{on&&detalhe()}</div>}{tecnico&&<Detalhes itens={tecnico}/>}</article>
}
// Botão de operação. `confirma` diz o efeito e pede a decisão antes de gravar.
export function Ato({op,args={},confirma,perigo,principal,depois,fazer,children,nome,...resto}){
  const t=useContext(Tela),pode=allowed(useContext(Permission),op)
  if(op&&!pode)return null
  const texto=nome||(typeof children==='string'?children:'Confirmar')
  return <Botao type="button" className={principal?'principal':undefined} {...resto} onClick={async()=>{if(confirma&&!await confirmar({titulo:texto+'?',texto:confirma,botao:texto,perigo}))return;const r=fazer?await fazer():await t.send(op,args);if(r&&depois)depois(r)}}>{children}</Botao>
}
// Formulário que abre quando a pessoa pede: a lista fica à vista. O principal também ganha botão no cabeçalho.
export function Operacao({titulo,sobre,aberta=false,op,principal,children}){
  const pode=allowed(useContext(Permission),op),caixa=useRef(null)
  if(op&&!pode)return null
  const vai=()=>{const d=caixa.current;for(let x=d;x;x=x.parentElement?.closest('details'))x.open=true;d.scrollIntoView({block:'start'});d.querySelector('input:not([type=hidden]),select,textarea,button')?.focus({preventScroll:true})}
  return <>{principal&&<Acoes><Botao type="button" className="principal" onClick={vai}>{titulo}…</Botao></Acoes>}<details ref={caixa} className="operacao" open={aberta||undefined}><summary>{titulo}</summary>{sobre&&<p>{sobre}</p>}{children}</details></>
}
export const Bloco=({titulo,sobre,children,aberto=true})=><details className="bloco" open={aberto}><summary><strong>{titulo}</strong></summary>{sobre&&<p>{sobre}</p>}{children}</details>

const TECNICO=/hash|sha|digest|^id$|_id$|ident|impress|assinatura|signature|ticket|token$|fingerprint|^version$|trace|recibo|snapshot/i
const ehHash=v=>typeof v==='string'&&/^(sha256:)?[0-9a-f-]{16,}$/i.test(v)
// Dado de programa em linguagem de tela. Hash e identificador vão para os detalhes.
export function Leitura({r}){
  const o=r&&typeof r==='object'&&!Array.isArray(r),tecnico=([k,v])=>TECNICO.test(k)||ehHash(v),{texto,...resto}=o?r:{},frase=typeof texto==='string'?texto:'',limpo=o?Object.fromEntries(Object.entries(frase?resto:r).filter(x=>!tecnico(x))):r,tec=o?Object.fromEntries(Object.entries(r).filter(tecnico)):{}
  return <>{frase&&<p>{frase}</p>}{o&&!Object.keys(limpo).length?null:<Valor v={limpo}/>}{Object.keys(tec).length>0&&<Detalhes itens={tec}/>}</>
}
export function Resultado({r,titulo='Resultado',fechar,children}){
  if(r===null||r===undefined)return null
  return <section className="resultado" aria-label={titulo} role="status"><h3>{titulo}</h3>{children}{typeof r==='object'&&!Object.keys(r).length?!children&&<p>Feito.</p>:<Leitura r={r}/>}{fechar&&<Botao type="button" onClick={fechar}>Fechar resultado</Botao>}</section>
}
// Consulta recolhida: só é montada quando a pessoa abre.
export function Consulta({titulo,r,children}){
  const [on,abre]=useState(false)
  return <details onToggle={e=>{if(e.target===e.currentTarget)abre(e.currentTarget.open)}}><summary>{titulo}</summary>{on&&(children||<Leitura r={r}/>)}</details>
}
// Lista inteira, página a página. Só para operações que precisam de todos os registros, como selecionar tudo.
export async function todos(t,caminho){
  if(t.data.cortes?.[caminho.join('/')]===undefined)return lugar(t.data,caminho)||[]
  const l=[];for(let pagina=1,paginas=1;pagina<=paginas;pagina++){const r=await chama(t.session,t.area,'colecao',{caminho,pagina,tamanho:100});l.push(...r.itens);paginas=r.paginas}
  return l
}
// Um registro da lista pelo valor de um campo, esteja ou não na parte que já veio.
// `fresco` pula o que já veio com a tela e pergunta ao servidor.
export async function acha(t,de,campos,fresco){
  const perto=!fresco&&Object.values(lugar(t.data,[de])||{}).find(x=>Object.entries(campos).every(([k,v])=>igual(x[k])===v))
  return perto||(await chama(t.session,t.area,'colecao',{caminho:[de],filtros:campos,tamanho:10})).itens[0]
}
// Leva ao registro pelo endereço, como o botão Ver registro.
export const abreRegistro=id=>ir(comRegistro(id))
// Escolha dentro de uma lista do módulo. Quando há mais opções do que cabem, vira busca no servidor.
export function EscolhaDe({label,name,de,opcao=x=>typeof x==='string'?{id:x,name:x}:{id:x.id,name:x.name},filtro,optional=false,value='',ajuda,vazio}){
  const t=useContext(Tela),caminho=[].concat(de),[v,muda]=useState(value),[n,nomear]=useState('')
  if(t.data.cortes?.[caminho.join('/')]===undefined)return <Field {...{label,name,optional,value,ajuda,...(vazio?{vazio}:{})}} options={opcoesDe(lugar(t.data,caminho)).filter(filtro||(()=>true)).map(opcao)}/>
  return <Campo rotulo={label} ajuda={ajuda} obrigatorio={!optional}>{liga=><><Caixa type="hidden" name={name} value={v} data-falta={!optional&&!v||undefined}/><Procura liga={liga} valor={v} nome={n} mudar={(id,o)=>{muda(id);nomear(o?.nome||'')}} procurar={q=>chama(t.session,t.area,'colecao',{caminho,busca:q.slice(0,80),tamanho:50,ordem:'recentes',...(t.contexto?{contexto:t.contexto}:{})}).then(r=>r.itens.filter(filtro||(()=>true)).map(opcao))}/></>}</Campo>
}
// O mesmo para marcar várias: além das que já vieram, a pessoa acrescenta pela busca.
export function MarcasDe({label,name,de,ajuda,filtro=()=>true,marcadas=[]}){
  const t=useContext(Tela),caminho=[].concat(de),longe=t.data.cortes?.[caminho.join('/')]!==undefined,[l,soma]=useState(marcadas),perto=opcoesDe(lugar(t.data,caminho))
  if(!longe)return <Marcas {...{label,name,ajuda}} options={perto.filter(x=>filtro(x)||marcadas.some(m=>m.id===x.id))} value={marcadas.map(x=>x.id)}/>
  return <><Campo rotulo={'Acrescentar em '+label.toLowerCase()} ajuda="Busque pelo nome. Cada escolha entra na lista abaixo.">{liga=><Procura liga={liga} valor="" nome="" mudar={(id,o)=>id&&soma(a=>a.some(x=>x.id===id)?a:[...a,{id,name:o?.nome||id}])} procurar={q=>chama(t.session,t.area,'colecao',{caminho,busca:q.slice(0,80),tamanho:50,ordem:'recentes'}).then(r=>r.itens.filter(filtro).map(x=>({id:x.id,name:x.name})))}/>}</Campo>
    <Marcas {...{label,name}} ajuda={l.length?ajuda:'Nenhuma escolhida ainda.'} options={l} value={l.map(x=>x.id)}/></>
}
export const baixar=(conteudo,nome,binario=true,tipo)=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([binario?Uint8Array.from(atob(conteudo),x=>x.charCodeAt(0)):conteudo],tipo?{type:tipo}:{}));a.download=nome;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)}
export const dataHora=v=>{if(!v)return '';const d=typeof v==='number'?new Date(v<1e11?v*1000:v):new Date(String(v).replace(/([+-]\d\d)(\d\d)$/,'$1:$2'));return isNaN(d)?String(v):d.toLocaleString('pt-BR',{timeZone:zone,dateStyle:'short',timeStyle:'short'})}
