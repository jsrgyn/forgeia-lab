// Dependências entre cadastros na tela: confere o que falta antes de abrir o formulário e leva a pessoa a criar e voltar.
// As frases vêm da API, do mesmo mapa que recusa a gravação.
import React,{useEffect,useState} from 'react'
import {Botao} from './componentes/base.jsx'
import {post} from './api.js'
import {ir} from './rotas.js'
import {rotaDe} from './telas.js'
import {Estado} from './Pecas.jsx'
import {avisar} from './Dialogo.jsx'

export const roteiro=(session,op,args={})=>post('roteiro/'+session.project,{op,...args},session.csrf)
export const junta=(rota,mais)=>mais?rota+(rota.includes('?')?'&':'?')+mais:rota
// Formulários interrompidos para criar outra coisa. Ficam nesta aba do navegador, por no máximo duas horas, e só para a mesma pessoa e fábrica.
const CHAVE='forgeia.retomar',ler=()=>{try{return JSON.parse(sessionStorage.getItem(CHAVE)||'[]').filter(x=>Date.now()-x.em<7200000)}catch{return []}}
const gravar=l=>{try{sessionStorage.setItem(CHAVE,JSON.stringify(l.slice(-6)))}catch{}}
const aqui=()=>location.pathname+location.search,dono=s=>s.person+'@'+s.project
export function partir(session,{item,tela,novo='',campo='',valores={},titulo=''}){
  gravar([...ler().filter(x=>x.rota!==aqui()),{quem:dono(session),em:Date.now(),rota:aqui(),item,campo,valores,titulo}])
  return ir(junta(rotaDe(tela,'novo'),[novo,'volta=1'].filter(Boolean).join('&')),{forcar:true})
}
// O formulário que acabou de receber de volta não conta: quem espera é o anterior a ele.
const topo=session=>{const x=ler().filter(y=>!(y.pronto&&y.rota===aqui())).at(-1);return x&&x.quem===dono(session)&&new URLSearchParams(location.search).get('volta')==='1'?x:null}
// Quem chegou por um atalho volta ao formulário de origem, com o que criou já escolhido.
export function voltar(session,item,criado){
  const x=topo(session);if(!x)return null
  gravar([...ler().filter(y=>y.em!==x.em),{...x,pronto:true,criado:criado&&x.item===item?criado:null}])
  return ir(x.rota,{forcar:true})
}
export const origem=session=>topo(session)
export function retomada(session){
  const l=ler(),i=l.findLastIndex(x=>x.pronto&&x.quem===dono(session)&&x.rota===aqui())
  if(i<0)return null
  const x=l[i];return {valores:{...x.valores,...(x.criado&&x.campo?{[x.campo]:x.criado.id}:{})},criado:x.criado,soltar:()=>gravar(ler().filter(y=>y.em!==x.em))}
}
// Faixa em quem recebe a pessoa: diz para onde ela volta.
export function Vindo({session}){
  const x=topo(session);if(!x)return null
  return <p className="aviso-volta" role="note">Você veio de <strong>{x.titulo||'outra tela'}</strong>. Depois de criar, você volta para lá com o que já tinha preenchido. <Botao type="button" className="ligacao" onClick={()=>voltar(session)}>Voltar sem criar</Botao></p>
}
// Campo do formulário de origem que recebe o que foi criado.
const CAMPO={escritorio:'superior',setor:'lugar',orquestrador:'superior',responsavel:'responsavel'}
export function Falta({session,x,cadastro,titulo,valores}){
  const [feito,marca]=useState([]),[erro,fail]=useState('')
  const envia=p=>roteiro(session,'avisar',{item:x.item,para:p.id,cadastro}).then(()=>{marca([...feito,p.id]);fail('');avisar(`Aviso enviado a ${p.nome}.`)}).catch(e=>fail(e.message))
  return <li data-item={x.item} data-situacao={x.situacao}><p>{x.texto}</p>
    {x.pode?<Botao type="button" className="principal" onClick={()=>partir(session,{item:x.item,tela:x.tela,novo:x.novo,campo:CAMPO[x.item],valores,titulo})}>{x.botao}</Botao>:x.quem.length?<><p className="ajuda">Você não pode criar. Quem pode: {x.quem.map(p=>p.nome).join(', ')}.</p><div className="acoes">{x.quem.map(p=><Botao key={p.id} type="button" disabled={feito.includes(p.id)} onClick={()=>envia(p)}>{feito.includes(p.id)?'Aviso enviado a '+p.nome:'Avisar '+p.nome}</Botao>)}</div></>:<p className="ajuda">Ninguém desta fábrica pode criar isso agora. Fale com o administrador da instância.</p>}
    {erro&&<p role="alert" className="erro">{erro}</p>}</li>
}
// Só abre o formulário quando nada falta. `children` recebe o que os campos precisam para oferecer atalhos.
export function Antes({session,cadastro,titulo,fechar,children}){
  const [d,set]=useState(null),[erro,fail]=useState(''),[volta]=useState(()=>retomada(session)),ver=()=>roteiro(session,'conferir',{cadastro}).then(r=>{set(r);fail('')}).catch(e=>fail(e.message))
  useEffect(()=>{ver()},[cadastro])
  // O rascunho guardado só sai depois que o formulário abriu com ele.
  useEffect(()=>{if(d&&!d.faltas.length)volta?.soltar()},[d])
  if(!d)return <Estado tipo={erro?'erro':'carregando'} texto={erro}>{erro&&<Botao type="button" onClick={ver}>Tentar de novo</Botao>}</Estado>
  if(d.faltas.length)return <section className="estado falta" data-tipo="falta"><h2>{titulo}</h2><h3>{d.faltas.length===1?'Falta um passo antes':`Faltam ${d.faltas.length} passos antes`}</h3><ul>{d.faltas.map(x=><Falta key={x.item} {...{session,x,cadastro,titulo}} valores={volta?.valores}/>)}</ul>
      <div className="acoes"><Botao type="button" onClick={ver}>Conferir de novo</Botao>{fechar&&<Botao type="button" onClick={fechar}>Fechar</Botao>}</div></section>
  // Atalho ao lado do campo: guarda o que foi digitado, cria e volta com o novo escolhido.
  const atalho=(item,campo,texto,tela,novo)=>d.pode.includes(item)?({valores})=><Botao type="button" className="ligacao" onClick={()=>partir(session,{item,tela,novo,campo,valores,titulo})}>{texto}</Botao>:undefined
  return <>{volta&&<p role="status" className="aviso-volta">{volta.criado?`${volta.criado.nome} já está escolhido. `:'Pode continuar. '}{Object.keys(volta.valores).length>1&&'O que você tinha preenchido continua aqui.'}</p>}{children({atalho,valores:volta?.valores||{},pode:d.pode,reler:ver})}</>
}
// O que muda antes de inativar, com os passos do roteiro que voltam a pendente.
export function Afetados({session,tipo,id}){
  const [d,set]=useState(null),[erro,fail]=useState('')
  useEffect(()=>{roteiro(session,'afetados',{tipo,id}).then(set).catch(e=>fail(e.message))},[tipo,id])
  if(!d)return <p role={erro?'alert':'status'}>{erro||'Conferindo o que depende deste item…'}</p>
  return <div className="afetados">{!d.grupos.length&&<p>Nada depende deste item agora.</p>}{d.grupos.map(g=><section key={g.nome}><h3>{g.nome} · {g.quantos}</h3><p>{g.itens.join(', ')}{g.quantos>g.itens.length?` e mais ${g.quantos-g.itens.length}`:''}</p>{g.exige&&<p className="ajuda">{g.exige}</p>}</section>)}
    {d.passos.length>0&&<section role="note" className="atencao"><h3>Passos do roteiro que voltam a pendente</h3><ul>{d.passos.map(p=><li key={p}>{p}</li>)}</ul></section>}</div>
}
