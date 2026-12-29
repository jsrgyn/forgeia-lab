// Quem escreveu e quem responde. O autor não muda; o responsável muda e a troca fica no histórico.
import React,{useEffect,useState} from 'react'
import {Botao,Selecao} from './componentes/base.jsx'
import {roteiro} from './Dependencias.jsx'
import {Dados} from './Pecas.jsx'
import {avisar,Dialog} from './Dialogo.jsx'

export default function Autoria({session,tipo,id,mudou}){
  const [d,set]=useState(null),[erro,fail]=useState(''),[troca,abre]=useState(false)
  const ler=()=>roteiro(session,'responsavel',{tipo,id}).then(r=>{set(r);fail('')}).catch(e=>e.status===404?set(null):fail(e.message))
  useEffect(()=>{set(null);ler()},[tipo,id])
  if(erro)return <p role="alert">{erro}</p>
  if(!d)return null
  return <section className="autoria" aria-label="Autor e responsável"><Dados itens={[['Autor',d.autor],['Responsável',<>{d.responsavel_nome||'Ninguém'}{!d.ativo&&<strong className="atencao-linha"> · fora de atividade</strong>}{d.pode&&<> <Botao type="button" className="ligacao" onClick={()=>abre(true)}>Trocar responsável</Botao></>}</>]]}/>
    {!d.ativo&&<p className="ajuda">Escolha outra pessoa para responder por este item. Ele aparece em Prontidão até ter alguém ativo.</p>}
    {troca&&<Dialog title="Trocar o responsável?" confirm="Trocar responsável" close={()=>abre(false)} run={async v=>{await roteiro(session,'trocar',{tipo,id,para:v.para});avisar('Responsável trocado.');await ler();await mudou?.()}}>
      <p>O autor continua {d.autor}. O que já foi decidido não muda.</p>
      <div className="campo"><label htmlFor="jan-para">Quem passa a responder</label>{d.pessoas.length?<Selecao id="jan-para" name="para" required defaultValue=""><option value="">Selecione</option>{d.pessoas.map(p=><option key={p.id} value={p.id}>{p.nome}{p.funcao?' · '+p.funcao:''}</option>)}</Selecao>:<p className="sem-opcao">Ninguém mais nesta fábrica tem acesso a este assunto.</p>}</div></Dialog>}</section>
}
