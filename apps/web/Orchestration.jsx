import React from 'react'
import {Progresso} from './componentes/progresso.jsx'
import {Field,Form,Marcas} from './campos.jsx'
import {Ato,Bloco,Colecao,Consulta,Item,Operacao,dataHora} from './Colecao.jsx'
const LIMITS={steps:'Passos',depth:'Níveis de delegação',credits:'Créditos',seconds:'Tempo em segundos',parallel:'Tarefas ao mesmo tempo'}
function Task({p,t,by,send,candidates}){
  const peers=(candidates[t.area]||[]).filter(x=>x.persona!==t.persona),x={plan:p.id,task:t.id}
  return <li aria-label={'Tarefa '+t.title}>
    <p><strong>{t.title}</strong> · {t.status} · tentativa {t.attempts} · ciclo {t.cycle}{t.rework?' · devoluções '+t.rework:''}</p>
    {t.feedback&&<p>Última devolução: {t.feedback}</p>}{t.output&&<blockquote aria-label="Saída rotulada">{t.output.texto}</blockquote>}
    <div className="acoes">
      {t.status==='revisão'&&<Ato op="review" args={{...x,reviewer:t.reviewer,decision:'aprovar'}} principal>{'Aprovar como '+t.reviewer_name}</Ato>}{['falhas','bloqueada'].includes(t.status)&&<Ato op="reprocess" args={x}>Reprocessar</Ato>}</div>
    {t.status==='revisão'&&<Operacao titulo="Devolver tarefa" op="review"><Form op="review" send={send} title="Devolver" extra={{...x,reviewer:t.reviewer,decision:'devolver'}}><Field name="reason" label="Motivo da devolução"/></Form></Operacao>}
    {t.persona&&['fila','falhas'].includes(t.status)&&peers.length>0&&<Operacao titulo="Delegar tarefa" op="delegate"><Form op="delegate" send={send} title="Delegar" extra={x}><Field name="target" label="Delegar a" options={peers.map(y=>({id:y.persona,name:y.persona_name+' · '+y.area}))}/></Form></Operacao>}
    <Consulta titulo="Quem faz, critérios e testes"><p>Faz: {t.persona_name} ({t.agent_name}) · kit {t.kit_name} · ferramenta {t.tool_name}. Confere: {t.verifier}. Revisa: {t.reviewer_name} ({t.reviewer_human}).</p><p>Depende de: {t.depends.map(d=>by[d]?.title).join(', ')||'nada'}</p><h5>Critérios</h5><ul>{t.criteria.map(y=><li key={y}>{y}</li>)}</ul><h5>Testes previstos</h5><ul>{t.tests.map(y=><li key={y}>{y}</li>)}</ul></Consulta>
    {t.runs.length>0&&<Consulta titulo={`Execuções (${t.runs.length})`}><ol>{t.runs.map((r,i)=><li key={i}>{r.result} · ciclo {r.cycle} · tentativa {r.attempt} · {r.tools.join(', ')} · custo {r.cost} · {r.ms} ms<p>Resumo: {r.reasoning}</p><p>Recebeu: {r.input}</p><p>Entregou: {r.output}</p></li>)}</ol></Consulta>}
  </li>
}
export default function Orchestration({data,send}){
  const areas=Object.keys(data.candidates)
  return <section>
    <h2>Orquestração</h2>
    <p>Divide um pedido entre as áreas e monta um plano com tarefas. Nada começa antes de a Engenharia aprovar o plano, e cada entrega é revisada por outra persona. {data.simulation?'Nesta simulação, as respostas são inventadas e nenhum serviço externo é chamado.':`Quem executa: ${data.engine.name}.`}</p>
    <p>Módulo {data.enabled?'ativado':'desativado'} neste ambiente · seu papel: {data.job||'—'}</p>
    {data.enabled&&<><Operacao titulo="Novo pedido" op="request" principal>
     {!areas.length&&<p>Nenhuma área tem persona ativa com kit e agente. Configure em Personas e kits.</p>}
     <Form op="request" send={send} title="Gerar plano" prepara={(f,d)=>{const L=d.getAll('areas');if(!L.length)throw Error('Escolha ao menos uma área.');return {...Object.fromEntries(Object.keys(f).map(k=>[k,undefined])),title:f.title,request:f.request,areas:L,limits:Object.fromEntries(Object.keys(LIMITS).map(k=>[k,+f[k]])),...(f.fail_area&&+f.fail_count?{simulate:{fail:{[f.fail_area]:+f.fail_count}}}:{})}}}>
      <Field name="title" label="Título" minLength={3} maxLength={80}/><Field name="request" label="Pedido" type="longo" minLength={10} maxLength={2000} ajuda="Conte o que precisa ficar pronto e para quem."/>
      <Marcas name="areas" label="Áreas" options={areas.map(a=>({id:a,name:a+' · '+data.candidates[a][0].persona_name}))}/>
      <details><summary>Limites do plano</summary>{Object.entries(LIMITS).map(([k,v])=><Field key={k} name={k} label={v} type="number" min="1" value={data.limits[k]}/>)}</details>
      {data.simulation&&<details><summary>Ensaiar uma falha</summary><Field name="fail_area" label="Área que falha" options={areas} optional vazio="Nenhuma"/><Field name="fail_count" label="Quantas vezes" type="number" min="0" max="6" value="0"/></details>}</Form></Operacao>
    <Colecao de="plans" nome={['plano','planos']} titulo="Planos" ordem="recentes" filtros={{status:'Situação'}} vazio={['Nenhum plano','Faça um pedido para as áreas montarem o primeiro plano.']}>{p=>{const by=Object.fromEntries(p.tasks.map(t=>[t.id,t])),groups=[...p.tree.children,{orchestrator:'Orquestrador geral',tasks:p.tasks.filter(t=>t.area==='Geral').map(t=>t.id)}],running=['Aprovado','Executando'].includes(p.status),x={plan:p.id},feitas=p.tasks.filter(t=>t.status==='aprovada').length,fim=['Entregue','Cancelado'].includes(p.status)
     return <Item key={p.id} nome={'Plano '+p.title} titulo={`${p.title} · ${p.status}`} selo={`${feitas} de ${p.tasks.length} tarefas`} linhas={[`Pedido de ${p.requester}: ${p.request}`,p.waits&&'Aguardando provedor. '+p.waits,`Uso: ${p.used.steps} de ${p.limits.steps} passos · ${p.used.credits} de ${p.limits.credits} créditos`]} acoes={<>
      {p.status==='Aguardando aprovação'&&<Ato op="approve_plan" args={x} principal>Aprovar plano</Ato>}{running&&<><Ato op="tick" args={x} principal>Executar próximo passo</Ato>{data.simulation&&<Ato op="tick" args={{...x,interrupt:true}}>Simular interrupção</Ato>}<Ato op="pause" args={x}>Pausar</Ato></>}
      {['Pausado','Intervenção humana','Limite atingido'].includes(p.status)&&<Ato op="resume" args={x} principal>Retomar</Ato>}{p.status==='Aguardando aprovação final'&&<Ato op="final" args={x} principal>Aprovar entrega final</Ato>}</>}>
      <Progresso rotulo="Tarefas aprovadas" valor={feitas} max={p.tasks.length} texto={`${feitas} de ${p.tasks.length}`}/>
      {!fim&&<Operacao titulo={p.status==='Aguardando aprovação'?'Devolver ou cancelar plano':'Cancelar plano'} op="cancel">{p.status==='Aguardando aprovação'&&<Form op="return_plan" send={send} title="Devolver plano" extra={x}><Field name="reason" label="Motivo para devolver"/></Form>}<Form op="cancel" send={send} title="Cancelar plano" extra={x} confirm="O plano para de vez. O que já foi feito continua no histórico."><Field name="reason" label="Motivo para cancelar"/></Form></Operacao>}
      {p.detections.length>0&&<><h5>Avisos do plano</h5><ul>{p.detections.map((d,i)=><li key={i}>{d.kind} · {d.detail}</li>)}</ul></>}
      <Bloco titulo={`Tarefas (${p.tasks.length})`} aberto={!fim}><ul aria-label="Árvore do plano">{groups.map(n=><li key={n.orchestrator}><strong>{n.orchestrator}</strong><ul>{n.tasks.map(id=><Task key={id} {...{p,t:by[id],by,send,candidates:data.candidates}}/>)}</ul></li>)}</ul></Bloco>
      <Consulta titulo="Eventos e aprovações"><ul>{(p.events||[]).map((e,i)=><li key={i}>{dataHora(e.at)} · {e.text}</li>)}</ul><ul>{p.approvals.map((y,i)=><li key={i}>{y.decision} · {y.actor}{y.reason?' · '+y.reason:''}</li>)}</ul></Consulta></Item>}}</Colecao></>}
    <Consulta titulo="Manutenção"><Ato op="flag" args={{enabled:!data.enabled}} confirma={data.enabled?'Nenhum plano novo pode ser criado até ativar de novo.':undefined}>{data.enabled?'Desativar módulo':'Ativar módulo'}</Ato></Consulta>
  </section>
}
