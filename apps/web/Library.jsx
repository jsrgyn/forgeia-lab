import React,{useState} from 'react'
import {Form,Field} from './campos.jsx'
import {Antes} from './Dependencias.jsx'

export default function Library({data,send,navigate,session}){
  const [tab,pick]=useState('Ferramentas')
  const rows=data.records.filter(r=>r.tab===tab)
  const next={Rascunho:'validate',Validado:'review',Revisado:'publish'}
  const labels={validate:'Validar',review:'Revisar',publish:'Publicar',clone:'Clonar sem segredo',preview:'Dependentes',suspend:'Suspender novos usos',deprecate:'Depreciar',revoke:'Revogar imediatamente',rotate:'Gerar ou rotacionar referência'}
  return <>
    <h2>Biblioteca</h2>
    <nav>{Object.keys(data.options).map(t=><button key={t} aria-pressed={t===tab} onClick={()=>pick(t)}>{t}</button>)}<button onClick={()=>navigate("Skills")}>Skills</button></nav>
    <Antes {...{session}} cadastro="ferramenta" titulo="Criar rascunho">{()=><Form key={tab} send={send} op="draft" title="Criar rascunho" extra={{tab}}>
      <Field label="Nome do item" name="name"/>
      <Field label="Adaptador" name="adapter" options={data.options[tab]}/>
      {tab==='Regras'&&<><Field label="Comparação" name="comparison" options={['mínimo','máximo','igual']}/><Field label="Prioridade de 0 a 10" name="threshold" type="number"/></>}
      <Field label="Dependência" name="dependency" optional options={data.records.filter(x=>x.status==='Publicado').map(x=>({...x,name:x.name+' v'+x.version}))}/>
    </Form>}</Antes>
    {!rows.length&&<p>Sem itens nesta aba.</p>}
    {rows.slice().reverse().map(r=><details key={r.id}><summary>{r.name} · v{r.version} · {r.status}</summary>
      <p>{r.owner} · {r.scope} · {r.adapter} · Risco {r.risk} · {r.permission} · {r.classification} · {r.limit}</p>
      <p>Entrada {r.input} · Saída {r.output} · Exemplo {r.example}</p>
      {tab==='Regras'&&<p>Prioridade · {r.comparison} {r.threshold}</p>}
      {r.ref&&<p>Referência opaca {r.ref}</p>}
      <p>{r.digest}</p>
      {[next[r.status],'clone','preview',...(r.status==='Publicado'?['suspend','deprecate']:[]),r.status!=='Revogado'&&'revoke',tab==='Integrações'&&['Rascunho','Publicado'].includes(r.status)&&'rotate'].filter(Boolean).map(op=><Form key={op} title={labels[op]} extra={{id:r.id}} op={op} send={send} confirm={op!=='preview'}/>)}
      {r.status==='Publicado'&&<Form title="Executar" extra={{id:r.id}} op="run" send={send}><Field label="Entrada" name="value" optional/></Form>}
    </details>)}
  </>
}
