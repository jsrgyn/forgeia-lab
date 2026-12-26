import React from 'react'
import {Field,Form} from './campos.jsx'
export default function Memories({data,send}){
 const s=data.state
 return <>
  <h2>Memórias</h2>
  <p>Cache da sessão · somente documentos aprovados. DNA obrigatório permanece fixado. Experiências candidatas aguardam revisão.</p>
  <Form op="search" send={send} title="Buscar fontes">
   <Field label="Pergunta" name="query"/><Field label="Pesquisa" name="mode" options={data.modes.slice(1)}/>
  </Form>
  <Form op="policy" send={send} title="Salvar política">
   <Field label="Escopo" name="scope" options={data.scopes}/><Field label="Modo" name="mode" options={data.modes}/>
  </Form>
  <pre>{JSON.stringify(s.policies,null,2)}</pre>
  <Form op="index" send={send} title="Preparar índice"><Field label="Perfil de embeddings" name="profile" options={data.profiles}/></Form>
  {s.staged&&<Form op="switch" title={'Ativar índice '+s.staged.id} extra={{id:s.staged.id}} send={send} confirm/>}
  {s.active?<pre>{JSON.stringify(s.active,null,2)}</pre>:<p>Sem índice híbrido ativo.</p>}
  <Form op="purge" send={send} title="Expurgar índice e cache" confirm/>
  <Form op="exclude" send={send} title="Excluir da busca" confirm><Field label="Fonte técnica" name="source" options={data.sources.filter(x=>['codigo','metamodelo','fisico'].includes(x.id))}/></Form>
  {s.excluded.map(source=><Form key={source} op="restore" send={send} title={'Restaurar '+source} extra={{source}} confirm/>)}
 </>
}
