import React,{useState} from 'react'
import {Botao,Caixa} from './componentes/base.jsx'
import {Field,Form,Marcas} from './campos.jsx'
import {Ato,Colecao,Item,Operacao,dataHora} from './Colecao.jsx'
const DESTINOS=[{id:'forgeia-v1',name:'API REST e GraphQL'},{id:'forgeia-mcp',name:'MCP · leitura e, se marcar, equipes, fluxos, propostas e registros'}]
const ESCOPOS={read:'Ler dados',propose:'Enviar propostas',logs:'Enviar registros','teams-run':'Começar e acompanhar equipes','flows-run':'Começar e acompanhar fluxos'}
export default function Clients({data,send}){
 const [value,show]=useState('')
 return <section><h2>Clientes da API</h2>
   <p>O cliente entra só neste projeto e só com as permissões que você marcar. <a href="/api/v1/openapi.json">Ver o contrato da API</a></p>
   <Operacao titulo="Emitir acesso" op="issue" principal sobre="Cria uma credencial temporária para um programa ler esta fábrica. Ela aparece uma única vez.">
    <Form op="issue" send={send} title="Emitir acesso" limpa prepara={(f,d)=>{show('');return {...f,ttl:+f.ttl,scopes:d.getAll('scopes')}}} depois={r=>show(r.bearer)}>
     <Field name="name" label="Nome do cliente" placeholder="painel-local" ajuda="O programa que vai usar o acesso."/>
     <Field name="aud" label="Destino" options={DESTINOS} value="forgeia-v1"/>
     <Field name="ttl" label="Validade em segundos" type="number" min="1" max="600" value="300" ajuda="No máximo 600 segundos."/>
     <Marcas name="scopes" label="Permissões" options={data.scopes.map(id=>({id,name:ESCOPOS[id]||id}))} value={['read']}/>
    </Form></Operacao>
   {value&&<details><summary>Exibir credencial temporária em local privado</summary>
    <Caixa aria-label="Credencial temporária" readOnly value={value} onFocus={e=>e.target.select()}/>
    <Botao type="button" onClick={()=>show('')}>Ocultar e descartar</Botao></details>}
   <Colecao de="records" chave="client" nome={['cliente','clientes']} titulo="Clientes com acesso" ordem="recentes" vazio={['Nenhum cliente com acesso','Emita um acesso para um programa consultar a fábrica.']}>{x=>
     <Item key={x.client} titulo={x.name} selo="Ativo" linhas={[(DESTINOS.find(d=>d.id===x.aud)?.name||x.aud).split(' · ')[0]+' · '+x.scopes.map(s=>ESCOPOS[s]||s).join(', '),'Vale até '+dataHora(x.exp)]} tecnico={{Cliente:x.client}}
      acoes={<Ato op="revoke" args={{client:x.client}} perigo confirma={`${x.name} perde o acesso agora. Para voltar, emita outra credencial.`}>{'Revogar '+x.name}</Ato>}/>}</Colecao>
   <Colecao de="proposals" chave="seq" nome={['proposta','propostas']} titulo="Propostas para revisão" ordem="recentes" vazio={['Nenhuma proposta pendente','As propostas enviadas por clientes MCP aparecem aqui.']}>{x=>
     <Item key={x.seq} titulo={x.proposal.name} selo="Pendente" linhas={[`${x.proposal.kind} · ${x.proposal.action} · ${x.proposal.name} · Pendente`]}/>}</Colecao>
 </section>
}
