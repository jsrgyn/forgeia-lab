import React from 'react'
import {Form} from './campos.jsx'
export default function Software({data,send}){
 return <>
  <h2>Fábrica de Software</h2>
  <p>{data.steps.map(n=>n.queue).join(' → ')}</p>
  <Form op="install" send={send} title="Criar simulação no Designer" confirm/>
  <h3>Backlog atual</h3>
  {data.cards.map(r=><details key={r.code}><summary>{r.code} · {r.state} · v{r.version}</summary>
   <p>{r.criteria} · {r.reason} · Dependências {r.deps.join(', ')||'nenhuma'}</p><code>{r.hash}</code>
  </details>)}
  <h3>Janela e suporte · ensaios isolados</h3>
  {!data.records.length&&<p>Sem evidências verificadas.</p>}
  {data.records.map(r=><details key={r.run}><summary>{Object.keys(r.manifest.demandas).join(', ')} · {r.auth.janela} · retorno concluído</summary>
   <p>Base {r.manifest.base} · Patch {r.patch} · Revisão {r.review.pessoa} · SHA {r.manifest.sha}</p>
   <p>QA {r.qa.pessoa} · Prova {r.qa.prova} · Autorização simulada {r.auth.pessoa} · Digest {r.digest}</p>
   <p>DNA {r.rules.join(' · ')}</p>
   <p>Migrações {JSON.stringify(r.migration)} · Preservar leitura anterior até concluir o preenchimento.</p>
   <pre>{r.manual}</pre>
   <p>Treinamento · Busque Lua, alterne Ativo, Inativo e Todos. Confirme que a busca e as permissões permanecem.</p>
   <p>{r.incident} · Hotfix {r.hotfix}</p>
   <p>Aguardando revisão de reconciliação · {r.branches.join(', ')}</p>
   <p>Retorno ao pacote {r.rollback}</p>
  </details>)}
 </>
}
