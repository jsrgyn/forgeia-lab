import React from 'react'
import {Form,Field} from './campos.jsx'

function Avatar({agent}){
 const hue=parseInt(agent.id.slice(0,3),16)%360
 return <svg role="img" aria-label={'Avatar de '+agent.name} width="44" height="44" viewBox="0 0 48 48">
  <circle cx="24" cy="24" r="23" fill={'hsl('+hue+' 60% 68%)'}/>
  <path fill="#172538" d="M5 31V17L15 9H33L43 17V31L32 39H16Z"/>
  <path stroke="white" strokeWidth="4" d="M15 18v7m18-7v7M19 31h10"/>
 </svg>
}
export default function Roster({data,send,navigate}){
 return <>
  <h2>Agentes</h2>
  <details><summary>Cadastrar agente</summary>
   <Form op="create" send={send} title="Cadastrar">
    <Field label="Nome" name="name"/>
    <Field label="Função" name="function" options={data.functions}/>
    <Field label="Nível" name="level" options={data.levels}/>
    <Field label="Responsável humano" name="human" options={data.people}/>
    <Field label="Superior" name="superior" options={data.records} optional/>
    <Field label="Turno" name="shift" value="Integral"/>
    <Field label="Capacidade" name="capacity" type="number" value="12"/>
    <Field label="Prioridade" name="priority" type="number" value="1"/>
    <Field label="Habilidades" name="skills"/>
    <Field label="Ferramenta" name="tool" options={data.tools} optional/>
    <Field label="Limites" name="limits"/>
    <Field label="Documentos" name="documents"/>
    <Field label="Repositório local" name="repo" options={['fixtures/clientes']} optional/>
   </Form>
  </details>
  {!data.records.length&&<p>Nenhum agente cadastrado.</p>}
  {data.records.map(r=><details key={r.id}><summary><Avatar agent={r}/>{r.name} · {r.function} · {r.status}</summary>
    <p>{r.scope} · {r.area} · {r.level} · {r.human} · {r.shift} · Capacidade {r.capacity} · Prioridade {r.priority}</p>
    <p>{r.skills} · {r.limits} · {r.documents} · Serviço {r.service||'revogado'}</p>
    <button onClick={()=>navigate('Conhecimento e RAG',r.id)}>Conhecimento e RAG</button>
    <p>Superior {data.records.find(x=>x.id===r.superior)?.name||'sem superior'} · Subordinados {data.records.filter(x=>x.superior===r.id).map(x=>x.name).join(', ')||'nenhum'}</p>
    {r.git&&<><p>Autoria não autentica. Perfil Git local simulado.</p><pre>{JSON.stringify(r.git,null,2)}</pre></>}
    <p>Tarefas {data.jobs.filter(j=>j.agent===r.id).map(j=>j.code+' '+j.state).join(', ')||'nenhuma'}</p>
    <Form op="place" extra={{id:r.id}} title="Salvar lugar" send={send}><p>Lugar · {data.lugares.find(n=>n.id===data.places[r.id])?.name||'fábrica inteira'}</p><Field label="Lugar do agente" name="node" value={data.places[r.id]||''} options={data.lugares} optional/></Form>
    {Object.entries({validate:'Revalidar permissões',activate:'Ativar',pause:'Pausar',drain:'Drenar',transfer:'Transferir',disable:'Inativar'}).map(([op,title])=><Form key={op} {...{op,title,send}} extra={{id:r.id}} confirm>
     {!['activate','validate'].includes(op)&&<Field label="Substituto" name="target" optional options={data.records.filter(x=>x.status==='Ativo'&&x.id!==r.id&&x.function===r.function&&x.level===r.level)}/>}
    </Form>)}
  </details>)}
 </>
}
