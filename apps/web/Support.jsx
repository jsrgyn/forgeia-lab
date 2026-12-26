import React,{useState} from 'react'
import {Field,Form} from './campos.jsx'
import {Dados,Detalhes} from './Pecas.jsx'
import {Ato,Colecao,Consulta,Item,Operacao,dataHora} from './Colecao.jsx'
const TODOS={optional:true,vazio:'Todos'}
export default function Support({data,send,trial}){
 const [result,show]=useState(null),[filters,keep]=useState({}),[analysis,explain]=useState(null)
 // A janela vai 60 s à frente: o relógio do servidor pode estar um pouco adiantado.
 const monta=({hours=1,...f})=>{const x={...f,start:Date.now()/1000-hours*3600+60,end:Date.now()/1000+60};keep(x);explain(null);return {filters:x}}
 const vazio=f=>Object.fromEntries(Object.entries(f).filter(([,v])=>v!==''))
 return <section><h2>Suporte e logs</h2>
  <p>Procura registros de erro para entender uma falha. Segredos são ocultados antes de guardar. O Suporte investiga e propõe, mas não corrige.</p>
  <Dados itens={[['Seu perfil',data.role],['Setores',data.scope.join(', ')],['Janela máxima',data.window/3600+' h'],['Limite por busca',data.limit+' registros'],['Guardado por',data.retention/3600+' h']]}/>
  {trial&&['Autoria','Operações'].includes(data.role)&&<Ato op="inject" depois={async r=>{keep({trace:r.trace});show(await send('query',{filters:{trace:r.trace}}))}}>Injetar falha sintética</Ato>}
  <Operacao titulo="Buscar registros" op="query" principal aberta><Form key={filters.trace} op="query" send={send} title="Buscar registros" prepara={f=>monta(vazio(f))} depois={show}>
   <Field name="hours" label="Últimas horas" type="number" min="1" max="24" value="1"/><Field name="text" label="Texto" optional/>
   <Field name="sector" label="Setor" options={data.scope} {...TODOS} vazio="Todos permitidos"/><Field name="level" label="Nível" options={data.levels} {...TODOS}/>
   <Field name="code" label="Código do erro" optional/><Field name="demand" label="Demanda" optional/><Field name="trace" label="Trace ID" optional value={filters.trace||''} ajuda="Rastreia o mesmo pedido em todos os serviços."/>
   <Field name="version" label="Versão" optional/><Field name="agent" label="Agente" optional/></Form></Operacao>
  {result&&<section aria-label="Resultado da busca"><h3>Resultado</h3>
   <p role="status">{result.rows.length} registro(s) · {dataHora(result.window.start)} a {dataHora(result.window.end)}</p>
   {result.alerts.map(a=><p key={a.code+a.component}><strong>Alerta</strong> · {a.code} · {a.component} · {a.count} erros · {a.rule}</p>)}
   {result.groups.length>0&&<><h4>Ocorrências agrupadas</h4><ul>{result.groups.map(g=><li key={g.code+g.component+g.level}>{g.level} {g.code||'sem código'} · {g.component} · {g.count} vez(es)</li>)}</ul></>}
   <h4>Chamados e fila técnica</h4>
   {result.incidents.length?result.incidents.map(i=><p key={i.tracking}>Chamado {i.code||'pendente'} · {i.status} · {i.queue} · responsável {i.owner||'—'} · {i.receipts} recepção(ões)</p>):<p>Nenhum chamado ligado a esta busca.</p>}
   {result.related.map((r,i)=><p key={i}>{r.provider} · {r.kind} {r.ref} · {r.status}</p>)}
   <Colecao de="rows" itens={result.rows} so nome={['registro','registros']} titulo="Registros" filtros={{level:'Nível',sector:'Setor'}} vazio={['Nenhum registro na janela','Aumente as horas ou tire um filtro.']}>{r=>
    <Item key={r.id} titulo={(r.code||r.level)+' · '+dataHora(r.time)} selo={r.level} linhas={[`${r.sector} · ${r.agent||'sem agente'}`,r.message+(r.instruction?' · instrução ignorada':'')]} tecnico={{Registro:r.id}}/>}</Colecao>
   <Dados itens={[...Object.entries(result.metrics.levels),['Trechos rastreados',result.metrics.spans]]}/>
   <Consulta titulo="Linha do tempo"><ol>{result.timeline.map((t,i)=><li key={i}>{dataHora(t.time)} · {t.kind} · {t.text}</li>)}</ol></Consulta>
   <Detalhes titulo="Consultas equivalentes em outras ferramentas" itens={result.contracts}/>
   <h4>Pedir análise ao agente</h4><div className="conteudo-acoes">{data.skills.map(s=><Ato key={s} op="analyze" args={{filters,skill:s}} depois={explain}>{s}</Ato>)}</div></section>}
  {analysis&&<article aria-label="Análise do agente" className="resultado"><h3>{analysis.skill}</h3><p>{analysis.summary}</p>
   <ul>{analysis.uncertainties.map(u=><li key={u}>Incerteza · {u}</li>)}</ul><p>Execução pelo agente · {analysis.executed?'sim':'não'}</p>
   {analysis.proposal&&<p>Proposta {analysis.proposal.id.slice(0,12)} · {analysis.proposal.status}</p>}
   {analysis.proposal&&data.role==='Operações'&&<Form op="authorize" send={send} title="Autorizar execução humana" extra={{proposal:analysis.proposal.id}}><Field name="reason" label="Motivo da autorização"/></Form>}
   <Detalhes itens={{Evidências:analysis.evidence.join(', ')}}/></article>}
  <Colecao de="approvals" chave="proposal" nome={['autorização','autorizações']} titulo="Autorizações dadas" ordem="recentes" vazio={['Nenhuma autorização','Uma proposta só é executada por pessoa, depois de autorizada por Operações.']}>{x=>
   <Item key={x.proposal} titulo={`Autorizado ${x.proposal.slice(0,12)} · ${x.note}`} selo="Autorizada"/>}</Colecao>
  <Consulta titulo="Integrações"><Dados itens={Object.entries(data.adapters).map(([k,v])=>[k,v.level+' · '+v.detail])}/></Consulta>
 </section>
}
