import React from 'react'
import {Colecao,Consulta,Item} from './Colecao.jsx'
export default function CodeAgent({data}){
 return <section>
  <h2>Programação</h2>
  <p>Alterações de código que os agentes propuseram, com os testes de cada uma. Nada é integrado ou publicado sozinho.</p>
  <p>{data.profile?.model?'Perfil de programação vinculado':'Aguardando um perfil de programação'}{data.profile?.tools.length?' · '+data.profile.tools.join(' · '):''}</p>
  <Colecao de="records" chave="run" nome={['proposta','propostas']} titulo="Propostas de código" ordem="recentes" vazio={['Sem propostas','Quando um agente programador terminar um trabalho, a proposta aparece aqui.']}>{r=>
   <Item key={r.run} titulo={'Proposta de '+r.author} linhas={['Responsável: '+r.owner]} tecnico={{Execução:r.run,Versão:r.sha,Base:r.base,Plano:r.plan}}>
    <Consulta titulo="Mudança no código"><pre tabIndex={0}>{r.diff}</pre></Consulta><Consulta titulo="Resultado dos testes"><pre tabIndex={0}>{r.tests}</pre></Consulta></Item>}</Colecao>
 </section>
}
