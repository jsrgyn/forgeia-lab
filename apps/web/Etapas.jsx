// Formulário longo em passos, com resumo antes de enviar e rascunho neste navegador. Curto ou longo, os campos são os mesmos:
// os de outro passo só ficam escondidos, e quem prefere a página inteira escolhe uma vez.
import React,{useEffect,useRef,useState,useSyncExternalStore} from 'react'
import {Botao} from './componentes/base.jsx'
import {conferir} from './campos.jsx'
import {guardarRascunho,lerRascunho,tirarRascunho} from './rascunhos.js'

export const LONGO=7
const CHAVE='forgeia.formulario.inteiro',ouvintes=new Set(),le=()=>{try{return localStorage.getItem(CHAVE)==='sim'}catch{return false}}
export const useInteiro=()=>[useSyncExternalStore(f=>{ouvintes.add(f);return ()=>ouvintes.delete(f)},le),v=>{try{localStorage.setItem(CHAVE,v?'sim':'nao')}catch{}ouvintes.forEach(f=>f())}]
export const Alterna=({inteiro,muda})=><Botao type="button" className="ligacao alterna" onClick={()=>muda(!inteiro)}>{inteiro?'Preencher em passos':'Ver tudo de uma vez'}</Botao>
// Senha, segredo e arquivo nunca vão para o rascunho nem aparecem no resumo.
const SECRETO=/secret|segredo|senha|password|token(?!s)|credential|credencial|api_?key|chave/i
const secreto=e=>e.type==='password'||SECRETO.test(e.name),nomeDe=e=>{const g=e.type==='checkbox'&&e.closest('.varios'),l=g?g.querySelector('legend'):e.labels?.[0];return (l?.querySelector?.('.nome')||l)?.textContent.trim()||e.closest('.campo')?.querySelector('.rotulo label,.nome')?.textContent.trim()||e.name}
const nomeados=form=>[...form.elements].filter(e=>e.name&&!/^(FIELDSET|BUTTON)$/.test(e.tagName))
function resumir(form){
  const m=new Map()
  for(const e of nomeados(form)){
    const n=nomeDe(e),v=e.type==='file'?e.files[0]?.name:e.type==='checkbox'?e.closest('.varios')?e.checked&&e.labels[0].textContent.trim():e.checked?'Sim':'Não':!e.value?'':secreto(e)?'preenchido':e.tagName==='SELECT'?e.selectedOptions[0]?.textContent:e.type==='hidden'?e.closest('.campo')?.querySelector('input:not([type=hidden])')?.value||e.value:e.value
    m.set(n,[...(m.get(n)||[]),...(v?[v]:[])])
  }
  return [...m].map(([n,v])=>[n,v.join(', ')])
}
export const Resumo=({itens})=><dl className="dados resumo-envio">{itens.map(([n,v])=><div key={n}><dt>{n}</dt><dd>{v?String(v).length>160?String(v).slice(0,160)+'…':v:<span className="ajuda">não preenchido</span>}</dd></div>)}</dl>

function anotar(form){
  const o={};for(const e of nomeados(form)){if(['file','hidden'].includes(e.type)||secreto(e))continue;if(e.type==='checkbox')(o[e.name]??=[]).push(...(e.checked?[e.value]:[]));else o[e.name]=e.value}
  return o
}
// Pelo caminho de quem digita: assim o campo que muda outros também fica sabendo.
function devolver(form,o){for(const e of nomeados(form)){if(!(e.name in o)||['file','hidden'].includes(e.type)||secreto(e))continue;if(e.type==='checkbox'){if(e.checked!==o[e.name].includes(e.value))e.click();continue}if(e.value===o[e.name])continue;Object.getOwnPropertyDescriptor(Object.getPrototypeOf(e),'value').set.call(e,o[e.name]);for(const t of ['input','change'])e.dispatchEvent(new Event(t,{bubbles:true}))}}
// O segundo clique de um clique duplo em Continuar cairia no botão de enviar, que ocupa o mesmo lugar.
export const umClique=e=>{if(e.detail>1&&e.target.closest('button:not([type=button])'))e.preventDefault()}
export function Achado({at,recuperar,descartar}){return <div role="alert" className="aviso-volta">Há um rascunho deste formulário, de {new Date(at).toLocaleString('pt-BR',{dateStyle:'short',timeStyle:'short'})}. <Botao type="button" onClick={recuperar}>Recuperar</Botao> <Botao type="button" onClick={descartar}>Descartar</Botao></div>}

// Junta os campos de um formulário escrito à mão, abrindo fragmentos. A chave de cada um não muda, e o texto digitado fica.
export const soltos=(c,p='')=>React.Children.toArray(c).flatMap(x=>x?.type===React.Fragment?soltos(x.props.children,p+x.key):x===' '?[]:[p&&x?.key?React.cloneElement(x,{key:p+x.key}):x])
const dentro=l=>({elements:l.flatMap(p=>[...p.querySelectorAll('input,select,textarea')])})
/* itens: campos na ordem da tela; opcional(x) diz quais podem ficar recolhidos; chave identifica o rascunho.
   No envio: `if(etapas.avanca(form,setErros))return`, depois `etapas.aponta(ruins)` se houver erro e `etapas.pronto()` ao gravar.
   Os campos ficam lado a lado, cada um na sua peça, e o passo só os esconde: mudar de passo ou de quantidade não recria nenhum. */
export function useEtapas({itens,opcional=()=>false,chave}){
  const livres=itens.filter(opcional),longo=itens.length>=LONGO,recolhe=itens.length>=5&&livres.length>=3||longo&&livres.length>=2,fixos=recolhe?itens.filter(x=>!opcional(x)):itens,extras=recolhe?livres:[]
  const [inteiro,mudaModo]=useInteiro(),fim=longo?Math.max(1,Math.ceil(fixos.length/4)):1,ligado=longo&&!inteiro,por=Math.ceil(fixos.length/fim)||1,[onde,ir]=useState(0),passo=Math.min(onde,fim),[resumo,setResumo]=useState([]),[achado,setAchado]=useState(()=>longo?lerRascunho('form:'+chave):null)
  const corpo=useRef(null),andou=useRef(false),relogio=useRef(0),de=i=>Math.min(fim-1,Math.floor(i/por)),some=n=>ligado&&passo!==n
  useEffect(()=>{if(andou.current){andou.current=false;corpo.current?.querySelector('.passo-nome')?.focus()}},[passo])
  useEffect(()=>()=>clearTimeout(relogio.current),[])
  const muda=v=>{if(!v&&passo===fim)setResumo(resumir(corpo.current.closest('form')));mudaModo(v)},vai=n=>{andou.current=true;ir(n)},pecas=()=>[...corpo.current.querySelectorAll(':scope > [data-passo]')]
  return {
    ligado,ultimo:!ligado||passo===fim,
    anota(form){if(!longo)return;clearTimeout(relogio.current);relogio.current=setTimeout(()=>guardarRascunho('form:'+chave,anotar(form)),400)},
    avanca(form,setErros){if(!ligado||passo>=fim)return false;const ruins=conferir(dentro(pecas().filter(p=>+p.dataset.passo===passo)));setErros(ruins);if(!Object.keys(ruins).length){if(passo+1===fim)setResumo(resumir(form));vai(passo+1)}return true},
    aponta(ruins){const p=ligado&&pecas().find(p=>dentro([p]).elements.some(e=>e.name in ruins));if(p)vai(+p.dataset.passo)},
    pronto(){clearTimeout(relogio.current);tirarRascunho('form:'+chave);setAchado(null);ir(0)},
    corpo:<div ref={corpo} className="etapas-form">
      {achado&&<Achado at={achado.at} recuperar={()=>{devolver(corpo.current.closest('form'),achado.texto);setAchado(null)}} descartar={()=>{tirarRascunho('form:'+chave);setAchado(null)}}/>}
      {longo&&<div className="passo-topo">{ligado&&<p className="passo-nome" tabIndex={-1}><strong>Passo {passo+1} de {fim+1}</strong>{passo===fim?' · Confira antes de enviar':''}</p>}<Alterna {...{inteiro,muda}}/></div>}
      {fixos.map((x,i)=><div key={x.key??i} className="peca" data-passo={de(i)} hidden={some(de(i))}>{x}</div>)}
      {extras.length>0&&<details className="operacao mais" data-passo={fim-1} hidden={some(fim-1)}><summary>Mais opções ({extras.length})</summary><p className="ajuda">Tudo aqui é opcional. O que já vem preenchido é o recomendado.</p><div className="etapas-form">{extras.map((x,i)=><div key={x.key??i} className="peca">{x}</div>)}</div></details>}
      {ligado&&passo===fim&&<Resumo itens={resumo}/>}
    </div>,
    voltar:ligado&&passo>0&&<Botao type="button" onClick={()=>vai(passo-1)}>Voltar um passo</Botao>
  }
}
