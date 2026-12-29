// Limites dos alertas dos agentes: valem para a fábrica inteira. O monitor só mostra; a mudança é feita aqui, no cadastro.
import React,{useEffect,useState} from 'react'
import {Botao} from './componentes/base.jsx'
import {post} from './api.js'
import {Dados,Estado} from './Pecas.jsx'
import {avisar} from './Dialogo.jsx'
import Formulario from './Formulario.jsx'

export default function Limites({session,fechar}){
  const chama=(op,args={})=>post('monitor/'+session.project,{op,...args},session.csrf),[d,set]=useState(null),[erro,fail]=useState('')
  useEffect(()=>{chama('limites').then(set).catch(e=>fail(e.message))},[])
  if(!d)return erro?<Estado tipo="erro" texto={erro}><Botao type="button" onClick={fechar}>Fechar</Botao></Estado>:<Estado tipo="carregando"/>
  if(!d.ajusta)return <section className="execucao" aria-label="Limites dos alertas"><h3>Limites dos alertas</h3><p>Só Operações e quem administra mudam estes limites.</p><Dados itens={d.itens.map(x=>[x.nome,x.valor])}/><Botao type="button" onClick={fechar}>Fechar</Botao></section>
  return <Formulario titulo="Limites dos alertas" inicial={Object.fromEntries(d.itens.map(x=>[x.chave,String(x.valor)]))} botao="Salvar limites" fechar={fechar} depois={()=>{avisar('Limites salvos.');fechar()}}
    grupos={[{campos:d.itens.map(x=>({nome:x.chave,rotulo:x.nome,tipo:'numero',obrigatorio:true,ajuda:`De ${x.minimo} a ${x.maximo}.`}))}]}
    salvar={v=>chama('definir',Object.fromEntries(d.itens.map(x=>[x.chave,/^\d{1,6}$/.test(String(v[x.chave]).trim())?+v[x.chave]:-1])))}><p className="ajuda">Dizem quando o monitor avisa quem responde por um agente. Valem para todos os agentes desta fábrica, e a mudança fica registrada.</p></Formulario>
}
