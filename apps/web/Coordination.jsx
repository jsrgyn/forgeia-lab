import React from 'react'
import {Field,Form} from './campos.jsx'
import {Ato,Colecao,EscolhaDe,Item,Operacao} from './Colecao.jsx'
export default function Coordination({data,send}){
 const quem=id=>data.agents.find(a=>a.id===id)?.name||id
 return <section>
  <h2>Coordenação</h2>
  <p>Delega trabalhos entre agentes e guarda as mensagens de cada um.</p>
  <Operacao titulo="Enfileirar trabalho" op="create" principal><Form op="create" title="Enfileirar" send={send}>
   <EscolhaDe label="Demanda" name="code" de="codes"/><Field label="Competência" name="function" options={['Analista','Programador']}/>
   <Field label="Prioridade" name="priority" type="number" value="3" ajuda="Número maior sai primeiro. Cada minuto de espera soma um ponto."/><Field label="Prazo em minutos" name="minutes" type="number" min="1" value="60"/>
   <EscolhaDe label="Política" name="policy" de="policies" ajuda="As regras de escolha de modelo. Crie em Escolha automática."/><EscolhaDe label="Depende de" name="dependency" de="records" optional/>
   <Field label="Vaga" name="emergency" options={[{id:'false',name:'Comum'},{id:'true',name:'Emergência'}]} value="false"/></Form></Operacao>
  <Colecao de="records" nome={['delegação','delegações']} titulo="Caixa de mensagens" ordem="recentes" filtros={{status:'Situação',function:'Competência'}} vazio={['Sem delegações','Enfileire o primeiro trabalho para um agente.']}>{r=>
   <Item key={r.id} titulo={r.name} selo={r.status} linhas={['Última mensagem: '+r.messages.at(-1).summary]} rotulo="Ver mensagens e agir" detalhe={()=><>
    <p>{r.context} · {r.steps} passos · {r.credits} créditos fictícios</p>
    <ol>{r.messages.map((m,i)=><li key={i}>{m.summary} · {quem(m.recipient)}</li>)}</ol>
    <div className="acoes">{[['pause','Pausar'],['resume','Retomar'],['doubt','Solicitar regra'],['escalate','Escalar']].map(([op,t])=><Ato key={op} op={op} args={{id:r.id}}>{t}</Ato>)}<Ato op="fail" args={{id:r.id}} perigo confirma="O trabalho para e a falha fica registrada para quem coordena.">Informar falha</Ato></div>
    {[['claim','Atribuir'],['delegate','Delegar'],['transfer','Transferir']].map(([op,title])=><Form key={op} {...{op,title,send}} extra={{id:r.id}}><EscolhaDe label={title+' para'} name="target" de="agents" filtro={a=>a.function===r.function}/></Form>)}
    <Form op="deliver" title="Entregar" send={send} extra={{id:r.id}}><Field label="Evidência" name="evidence" ajuda="O que prova que o trabalho ficou pronto."/></Form></>}/>}</Colecao>
 </section>
}
