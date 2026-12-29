// Formulário do padrão: grupos, erro por campo, aviso ao sair, envio único e conflito de versão sem perder o texto.
import React,{useEffect,useId,useRef,useState} from 'react'
import {Botao} from './componentes/base.jsx'
import {Entrada} from './Pecas.jsx'
import {confirmar} from './Dialogo.jsx'
import {guardar} from './rotas.js'
import {textoSalvo} from './Escrever.jsx'
import {Achado,Alterna,Resumo,umClique,useInteiro} from './Etapas.jsx'
import {guardarRascunho,lerRascunho,tirarRascunho} from './rascunhos.js'

const igual=(a,b)=>JSON.stringify(a??'')===JSON.stringify(b??'')
const vazio=v=>v===undefined||v===null||v===''||Array.isArray(v)&&!v.length||typeof v==='string'&&!v.trim()
export function confere(c,v,todos){
  if(vazio(v))return c.obrigatorio?(c.opcoes||c.tipo==='pessoa'||c.procurar?'Escolha uma opção':c.tipo==='varios'?'Marque pelo menos um':'Preencha este campo'):''
  if(c.tipo==='numero'){const n=Number(String(v).replace(',','.'));if(!Number.isFinite(n)||!c.decimal&&!Number.isInteger(n))return c.decimal?'Escreva um número':'Escreva um número inteiro';if(c.de!==undefined&&n<c.de||c.ate!==undefined&&n>c.ate)return `Use um valor de ${c.de} a ${c.ate}`}
  if(c.tipo==='arquivo'&&v.grande)return 'Arquivo acima do tamanho aceito'
  if(typeof v==='string'&&c.min&&v.trim().length<c.min)return `Escreva pelo menos ${c.min} caracteres`
  if(c.tipo==='markdown'&&c.max&&v.length>c.max)return `Use até ${c.max} caracteres`
  return c.confere?.(v,todos)||''
}
const texto=(c,v)=>{if(vazio(v))return '—';if(c.mostra)return c.mostra(v);const um=x=>{const o=c.opcoes?.find(o=>(o.id??o)===x);return o?o.nome??o.name??o:c.nomeDe?.(x)||x};return v===true?'Sim':v===false?'Não':Array.isArray(v)?v.map(um).join(', '):typeof v==='object'?v.nome||'alterado':String(um(v))}
export const sair=()=>confirmar({titulo:'Sair sem salvar?',texto:'O que você digitou neste formulário será perdido.',botao:'Sair sem salvar',cancelar:'Continuar editando',perigo:true})

/* grupos: [{titulo,ajuda,avancado,campos:[{nome,rotulo,ajuda,tipo,obrigatorio,opcoes,se,…}]}]
   Três grupos e oito campos ou mais viram passos, com resumo no fim. Cadastro novo e longo guarda rascunho neste navegador.
   rascunho: o que a pessoa já tinha digitado antes de sair para criar uma dependência.
   salvar(valores,versao,chave) grava; depois(resultado) navega ou avisa; reler() devolve {valores,versao} no conflito. */
export default function Formulario({titulo,grupos,inicial={},rascunho,versao,salvar,depois,fechar,botao='Salvar',reler,mudou:aoMudar,children}){
  const [base,setBase]=useState(inicial),[v,setV]=useState({...inicial,...rascunho}),[ver,setVer]=useState(versao),[erros,setErros]=useState({}),[geral,fail]=useState(''),[busy,wait]=useState(false),[conflito,setConflito]=useState(null)
  const chave=useRef(null),trava=useRef(false),livre=useRef(false),form=useRef(null),raiz=useId();chave.current??=crypto.randomUUID()
  const usa=grupos.map(g=>({...g,campos:g.campos.filter(c=>!c.se||c.se(v)).map(c=>typeof c.opcoes==='function'?{...c,opcoes:c.opcoes(v)}:c)})).filter(g=>g.campos.length),campos=usa.flatMap(g=>g.campos)
  const mudou=campos.some(c=>!igual(v[c.nome],base[c.nome])),id=n=>raiz+n
  // Grupo avançado acompanha o anterior: é opcional e não merece um passo só dele.
  const [inteiro,mudaModo]=useInteiro(),longo=usa.filter(g=>!g.avancado).length>=3&&campos.length>=8,ligado=longo&&!inteiro,passoDe=i=>usa.slice(0,i+1).filter(g=>!g.avancado).length-1,fim=passoDe(usa.length-1)+1,[onde,ir]=useState(0),passo=Math.min(onde,fim),andou=useRef(false),vai=n=>{andou.current=true;ir(n)}
  const guardado=longo&&!versao&&!Object.keys(rascunho||{}).length?'form:'+location.pathname+'|'+(titulo||botao):'',[achado,setAchado]=useState(()=>guardado?lerRascunho(guardado):null),seguros=x=>Object.fromEntries(campos.filter(c=>c.tipo!=='arquivo'&&!/senha|segredo|secret|token(?!s)|credencial/i.test(c.nome)&&!c.semRascunho&&c.nome in x).map(c=>[c.nome,x[c.nome]]))
  useEffect(()=>{if(!guardado||!mudou||livre.current)return;const t=setTimeout(()=>guardarRascunho(guardado,seguros(v)),400);return ()=>clearTimeout(t)},[v,guardado,mudou])
  const tentou=useRef(false),mira=useRef(false),foca=()=>{const e=form.current?.querySelector('[aria-invalid=true]')||form.current?.querySelector('[role=alert]');e?.closest('details:not([open])')?.setAttribute('open','');e?.focus()}
  useEffect(()=>{if(andou.current){andou.current=false;form.current?.querySelector('.passo-nome')?.focus()}else if(mira.current){mira.current=false;foca()}},[passo])
  // Só uma tentativa de envio leva o foco ao erro: corrigir um campo não pode tirar a pessoa dele. O erro do servidor pode estar em outro passo.
  useEffect(()=>{
    if(!tentou.current)return;tentou.current=false
    const i=ligado?usa.findIndex(g=>g.campos.some(c=>erros[c.nome])):-1;if(i>=0&&passoDe(i)!==passo){mira.current=true;ir(passoDe(i))}else foca()
  },[erros,geral])
  useEffect(()=>{if(mudou)return guardar(()=>livre.current||sair())},[mudou])
  useEffect(()=>{if(conflito)form.current?.querySelector('.conflito')?.focus()},[conflito])
  function muda(n,x){
    const c=campos.find(c=>c.nome===n),novo={...v,[n]:x,...c?.puxa?.(x,v)};setV(novo);aoMudar?.(novo,setV)
    if(erros[n]){const {[n]:_,...resto}=erros;setErros(resto)}
  }
  async function envia(e){
    e.preventDefault();if(trava.current)return
    const ve=ligado&&passo<fim?usa.filter((_,i)=>passoDe(i)===passo).flatMap(g=>g.campos):campos
    const ruins=Object.fromEntries(ve.map(c=>[c.nome,confere(c,v[c.nome],v)]).filter(([,m])=>m))
    tentou.current=!!Object.keys(ruins).length;setErros(ruins);fail('');if(Object.keys(ruins).length)return
    if(ligado&&passo<fim)return vai(passo+1)
    trava.current=true;wait(true)
    try{
      const limpos=Object.fromEntries(campos.filter(c=>!c.fora).map(c=>{const x=v[c.nome];return [c.nome,c.tipo==='numero'&&!vazio(x)?Number(String(x).replace(',','.')):typeof x==='string'&&!['longo','markdown'].includes(c.tipo)?x.trim():x]}))
      const r=await salvar(limpos,ver,chave.current);livre.current=true;textoSalvo(form.current);if(guardado)tirarRascunho(guardado);chave.current=crypto.randomUUID();setBase(v);await depois?.(r,limpos);livre.current=false
    }catch(x){
      // Nem todo 409 é conflito de versão: só é quando o registro guardado já não é o que a pessoa viu.
      if(x.status===409&&reler){try{const novo=await reler();if(novo.versao!==ver){setConflito(novo);return}}catch{}}
      const deles=Object.fromEntries(Object.entries(x.fields||{}).filter(([k])=>campos.some(c=>c.nome===k))),resto=Object.entries(x.fields||{}).filter(([k])=>!(k in deles)).map(([,m])=>m)
      tentou.current=true;setErros(deles);fail(resto.join('. ')||(Object.keys(deles).length?'':x.message))
    }finally{trava.current=false;wait(false)}
  }
  async function cancela(){if(!mudou||await sair()){livre.current=true;if(guardado)tirarRascunho(guardado);fechar?.();livre.current=false}}
  const fica=novo=>{setBase(conflito.valores);setV(novo);setVer(conflito.versao);setConflito(null);setErros({})}
  const outros=conflito?campos.filter(c=>c.nome in conflito.valores&&!igual(conflito.valores[c.nome],base[c.nome])):[]
  return <form ref={form} className="formulario" onSubmit={envia} onClickCapture={umClique} noValidate aria-label={titulo||botao} aria-busy={busy}>
    {titulo&&<h2>{titulo}</h2>}{geral&&<p role="alert" className="erro geral" tabIndex={-1}>{geral}</p>}
    {conflito&&<section role="alert" className="conflito" tabIndex={-1}><h3>Outra pessoa mudou este registro</h3>
      {outros.length?<><p>Nada foi salvo e o que você digitou continua aqui. Veja o que mudou:</p><ul>{outros.map(c=><li key={c.nome}><strong>{c.rotulo}</strong><span>Estava: {texto(c,base[c.nome])}</span><span>Está agora: {texto(c,conflito.valores[c.nome])}</span>{!igual(v[c.nome],base[c.nome])&&<span>Você escreveu: {texto(c,v[c.nome])}</span>}</li>)}</ul></>:<p>A mudança não foi nos campos deste formulário. Você pode reaplicar o que escreveu.</p>}
      <div className="acoes"><Botao type="button" className="principal" onClick={()=>fica(Object.fromEntries(Object.keys({...conflito.valores,...v}).map(k=>[k,igual(v[k],base[k])&&k in conflito.valores?conflito.valores[k]:v[k]])))}>Reaplicar o que escrevi</Botao><Botao type="button" onClick={()=>fica({...v,...conflito.valores})}>Recarregar e descartar o meu</Botao></div></section>}
    {achado&&<Achado at={achado.at} recuperar={()=>{setV(x=>({...x,...achado.texto}));setAchado(null)}} descartar={()=>{tirarRascunho(guardado);setAchado(null)}}/>}
    {longo&&<div className="passo-topo">{ligado&&<p className="passo-nome" tabIndex={-1}><strong>Passo {passo+1} de {fim+1}</strong>{passo===fim?' · Confira antes de enviar':''}</p>}<Alterna inteiro={inteiro} muda={mudaModo}/></div>}
    {usa.map((g,i)=>{const some=ligado&&passoDe(i)!==passo,dentro=<>{g.ajuda&&<p className="ajuda">{g.ajuda}</p>}<div className="campos">{g.campos.map(c=><Entrada key={c.nome} id={id(c.nome)} c={c} valor={v[c.nome]} valores={v} erro={erros[c.nome]} base={base[c.nome]} mudar={x=>muda(c.nome,x)}/>)}</div></>
      return g.avancado?<details key={g.titulo||i} className="grupo avancado" hidden={some}><summary>{g.titulo||'Configuração avançada'}</summary>{dentro}</details>:g.titulo?<fieldset key={g.titulo} className="grupo" hidden={some}><legend>{g.titulo}</legend>{dentro}</fieldset>:<div key={i} className="grupo" hidden={some}>{dentro}</div>})}
    {ligado&&passo===fim&&<Resumo itens={campos.map(c=>[c.rotulo||c.nome,vazio(v[c.nome])?'':c.tipo==='arquivo'?v[c.nome].nome:texto(c,v[c.nome])])}/>}
    {typeof children==='function'?children(v,setV):children}
    <div className="barra-fixa"><Botao className="principal" disabled={busy||!!conflito}>{busy?'Salvando…':ligado&&passo<fim?'Continuar':botao}</Botao>{ligado&&passo>0&&<Botao type="button" onClick={()=>vai(passo-1)}>Voltar um passo</Botao>}{fechar&&<Botao type="button" onClick={cancela}>{/Cancelar/.test(botao)?'Voltar':'Cancelar'}</Botao>}<span role="status">{conflito?'Resolva o conflito para salvar.':mudou&&!busy?'Alterações ainda não salvas.':''}</span></div></form>
}
