import React from 'react'
import {Field,Form} from './campos.jsx'
import {Antes} from './Dependencias.jsx'
const labels={name:'Nome',purpose:'Finalidade',examples:'Exemplos',instructions:'Instruções',variables:'Variáveis separadas por vírgula',sources:'Fontes',contracts:'Contratos',tests:'Testes',target:'Destino'}
export default function Skills({data,send,session}){
 const editor=(r={})=><Form send={send} title={r.id?'Salvar edição':'Criar skill'} op={r.id?'edit':'draft'} extra={r.id?{id:r.id}:{}}>
  {Object.entries(labels).map(([name,label])=><Field key={name} {...{name,label}} value={r[name]||(name==='variables'?'demanda,projeto':'')}/>)}
  <Field name="scope" label="Escopo" options={data.scopes} value={r.scope}/>
  <Field name="tools" label="Ferramenta solicitada" optional options={data.tools} value={r.tools}/>
  <Field name="dependency" label="Dependência de skill" optional options={data.records} value={r.dependency}/>
 </Form>
 return <>
  <h2>Biblioteca · Skills</h2>
  <p>Instruções reutilizáveis orientam sugestões. Ferramentas executam ações autorizadas. Regras obrigatórias prevalecem.</p>
  {Object.entries(data.examples).map(([k,v])=><p key={k}>{k} · {v}</p>)}
  <details><summary>Nova skill</summary><Antes {...{session}} cadastro="ferramenta" titulo="Criar skill">{()=>editor()}</Antes><Form send={send} op="import" title="Importar declaração"><label>JSON<textarea name="json" required/></label></Form></details>
  <p>Por finalidade vence o escopo mais específico. Ordem crescente — {data.scopes.join(' → ')}</p>
  {['compose','start'].map(op=><details key={op}><summary>{op==='start'?'Iniciar atividade':'Composição final'}</summary>
   <Form send={send} op={op} title={op==='start'?'Fixar versões':'Compor'}>{data.scopes.slice(1).map(k=><Field key={k} label={k} name={k} optional/>)}</Form></details>)}
  {data.pins.map(id=><Form key={id} send={send} title={'Retomar '+id} op="resume" extra={{id}}/>)}
  {!data.records.length&&<p>Sem skills.</p>}
  {data.records.slice().reverse().map(r=><details key={r.id}><summary>{r.name} · v{r.version} · {r.status} · {r.author}</summary>
   <p>{r.scope} · {r.target} · {r.instructions}</p>
   {r.status==='Rascunho'&&editor(r)}
   <Form send={send} op="preview" title="Comparar e verificar conflitos" extra={{id:r.id}}><Field name="other" label="Comparar com" options={data.records} optional/></Form>
   {Object.entries({experiment:'Experimentar',review:'Aprovar',activate:'Ativar',disable:'Inativar',restore:'Restaurar como rascunho',block:'Bloquear por segurança'}).map(([op,title])=><Form key={op} {...{op,title,send}} extra={{id:r.id}} confirm={op!=='experiment'}/>)}
  </details>)}
 </>
}
