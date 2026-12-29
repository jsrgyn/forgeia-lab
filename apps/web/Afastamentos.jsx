// Férias e afastamentos: quem sai, quem responde e até quando. A passagem e a volta são feitas pelo servidor, na virada do dia.
import React,{useEffect,useState} from 'react'
import {Etiqueta} from './componentes/selo.jsx'
import {Botao} from './componentes/base.jsx'
import {chama} from './chamada.js'
import {allowed} from './permissao.js'
import {hoje} from './metrics.mjs'
import {Acoes} from './Acoes.jsx'
import {Estado} from './Pecas.jsx'
import {avisar,Dialog} from './Dialogo.jsx'
import Formulario from './Formulario.jsx'

const dia=v=>v.split('-').reverse().join('/'),NOMES={pessoa:'owner',substituto:'substitute',inicio:'since',fim:'until',motivo:'scope'}
export default function Afastamentos({session}){
  const api=(op,args={})=>chama(session,'Estrutura',op,args),[d,set]=useState(null),[o,setO]=useState(null),[erro,fail]=useState(''),[novo,abre]=useState(false),[volta,encerra]=useState(null)
  const ler=()=>Promise.all([api('ausencias'),api('opcoes')]).then(([a,b])=>{set({...a,pode:allowed(a.permissao,'afastar')});setO(b);fail('')}).catch(e=>fail(e.message))
  useEffect(()=>{ler()},[])
  if(!d)return <Estado tipo={erro?'erro':'carregando'} texto={erro}/>
  const pessoas=o.pessoas,abertos=d.itens.filter(x=>['Programado','Em curso'].includes(x.situacao)),fim=d.itens.filter(x=>!abertos.includes(x))
  const linha=x=><li key={x.id} data-situacao={x.situacao}><span><strong>{x.pessoa_nome}</strong> · {x.substituto_nome} responde<small>{dia(x.inicio)} a {dia(x.fim)} · {x.motivo}{x.passadas>0&&` · ${x.passadas} item(ns) passados`}</small></span><Etiqueta situacao={x.situacao}>{x.situacao}</Etiqueta>
    {d.pode&&['Programado','Em curso'].includes(x.situacao)&&<Botao type="button" onClick={()=>encerra(x)}>{x.situacao==='Programado'?'Cancelar afastamento':'Antecipar a volta'}</Botao>}</li>
  return <div className="padrao"><Acoes>{d.pode&&!novo&&<Botao type="button" className="principal" onClick={()=>abre(true)}>Registrar afastamento</Botao>}</Acoes>{erro&&<p role="alert" className="erro">{erro}</p>}
    {novo&&<article className="registro" aria-label="Novo afastamento"><Formulario titulo="Registrar afastamento" botao="Registrar" fechar={()=>abre(false)} inicial={{pessoa:'',substituto:'',inicio:hoje(),fim:'',motivo:''}}
      grupos={[{ajuda:'No primeiro dia, setores, agentes, bases, chamados e demandas passam ao substituto. Depois do último dia, voltam. O que alguém passar a outra pessoa no meio do caminho fica onde está.',campos:[{nome:'pessoa',rotulo:'Quem sai',obrigatorio:true,opcoes:pessoas},{nome:'substituto',rotulo:'Quem substitui',obrigatorio:true,opcoes:v=>pessoas.filter(p=>p.id!==v.pessoa),ajuda:'Setor com substituto próprio vai para ele.'},
        {nome:'inicio',rotulo:'Primeiro dia',tipo:'date',obrigatorio:true},{nome:'fim',rotulo:'Último dia',tipo:'date',obrigatorio:true},{nome:'motivo',rotulo:'Motivo',obrigatorio:true,min:3,max:150,ajuda:'Não escreva dado de saúde. “Férias” ou “licença” basta.'}]}]}
      salvar={(v,_,chave)=>api('afastar',{...Object.fromEntries(Object.entries(v).map(([k,x])=>[NOMES[k],x])),chave}).catch(e=>{e.fields=Object.fromEntries(Object.entries(e.fields||{}).map(([k,x])=>[Object.keys(NOMES).find(n=>NOMES[n]===k)||k,x]));throw e})} depois={()=>{abre(false);avisar('Afastamento registrado.');return ler()}}/></article>}
    <section aria-label="Em aberto"><h2>Em aberto</h2>{abertos.length?<ul className="ligados">{abertos.map(linha)}</ul>:<Estado titulo="Ninguém afastado" texto="Registre antes das férias: o substituto assume sozinho no primeiro dia."/>}</section>
    {fim.length>0&&<section aria-label="Encerrados"><h2>Encerrados</h2><ul className="ligados">{fim.map(linha)}</ul></section>}
    {volta&&<Dialog title={volta.situacao==='Programado'?'Cancelar este afastamento?':`${volta.pessoa_nome} volta hoje?`} confirm={volta.situacao==='Programado'?'Cancelar afastamento':'Devolver agora'} cancel="Voltar" close={()=>encerra(null)} run={async()=>{await api('retornar',{id:volta.id});avisar(volta.situacao==='Programado'?'Afastamento cancelado.':'Responsabilidades devolvidas.');await ler()}}><p>{volta.situacao==='Programado'?'Nada mudou ainda. O período deixa de valer.':'O que ainda está com o substituto volta agora. O que ele passou a outra pessoa fica como está.'}</p></Dialog>}</div>
}
