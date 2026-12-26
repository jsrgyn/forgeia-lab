import React,{useState} from 'react'
import {Field,Form,Marca,Marcas} from './campos.jsx'
import {Tabela} from './Pecas.jsx'
import {Ato,Colecao,Consulta,EscolhaDe,Item,Operacao,Resultado,dataHora} from './Colecao.jsx'
const FORMATOS=[['runner','Executor isolado (JSON)'],['junit','JUnit (XML)'],['k6','k6 (resumo JSON)'],['jtl','JMeter (CSV)'],['jenkins','Jenkins (JSON)'],['collection','Coleção Postman ou Insomnia']].map(([id,name])=>({id,name}))
const SHA='[0-9a-f]{40}',curto=x=>x.slice(0,12)
async function importar({file,...v},d){
 const texto=await d.get('file').text(),synthetic=v.synthetic==='on'
 if(v.format!=='runner')return {...v,file:undefined,content:texto,synthetic}
 const r=JSON.parse(texto);return {...v,file:undefined,synthetic,format:'junit',content:r.content,performance:r.performance,sha:r.sha,artifact:r.artifact,environment:r.environment,tests:r.runner,pipeline:r.pipeline,fixture:r.fixture,tool:'Runner isolado'}
}
export default function QA({data,send}){
 const [contract,show]=useState(null),qa=data.role==='QA',dev=['Autoria','Engenharia'].includes(data.role)
 return <section><h2>QA e evidências</h2>
  <p>Guarda os casos de teste, os resultados e os defeitos. Uma versão só é liberada com evidência completa e aprovação de uma pessoa da Qualidade. Seu perfil: {data.role}.</p>
  {qa&&<><Operacao titulo="Novo caso de teste" op="case" principal><Form op="case" send={send} title="Salvar caso" limpa prepara={f=>({plan:'',...f,mandatory:f.mandatory==='on'})}>
   <Field name="name" label="Nome do caso"/><Field name="requirement" label="Requisito (demanda)" placeholder="D01"/><Field name="plan" label="Plano" value="Regressão" optional/><Field name="type" label="Tipo" options={['Funcional','API','Desempenho']} value="Funcional"/>
   <Marca name="mandatory" label="Evidência obrigatória" value ajuda="Sem este caso aprovado, a versão não é liberada."/></Form></Operacao>
  <Operacao titulo="Importar resultado" op="import"><Form op="import" send={send} title="Importar resultado" prepara={importar}>
   <Field name="file" label="Arquivo" type="file"/><Field name="format" label="Formato" options={FORMATOS} value="runner" ajuda="No formato do executor isolado, os campos abaixo vêm do próprio arquivo."/>
   <Field name="tool" label="Ferramenta" options={Object.keys(data.runners)} value={Object.keys(data.runners)[0]}/><Field name="sha" label="Código da versão testada (SHA)" pattern={SHA} optional/><Field name="artifact" label="Artefato" optional/>
   <Field name="environment" label="Ambiente" value="simulação" optional/><Field name="tests" label="Versão dos testes" optional/><Field name="pipeline" label="Pipeline" options={Object.keys(data.pipelines)} optional vazio="Externo"/><Marca name="synthetic" label="Resultado inventado, só para ensaio"/></Form></Operacao></>}
  <Colecao de="gates" chave="sha" nome={['versão','versões']} titulo="Liberação por versão" ordem="recentes" filtros={{evidence:'Evidência'}} vazio={['Nenhuma versão testada','Importe um resultado para ver o que falta para liberar.']}>{g=>
   <Item key={g.sha} titulo={'Versão '+curto(g.sha)} selo={g.release} linhas={['Evidência '+g.evidence.toLowerCase()]} tecnico={{SHA:g.sha}} acoes={qa&&g.evidence==='Completa'&&!g.human&&<Ato op="signoff" args={{sha:g.sha}} principal confirma="Você declara que conferiu as evidências desta versão.">Aprovar como QA humano</Ato>}>
    {g.reasons.length>0&&<ul aria-label="Pendências">{g.reasons.map(r=><li key={r}>{r}</li>)}</ul>}</Item>}</Colecao>
  <Colecao de="defects" nome={['defeito','defeitos']} titulo="Defeitos" ordem="recentes" filtros={{status:'Situação'}} vazio={['Nenhum defeito','Um teste que falha abre um defeito aqui.']}>{d=>
   <Item key={d.id} titulo={`${d.title} · ${d.status} · SHA ${curto(d.sha)}`} selo={d.status}><ol>{d.history.map((h,i)=><li key={i}>{h.status} · {h.actor}</li>)}</ol>
    {dev&&d.status==='Aberto'&&<Operacao titulo="Informar correção" op="fix"><Form op="fix" send={send} title="Marcar corrigido" extra={{id:d.id}}><Field name="sha" label="SHA da correção" pattern={SHA} ajuda="O código de 40 caracteres da versão com a correção."/></Form></Operacao>}
    {qa&&d.status==='Corrigido'&&<Operacao titulo="Registrar reteste" op="retest"><Form op="retest" send={send} title="Registrar reteste" extra={{id:d.id}}><EscolhaDe name="execution" label="Execução do reteste" de="executions" filtro={x=>x.sha===d.fix&&!x.synthetic} opcao={x=>({id:x.id,name:`${x.tool} · ${x.fixture} · ${dataHora(x.at)}`})}/></Form></Operacao>}</Item>}</Colecao>
  <Colecao de="cases" nome={['caso','casos']} titulo="Casos" ordem="recentes" filtros={{kind:'Tipo'}} vazio={['Nenhum caso cadastrado','A Qualidade cadastra aqui o que precisa ser testado.']}>{c=>
   <Item key={c.id} titulo={c.name} selo={c.mandatory?'Obrigatório':'Opcional'} linhas={[`${c.requirement} · ${c.kind} · autoria ${c.author}`]}/>}</Colecao>
  <Colecao de="executions" nome={['execução','execuções']} titulo="Execuções" ordem="recentes" filtros={{tool:'Ferramenta'}} vazio={['Nenhuma execução','Importe o resultado de um teste.']}>{e=>
   <Item key={e.id} titulo={`${e.tool} · ${e.pipeline||'externo'}`} selo={e.synthetic?'Inventado':'Real'} linhas={[`${dataHora(e.at)} · ${e.environment}${e.fixture?' · base '+e.fixture:''}`,e.performance&&`Desempenho · ${e.performance.requests} requisições · 95% respondem em até ${e.performance.p95} ms · erros ${e.performance.errors??e.performance.failed_rate}`]} tecnico={{SHA:e.sha}}>
    <ul>{e.results.map((r,i)=><li key={i}>{r.status} · {r.name}{r.detail&&' · '+r.detail}</li>)}</ul></Item>}</Colecao>
  {(data.role==='Produto'||data.grants.length>0)&&<h3>Ferramentas por agente</h3>}
  {data.role==='Produto'&&<Operacao titulo="Autorizar ferramentas" op="grant"><Form op="grant" send={send} title="Autorizar ferramentas" prepara={(f,d)=>({agent:f.agent,tools:d.getAll('tool'),tool:undefined})}><EscolhaDe name="agent" label="Agente" de="agents"/><Marcas name="tool" label="Ferramentas" options={data.tools}/></Form></Operacao>}
  {data.grants.length>0&&<Tabela titulo="Autorizações" colunas={['Agente','Ferramentas']} linhas={data.grants.map(g=>[g.name,g.tools.join(', ')])}/>}
  <Consulta titulo="Ferramentas, edições e limites"><h4>Gestão de testes</h4>
   {Object.entries(data.management).map(([k,v])=><p key={k}>{k} · {v.api} · {v.level} · integração externa não verificada {v.level==='Contrato local'&&<Ato op="contract" args={{edition:k}} depois={r=>show(r.request)}>{'Montar requisição '+k}</Ato>}</p>)}
   <Resultado titulo="Requisição pronta, sem envio" r={contract} fechar={()=>show(null)}/>
   <h4>Execução e formatos</h4>{Object.entries(data.runners).map(([k,v])=><p key={k}>{k} · {v.level} · {v.format} · {v.installed?'disponível':'não instalado'}</p>)}</Consulta>
 </section>
}
