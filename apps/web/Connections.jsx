import React from 'react'
import {Field,Form} from './campos.jsx'
export default function Connections({data,send,trial}){
 return <>
  <h2>IA · Conexões · {data.scope}</h2>
  <p>{trial?'Somente simulação. Teste real desativado, sujeito a cobrança. Nenhuma conexão autoriza tarefas no servidor.':`Quem responde agora: ${data.engine.name}. Cadastrar uma conexão não chama o provedor: a chamada real exige autorização e controle de saída de rede.`}</p>
  {[...data.providers,...data.personal].map(provider=><details key={provider}><summary>{provider}</summary>
   {data.personal.includes(provider)?<p>Abra o aplicativo oficial e use seu próprio login. Registre somente um apelido. Nunca envie cookies, tokens ou arquivos.</p>:<p>Referência opaca gerada no cofre local. Escopo {data.scope}.</p>}
   <Form op="create" title="Configurar" send={send} extra={{provider}}>
    <Field name="account" label="Apelido" value="conta-lab"/>
    <Field name="model" label={trial?"Modelo simulado":"Modelo"} value={trial?"modelo-lab":""}/>
    <Field name="region" label="Região" value="local"/>
    <Field name="quota" label="Cota de testes" type="number" value="10"/>
    <Field name="expires" label="Expiração" type="date"/>
   </Form>
  </details>)}
  {!data.records.length&&<p>Sem conexões.</p>}
  {data.records.slice().reverse().map(r=><details key={r.id}><summary>{r.provider} · {r.account} · {r.status} · {r.real}</summary>
   <p>{r.product} · {r.model} · {r.runtime} · {r.scope} · {r.region} · {r.used}/{r.quota} · {r.expires} · {r.last}</p>
   {r.ref&&<><p>Referência {r.ref}</p>{trial&&<Form op="test" title="Testar simulação" send={send} extra={{id:r.id}}><Field name="case" label="Cenário" options={['200','401','403','429','timeout']}/></Form>}
    <Form op="rotate" title="Rotacionar" send={send} extra={{id:r.id}} confirm/></>}
   {r.status!=='Revogado'&&<Form op="revoke" title="Revogar" send={send} extra={{id:r.id}} confirm/>}
  </details>)}
 </>
}
