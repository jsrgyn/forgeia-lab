import React from 'react'
import {Field,Form} from './campos.jsx'
export default function Models({data,send,trial}){
 return <>
  <h2>IA · Modelos e perfis</h2>
  {data.candidates.map(x=><p key={x}>{x}</p>)}
  <details><summary>Novo perfil</summary><Form op="create" title="Cadastrar perfil" send={send}>
    <Field label="Perfil" name="profile" options={data.profiles}/>
    <Field label="Conexão" name="connection" options={data.sources}/>
    <Field label="ID do modelo" name="model"/><Field label="Revisão" name="revision"/>
    <Field label="Parâmetros" name="parameters"/>
    <Field label="Contexto" name="context" type="number"/><Field label="Saída" name="output" type="number"/>
    {Object.entries({tools:'Ferramentas',structured:'Resposta estruturada',embeddings:'Embeddings'}).map(([name,label])=><Field key={name} {...{name,label}} options={[{id:'false',name:'Não'},{id:'true',name:'Sim'}]}/>)}
    <Field label="Unidade com moeda" name="unit"/><Field label="Preço se conhecido" name="price" optional/>
    <Field label="Data do preço" name="pricing" type="date"/>
    <Field label="Política" name="policy" options={['Somente local','Sintéticos']}/>
    <Field label="Variante sintética" name="variant" options={['A','B']}/>
  </Form></details>
  {trial&&<><p>Comparação sintética · custo desconhecido quando não medido. Não valida o modelo.</p>
  <Form op="compare" send={send} title="Comparar perfis">
    <Field label="Primeiro perfil" name="id" options={data.records}/><Field label="Segundo perfil" name="other" options={data.records}/>
  </Form></>}
  {!data.records.length&&<p>Sem perfis cadastrados.</p>}
  {data.records.map(r=><details key={r.id}><summary>{r.name} · {r.status}</summary>
    <p>Revisão {r.revision} · {r.parameters} · Contexto {r.context} · Saída {r.output} · {r.policy} · {r.price??'Custo desconhecido'} {r.unit} · {r.pricing}</p>
    <p>Capacidades testadas {r.verified.join(', ')||'nenhuma'}</p>
    <Form op="validate" send={send} extra={{id:r.id}} title="Validar com teste local real" confirm/>
  </details>)}
 </>
}
