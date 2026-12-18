import React from 'react'
import {Field,Form} from './Admin.jsx'
export default function Connections({data,send}){
 return <>
  <h2>IA · Conexões · {data.scope}</h2>
  <p>Somente simulação. Teste real desativado, sujeito a cobrança. Nenhuma conexão autoriza tarefas no servidor.</p>
  {[...data.providers,...data.personal].map(provider=><details key={provider}><summary>{provider}</summary>
   {data.personal.includes(provider)?<p>Abra o aplicativo oficial e use seu próprio login. Registre somente um apelido fictício. Nunca envie cookies, tokens ou arquivos.</p>:<p>Referência opaca gerada no cofre local. Escopo {data.scope}.</p>}
   <Form op="create" title="Configurar" send={send} extra={{provider}}>
    <Field name="account" label="Apelido fictício" value="conta-lab"/>
    <Field name="model" label="Modelo simulado" value="modelo-lab"/>
    <Field name="region" label="Região" value="local"/>
    <Field name="quota" label="Cota de testes" type="number" value="10"/>
    <Field name="expires" label="Expiração" type="date"/>
   </Form>
  </details>)}
  {!data.records.length&&<p>Sem conexões.</p>}
  {data.records.slice().reverse().map(r=><details key={r.id}><summary>{r.provider} · {r.account} · {r.status} · {r.real}</summary>
   <p>{r.product} · {r.model} · {r.runtime} · {r.scope} · {r.region} · {r.used}/{r.quota} · {r.expires} · {r.last}</p>
   {r.ref&&<><p>Referência {r.ref}</p><Form op="test" title="Testar simulação" send={send} extra={{id:r.id}}><Field name="case" label="Cenário" options={['200','401','403','429','timeout']}/></Form>
    <Form op="rotate" title="Rotacionar" send={send} extra={{id:r.id}} confirm/></>}
   {r.status!=='Revogado'&&<Form op="revoke" title="Revogar" send={send} extra={{id:r.id}} confirm/>}
  </details>)}
 </>
}
