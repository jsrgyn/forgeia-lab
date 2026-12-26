import React from 'react'
import {Field,Form} from './campos.jsx'
export default function LocalAI({data,send}){
 const h=data.hardware
 return <>
  <h2>IA · Local</h2>
  <p>{h.runtime} · CPU {h.cpu} · RAM {h.free} de {h.ram} MiB livres · Disco {h.disk} MiB livres · Processos {h.pids}</p>
  <p>GPU · {h.gpu}</p>
  <p>Somente rede interna. Perfis opcionais limitados a 1 CPU e 2048 MiB. Download desativado.</p>
  <Form op="create" title="Cadastrar no catálogo" send={send}>
   <Field label="Servidor interno autorizado" name="server" options={data.servers}/>
   <Field label="Modelo" name="model"/><Field label="Origem" name="source"/>
   <Field label="Revisão hexadecimal" name="revision"/><Field label="Licença" name="license"/>
   <Field label="Quantização" name="quantization"/>
   {Object.entries({context:'Contexto',memory:'Memória MiB',size:'Download MiB',concurrency:'Concorrência',timeout:'Tempo limite em segundos'}).map(([name,label])=><Field key={name} {...{name,label}} type="number"/>)}
  </Form>
  {!data.records.length&&<p>Catálogo local vazio.</p>}
  {data.records.slice().reverse().map(r=><details key={r.id}><summary>{r.model} · {r.server} · {r.status}</summary>
    <p>{r.location} · {r.source} · {r.license} · {r.revision} · {r.quantization} · {r.size} MiB</p>
    <p>Instalados {r.installed?.join(', ')||'nenhum confirmado'} · Latência {r.latency_ms??'—'} ms · Pico da API {r.api_peak_kib??'—'} KiB · Tokens {r.tokens??'indisponível'}</p>
    <Form send={send} title="Descobrir modelos" op="discover" extra={{id:r.id}}/>
    {!r.reviewed&&<Form send={send} title="Confirmar conferência de origem e licença" op="review" extra={{id:r.id}} confirm/>}
    {r.reviewed&&<Form send={send} title="Testar localmente" op="test" extra={{id:r.id}} confirm/>}
    <button disabled>Download bloqueado · {r.size} MiB</button>
  </details>)}
 </>
}
