// Quem usa cada base. O mesmo registro aparece na base e no agente.
import React,{useEffect,useState} from 'react'
import {Etiqueta} from './componentes/selo.jsx'
import {Botao,Caixa} from './componentes/base.jsx'
import {chama} from './chamada.js'
import {rotaDe} from './telas.js'
import Elo from './Elo.jsx'
import {Estado} from './Pecas.jsx'
import {avisar,Dialog} from './Dialogo.jsx'
import Formulario from './Formulario.jsx'

export const AREA='Conhecimento e RAG'
const MODO={Automático:'Busca em toda atividade; sem trecho, ela segue sem ele',Obrigatório:'Sem trecho encontrado, a atividade não começa',Condicional:'Só busca quando aparece um termo na pergunta','Documentos fixos':'Usa só os documentos marcados abaixo',Desativado:'Não busca; só entram os documentos obrigatórios'}
const TELA={Agente:'Pessoas e agentes',Setor:'Estrutura',Processo:'Designer'}
const BUSCA=[{id:'Textual',nome:'Pelas palavras'},{id:'Vetorial',nome:'Pela proximidade dos termos'},{id:'Híbrida',nome:'Pelos dois'}]
export const alvo=x=><>{x.tipo}: <Elo para={rotaDe(TELA[x.tipo],x.alvo)}>{x.nome}</Elo></>

// Pedido de ligação. `base` ou `agente` já escolhidos somem do formulário.
export function Ligar({session,base='',agente='',fechar,feito}){
  const [o,set]=useState(null),[erro,fail]=useState('')
  useEffect(()=>{chama(session,AREA,'opcoes').then(set).catch(e=>fail(e.message))},[])
  if(!o)return <Estado tipo={erro?'erro':'carregando'} texto={erro}/>
  const docs=v=>o.bases.find(b=>b.id===v.alias)?.documentos||[],modos=Object.keys(MODO).map(id=>({id,nome:id,sobre:MODO[id]}))
  return <Formulario titulo={agente?'Ligar uma base a este agente':'Ligar a um agente, setor ou processo'} botao="Pedir ligação" fechar={fechar} inicial={{alias:base,scope:'Agente',target:agente,mode:'Automático',reason:'',deny:false,mandatory:[],optional:[],condition:'',strategy:'Híbrida',priority:10,budget:1800,citations:true,suggest:false}}
    grupos={[{campos:[...(base?[]:[{nome:'alias',rotulo:'Base',obrigatorio:true,opcoes:o.bases.map(b=>({id:b.id,nome:b.nome,sobre:b.sobre})),semOpcao:'Nenhuma base disponível para você.',puxa:()=>({mandatory:[],optional:[]})}]),
        ...(agente?[]:[{nome:'scope',rotulo:'Quem vai usar',obrigatorio:true,opcoes:o.tipos,puxa:()=>({target:''})},{nome:'target',rotulo:'Qual',obrigatorio:true,opcoes:v=>o.alvos[v.scope]||[],semOpcao:'Nenhum ativo para escolher.'}]),
        {nome:'reason',rotulo:'Motivo',tipo:'longo',linhas:2,obrigatorio:true,min:5,max:300,ajuda:'Por que precisa desta base. Quem aprova lê este texto.'}]},
      {titulo:'Como usar os documentos',avancado:true,campos:[{nome:'mode',rotulo:'Quando buscar',obrigatorio:true,opcoes:modos},{nome:'condition',rotulo:'Termo que liga a busca',obrigatorio:true,max:70,se:v=>v.mode==='Condicional'},
        {nome:'mandatory',rotulo:'Documentos que entram sempre',tipo:'varios',opcoes:docs,se:v=>docs(v).length>0,ajuda:'Entram em toda atividade, mesmo sem combinar com a pergunta.'},{nome:'optional',rotulo:'Documentos que entram se ajudarem',tipo:'varios',opcoes:docs,se:v=>docs(v).length>0,ajuda:'Sem marcar nenhum, a busca olha a base inteira.'},
        {nome:'strategy',rotulo:'Como buscar',obrigatorio:true,opcoes:BUSCA},{nome:'priority',rotulo:'Prioridade',tipo:'numero',de:0,ate:100,obrigatorio:true,ajuda:'Entre duas ligações, a maior vale primeiro. Padrão 10.'},{nome:'budget',rotulo:'Texto por atividade',tipo:'numero',de:100,ate:6000,unidade:'bytes',obrigatorio:true,ajuda:'Quanto conhecimento cabe em cada atividade. Padrão 1800.'},
        {nome:'citations',rotulo:'Citar a fonte na atividade',tipo:'sim'},{nome:'suggest',rotulo:'Quem usa pode propor texto novo para a base',tipo:'sim'},{nome:'deny',rotulo:'Negar em vez de permitir',tipo:'sim',ajuda:'Impede o uso, mesmo que outra ligação permita.'}]}]}
    salvar={v=>{const {alias,...r}=v;return chama(session,AREA,'bind',{alias:alias||base,agent:'',wide:true,condition:'',...r,scope:r.scope||'Agente',target:r.target||agente})}} depois={()=>{avisar('Ligação pedida. Ela vale depois que outra pessoa aprovar.');return feito()}}/>
}
// Situação e decisão de uma ligação. Quem pediu não vê o botão de aprovar.
export function Decide({session,id,feito}){
  const [d,set]=useState(null),[erro,fail]=useState(''),[janela,abre]=useState('')
  const ler=()=>chama(session,AREA,'ver',{id}).then(r=>{set(r);fail('')}).catch(e=>fail(e.message))
  useEffect(()=>{ler()},[id])
  if(!d)return erro?<p role="alert">{erro}</p>:null
  const faz=(op,extra={})=>chama(session,AREA,op,{alias:d.base,id,versao:d.versao,...extra}).then(async()=>{avisar(op==='approve'?'Ligação em vigor a partir da próxima atividade.':'Acesso retirado. Vale na próxima atividade.');await ler();await feito()})
  return <>{d.situacao==='Espera aprovação'&&!d.aprova&&<p className="ajuda">Quem decide: {d.espera}.</p>}<div className="acoes">{d.aprova&&<Botao type="button" className="principal" onClick={()=>abre('approve')}>Aprovar ligação</Botao>}{d.encerra&&<Botao type="button" onClick={()=>abre('revoke')}>{d.situacao==='Em vigor'?'Tirar acesso':'Recusar ou cancelar'}</Botao>}</div>
    {janela&&<Dialog title={janela==='approve'?`Aprovar o uso de ${d.base_nome}?`:`Tirar o acesso de ${d.nome}?`} confirm={janela==='approve'?'Aprovar ligação':'Tirar acesso'} danger={janela==='revoke'} close={()=>abre('')} run={v=>faz(janela,janela==='revoke'?{motivo:v.motivo}:{})}>
      <p>{janela==='approve'?`${d.nome} passa a consultar esta base. Pedido por ${d.autor_nome}: ${d.motivo||'sem motivo escrito'}.`:'A próxima atividade já começa sem esta base. O que foi feito antes continua no histórico.'}</p>{janela==='revoke'&&<div className="campo"><label htmlFor="jan-motivo">Motivo</label><Caixa id="jan-motivo" name="motivo" required maxLength={300}/></div>}</Dialog>}</>
}
// As ligações de uma base ou de um agente, dentro do registro.
export function Quem({session,base='',agente='',liga=true,feito}){
  const [d,set]=useState(null),[erro,fail]=useState(''),[novo,abre]=useState(false),[vez,muda]=useState(0)
  const ler=()=>chama(session,AREA,'lista',{tamanho:50,filtros:base?{base}:{agente}}).then(r=>{set(r);fail('')}).catch(e=>fail(e.message))
  const depois=async()=>{abre(false);muda(n=>n+1);await ler();await feito?.()}
  useEffect(()=>{ler()},[base,agente])
  if(!d)return <Estado tipo={erro?'erro':'carregando'} texto={erro}/>
  if(novo)return <Ligar {...{session,base,agente}} fechar={()=>abre(false)} feito={depois}/>
  return <>{d.itens.length?<ul className="ligados soltos">{d.itens.map(x=><li key={x.id} data-ligacao={x.id}><strong>{base?alvo(x):<Elo para={rotaDe('Conhecimento · RAG',x.base)}>{x.base_nome}</Elo>}</strong><Etiqueta situacao={x.situacao}>{x.situacao}</Etiqueta>
      <small>{x.uso}{agente&&x.tipo!=='Agente'?` · pelo ${x.tipo.toLowerCase()} ${x.nome}`:''}{x.motivo?' · '+x.motivo:''} · pedida por {x.autor_nome}{x.aprovou?' · aprovada por '+x.aprovou:''}</small>{x.aviso&&<p role="note">{x.aviso}</p>}{x.situacao!=='Encerrada'&&<Decide key={vez+x.situacao} session={session} id={x.id} feito={depois}/>}</li>)}</ul>:<p>{base?'Ninguém usa esta base ainda.':'Nenhuma base ligada. Este agente trabalha só com as regras da fábrica.'}</p>}
    {liga&&<Botao type="button" className="principal" onClick={()=>abre(true)}>{base?'Ligar a quem vai usar':'Ligar uma base'}</Botao>}</>
}
