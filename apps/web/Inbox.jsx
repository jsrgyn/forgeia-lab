import React,{useState} from 'react'
import {Botao,Caixa} from './componentes/base.jsx'
import {quem} from './nomes.js'
import {Form,Marca} from './campos.jsx'
import {Ato,Colecao,EscolhaDe,Item,Operacao} from './Colecao.jsx'
export default function Inbox({data,send}){
 const [novo,mostra]=useState(null)
 return <section><h2>Entrada de incidentes</h2>
 <p>Recebe avisos de erro de outros sistemas e encaminha ao Suporte. O diagnóstico nunca corrige nada sozinho.</p>
 <Operacao titulo="Registrar origem" op="register" principal><Form op="register" send={send} title="Registrar origem" depois={mostra} prepara={(f,d)=>({agent:f.agent||'',auto:d.has('auto')})}>
  <EscolhaDe name="agent" label="Responsável" optional vazio="Suporte humano" de="agents"/>
  <Marca name="auto" label="Abrir demanda de baixa prioridade para códigos de erro reconhecidos"/></Form></Operacao>
 {novo?.segredo&&<section role="status" className="segredo-novo"><h3>Guarde agora: o segredo não aparece outra vez</h3>
  <p>Cadastre os dois no sistema que vai enviar os avisos. Ele assina cada envio no padrão Standard Webhooks.</p>
  <label>Endereço<Caixa readOnly value={location.origin+novo.endereco} onFocus={e=>e.target.select()}/></label>
  <label>Segredo da assinatura<Caixa readOnly value={novo.segredo} onFocus={e=>e.target.select()}/></label>
  <Botao type="button" onClick={()=>mostra(null)}>Já guardei, ocultar</Botao></section>}
 <Colecao de="records" nome={['origem','origens']} titulo="Origens ativas" ordem="recentes" fixos={{active:'True'}} vazio={['Nenhuma origem registrada','Registre a origem que vai enviar os avisos de erro.']}>{x=>
  <Item key={x.id} titulo={x.name||'Origem '+x.id.slice(0,8)} selo={x.available?'Recebendo':'Pausada'} linhas={[(data.agents[x.agent]||quem(x.agent)||'Suporte humano')+' · '+(x.auto?'abertura automática':'triagem humana')]} tecnico={{Origem:x.id}} acoes={<>
   <Ato op="queue" args={{id:x.id}}>{x.available?'Pausar fila':'Retomar fila'}</Ato>{x.agent&&<Ato op="manual" args={{id:x.id}}>Usar suporte humano</Ato>}
   <Ato op="secret" args={{id:x.id}} depois={mostra} confirma="O segredo atual deixa de valer agora. O sistema que envia precisa receber o novo.">Trocar segredo</Ato>
   <Ato op="revoke" args={{id:x.id}} perigo confirma="Esta origem não consegue mais enviar avisos. O que já chegou continua guardado.">Revogar origem</Ato></>}/>}</Colecao>
 <Colecao de="items" nome={['aviso recebido','avisos recebidos']} titulo="Recepções" ordem="recentes" filtros={{status:'Situação',component:'Componente'}} vazio={['Nada recebido','Os avisos enviados pelas origens aparecem aqui.']}>{x=>
  <Item key={x.id} titulo={x.component+' · '+x.summary} selo={x.status} linhas={[`${x.component} · ${x.summary} · ${x.status} · ${x.receipts} recebimento(s) · ${x.code||'sem demanda'}`]} tecnico={{Aviso:x.id,Origem:x.source}}
   acoes={!x.code&&!data.records.some(r=>r.id===x.source&&!r.active)&&<Ato op="triage" args={{id:x.source,tracking:x.id}}>Autorizar diagnóstico</Ato>}/>}</Colecao></section>
}
