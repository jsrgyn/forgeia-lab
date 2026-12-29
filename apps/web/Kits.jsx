import React,{useContext,useEffect,useState} from 'react'
import {Botao,Selecao} from './componentes/base.jsx'
import {Field,Form} from './campos.jsx'
import {Campo} from './Pecas.jsx'
import Autoria from './Autoria.jsx'
import {Ato,Colecao,Consulta,EscolhaDe,Item,MarcasDe,Operacao,Resultado,Tela,acha} from './Colecao.jsx'
const TYPES={area:'Área',persona:'Persona',skill:'Habilidade',tool:'Ferramenta',kit:'Kit'},PLURAL={area:'Áreas',persona:'Personas',skill:'Habilidades',tool:'Ferramentas',kit:'Kits'}
const ACTIONS={Rascunho:['submit','Enviar para revisão'],'Em revisão':['approve','Aprovar'],Aprovado:['activate','Ativar'],Suspenso:['resume','Retomar']}
const SO={persona:'O papel do agente: quem ele é e como trabalha.',skill:'Uma instrução com versão e teste.',tool:'Algo que o agente pode usar, com risco e limites.',kit:'Junta habilidades e ferramentas.',area:'Agrupa personas e kits.'}
function Registro({type,x,send}){
  const t=useContext(Tela),o={send,extra:{type,id:x.id}},passo=ACTIONS[x.status]
  return <Item titulo={x.name} selo={x.status} linhas={[`Versão ${x.version}${x.area?' · '+x.area:''} · autoria ${x.author}${x.approver?' · aprovado por '+x.approver:''}`,
    type==='persona'&&`${x.role} · tom ${x.tone} · responsável humano ${x.human} · revisão: ${x.reviewer}`,
    type==='tool'&&`Risco ${x.risk} · executor ${x.executor} · até ${x.limits?.calls_per_minute} chamadas por minuto, ${x.limits?.timeout_s} s cada · custo ${x.cost} · origem ${x.origin} · licença ${x.license}`,
    type==='kit'&&`Habilidades: ${x.skill_names.join(', ')||'nenhuma'} · Ferramentas: ${x.tool_names.join(', ')||'nenhuma'}`,
    type==='skill'&&x.test_results&&`Testes: ${x.test_results.filter(t=>t.passed).length} de ${x.test_results.length} aprovados`]}
    acoes={type!=='area'&&passo&&<Ato op={passo[0]} args={{type,id:x.id,reason:''}}>{passo[1]}</Ato>}>
    {type==='persona'&&<Consulta titulo="Autor e responsável"><Autoria session={t.session} tipo="Personas" id={x.id}/></Consulta>}
    {type!=='area'&&x.status!=='Revogado'&&<Operacao titulo="Suspender ou revogar" op="revoke">
      {x.status==='Ativo'&&<Form {...o} op="suspend" title="Suspender" nome={'Suspender '+x.name}><Field name="reason" label="Motivo da suspensão"/></Form>}
      <Form {...o} op="revoke" title="Revogar" nome={'Revogar '+x.name} confirm="Não dá para voltar atrás. Quem usa este item deixa de ter acesso a ele."><Field name="reason" label="Motivo da revogação"/></Form></Operacao>}</Item>
}
export default function Kits({data,send}){
  const [type,setType]=useState('persona'),[ver,verTipo]=useState('persona'),[agent,setAgent]=useState(''),[r,show]=useState(null)
  const t=useContext(Tela),it=data.items,[eff,setEff]=useState(null)
  // Depois de cada mudança, as permissões do agente escolhido são lidas de novo.
  useEffect(()=>{let vivo=true;if(agent)acha(t,'effective',{agent}).then(x=>vivo&&setEff(x)).catch(()=>vivo&&setEff(null));return ()=>{vivo=false}},[agent,data])
  function monta(f,fd){
    const d={name:f.name,area:f.area}
    if(type==='persona')for(const k of ['role','tone','responsibilities','limits','excellence','reviewer','human'])d[k]=f[k]
    if(type==='skill')Object.assign(d,{instructions:f.instructions,inputs:[f.input_name],outputs:[f.output_name],examples:[{input:f.test_input,output:f.example_output}],tests:[{input:f.test_input,expect:f.expect}]})
    if(type==='tool')Object.assign(d,{risk:f.risk,executor:f.executor,input:JSON.parse(f.input_schema),output:JSON.parse(f.output_schema),scopes:(f.scopes||'').split(',').map(s=>s.trim()).filter(Boolean),limits:{calls_per_minute:+f.calls,timeout_s:+f.timeout},cost:f.cost,origin:f.origin,license:f.license})
    if(type==='kit')Object.assign(d,{skills:fd.getAll('skills'),tools:fd.getAll('tools')})
    return {type,data:d}
  }
  return <section>
    <h2>Personas e kits</h2>
    <p>Um agente só usa o que o kit ativo da persona dele permite. Quem cria um item não pode aprovar nem ativar o mesmo item.</p>
    {!data.enabled&&<p role="status">O módulo está desativado neste ambiente. Ative em Manutenção, no fim da tela.</p>}
    <Operacao titulo="Novo item" op="create" principal>
      <Campo rotulo="Tipo" ajuda={SO[type]}>{l=><Selecao {...l} value={type} onChange={e=>setType(e.target.value)}>{Object.entries(TYPES).map(([k,v])=><option key={k} value={k}>{v}</option>)}</Selecao>}</Campo>
      <Form key={type} op="create" send={(op,a)=>send(op,monta(a.f,a.fd))} title={'Criar '+TYPES[type].toLowerCase()} prepara={(f,fd)=>({f,fd})}>
      <Field name="name" label="Nome"/>{!['area','tool'].includes(type)&&<EscolhaDe name="area" label="Área" de={["choices","area"]}/>}
      {type==='persona'&&<><Field name="role" label="Papel"/><Field name="tone" label="Tom"/><Field name="responsibilities" label="Responsabilidades"/><Field name="limits" label="Limites"/><Field name="excellence" label="Critério de excelência"/><Field name="reviewer" label="Revisor obrigatório" ajuda="O nome de outra persona."/><Field name="human" label="Responsável humano" options={data.people}/></>}
      {type==='skill'&&<><Field name="instructions" label="Instruções" type="markdown" modelo="habilidade" minLength={10} maxLength={4000}/><Field name="input_name" label="Nome da entrada"/><Field name="output_name" label="Nome da saída"/><Field name="test_input" label="Entrada de teste"/><Field name="example_output" label="Saída do exemplo"/><Field name="expect" label="Resultado esperado no teste"/></>}
      {type==='tool'&&<><Field name="risk" label="Classe de risco" options={data.risks}/><Field name="executor" label="Executor" options={data.executors}/><Field name="origin" label="Origem"/><Field name="license" label="Licença"/><Field name="cost" label="Custo" value="sem custo"/><Field name="scopes" label="Escopos" optional ajuda="Separe por vírgula."/>
        <Field name="calls" label="Chamadas por minuto" type="number" min="1" max="600" value="30"/><Field name="timeout" label="Tempo limite em segundos" type="number" min="1" max="120" value="10"/>
        <Field name="input_schema" label="Formato da entrada (JSON Schema)" type="longo" value={'{"type":"object","properties":{"texto":{"type":"string"}},"required":["texto"]}'} ajuda="Diz quais dados a ferramenta recebe."/><Field name="output_schema" label="Formato da saída (JSON Schema)" type="longo" value={'{"type":"object","properties":{"resultado":{"type":"string"}}}'}/></>}
      {type==='kit'&&<><MarcasDe name="skills" label="Habilidades ativas" de={['choices','skill']}/><MarcasDe name="tools" label="Ferramentas ativas" de={['choices','tool']}/></>}</Form></Operacao>
    <h3>Itens</h3>
    <div className="conteudo-acoes" role="group" aria-label="Tipo de item">{Object.keys(TYPES).map(k=><Botao type="button" key={k} aria-pressed={ver===k} onClick={()=>verTipo(k)}>{PLURAL[k]} ({data.cortes?.['items/'+k]||it[k].length})</Botao>)}</div>
    <Colecao key={ver} de={['items',ver]} nome={[TYPES[ver].toLowerCase(),PLURAL[ver].toLowerCase()]} ordem="recentes" filtros={{status:'Situação',...(ver==='area'||ver==='tool'?{}:{area:'Área'})}} vazio={['Nenhum item','Crie o primeiro em Novo item.']}>{x=><Registro key={x.id} type={ver} {...{x,send}}/>}</Colecao>
    <h3>Atribuições</h3>
    <Operacao titulo="Dar uma persona a um agente" op="assign"><Form op="assign" send={send} title="Atribuir persona ao agente" extra={{type:'agent'}}><EscolhaDe name="agent" label="Agente" de={['choices','agente']}/><EscolhaDe name="persona" label="Persona" de={['choices','persona']}/></Form></Operacao>
    <Operacao titulo="Dar um kit a uma persona" op="assign"><Form op="assign" send={send} title="Atribuir kit à persona" extra={{type:'kit'}} prepara={f=>({sector:'',...f})}><EscolhaDe name="persona" label="Persona que recebe" de={['choices','persona']}/><EscolhaDe name="kit" label="Kit" de={['choices','kit']}/><Field name="scope" label="Escopo" options={data.scopes}/><Field name="sector" label="Setor" optional ajuda="Preencha quando o escopo for setor."/><Field name="mode" label="Modo" options={[{id:'conceder',name:'Conceder'},{id:'negar',name:'Negar'}]} value="conceder"/></Form></Operacao>
    <Colecao de="bindings" nome={['atribuição','atribuições']} ordem="recentes" vazio={['Nenhuma atribuição','Dê uma persona a um agente para ele poder trabalhar.']} desenha={l=><ul aria-label="Atribuições ativas">{l.map(b=><li key={b.id}>{b.type==='agent'?`${b.agent_name||'Agente removido'} → ${b.persona_name}`:`${b.persona_name} ← ${b.kit_name} · ${b.scope}${b.sector?' '+b.sector:''} · ${b.mode}`} <Ato op="unassign" args={{id:b.id}} confirma="Quem dependia desta atribuição perde o acesso agora.">Remover</Ato></li>)}</ul>}/>
    <h3>Permissões efetivas</h3>
    <Form title="Conferir permissões" fazer={f=>setAgent(f.agent)||true}><EscolhaDe name="agent" label="Conferir agente" de={['choices','agente']}/></Form>
    {eff&&<div role="group" aria-label="Permissões efetivas"><p>Persona: {eff.persona_name||'nenhuma'}{eff.reason?' · '+eff.reason:''}</p><p>Kits: {eff.kit_names.join(', ')||'nenhum'}</p><p>Habilidades: {eff.skill_names.join(', ')||'nenhuma'}</p><p>Ferramentas:</p><ul aria-label="Ferramentas permitidas">{eff.tool_names?.map(n=><li key={n}>{n}</li>)}</ul></div>}
    <Operacao titulo="Simular uma chamada" op="simulate" sobre="Mostra se o agente poderia usar a ferramenta. Nada é executado."><Form op="simulate" send={send} title="Simular" prepara={f=>({...f,input:JSON.parse(f.input||'{}')})} depois={x=>show(['Chamada simulada',{permitido:x.permitted,efeito:x.effect,risco:x.risk,executor:x.executor,pede_confirmacao:x.confirmation,output:x.output}])}><EscolhaDe name="agent" label="Agente da simulação" de={['choices','agente']}/><EscolhaDe name="tool" label="Ferramenta" de={['choices','ferramenta']}/><Field name="input" label="Dados de entrada (JSON)" type="longo" value='{"texto":"exemplo"}'/></Form></Operacao>
    <Operacao titulo="Comparar versões" op="compare"><Form op="compare" send={send} title="Comparar" prepara={f=>({id:f.id,a:+f.a,b:+f.b})} depois={x=>show([`Diferenças entre as versões ${x.a} e ${x.b}`,x.changes])}><EscolhaDe name="id" label="Item" de={['choices','versoes']}/><Field name="a" label="Primeira versão" type="number" min="1" value="1"/><Field name="b" label="Segunda versão" type="number" min="1" value="2"/></Form></Operacao>
    {r&&<Resultado titulo={r[0]} r={r[1]} fechar={()=>show(null)}/>}
    <Consulta titulo="Manutenção"><p>Módulo {data.enabled?'ativado':'desativado'} neste ambiente · migração {data.migration?data.migration.state:'não aplicada'}</p>
      <div className="conteudo-acoes"><Ato op="flag" args={{enabled:!data.enabled}} confirma={data.enabled?'Agentes deixam de usar kits e personas até você ativar de novo.':undefined}>{data.enabled?'Desativar módulo':'Ativar módulo'}</Ato><Ato op="migrate" confirma="Traz os itens do catálogo antigo para cá.">Aplicar migração do catálogo</Ato><Ato op="rollback" perigo confirma="Os itens trazidos pela migração deixam de valer.">Reverter migração</Ato></div></Consulta>
  </section>
}
