import React,{useState} from 'react'
import {Botao} from './componentes/base.jsx'
import {Field,Form} from './campos.jsx'
import {Preparo,Status} from './AreaKit.jsx'
import {Ato,Colecao,Item,Leitura,Operacao} from './Colecao.jsx'
const NOMES={setup:'Rascunhos do kit',agents:'Agentes criados',evaluate:'Avaliação da habilidade',docs:'Documentação',webtest:'Teste de navegador',memory_search:'Memórias encontradas'}
export default function DevKit({data,send}){
  const [out,setOut]=useState(),mostra=op=>r=>setOut({op,r}),ato=(op,args={})=>({op,args,depois:NOMES[op]?mostra(op):()=>setOut()})
  return <section>
    <h2>Kit de Programação</h2>
    <p>O agente Téo explora, planeja começando pelos testes, corrige e revisa. Ada confere. As respostas são simuladas, mas os testes, o navegador e a conferência de QA rodam de verdade em um serviço isolado.</p>
    {!data.enabled&&<p role="status">Disponível somente no perfil de simulação.</p>}
    {out&&<article aria-label="Resultado" className="resultado"><h3>{NOMES[out.op]}</h3>
      {out.r.screenshot&&<img alt="Captura do teste de navegador" src={'data:image/png;base64,'+out.r.screenshot}/>}<Leitura r={{...out.r,screenshot:undefined}}/><Botao type="button" onClick={()=>setOut()}>Fechar resultado</Botao></article>}
    <Colecao de="demands" nome={['demanda','demandas']} titulo="Demandas" ordem="recentes" filtros={{stage:'Etapa'}} vazio={['Nenhuma demanda','Crie a demanda de exemplo para acompanhar o caminho completo.']}>{d=>{const a=(op,mais={})=>ato(op,{id:d.id,...mais})
      return <Item key={d.id} titulo={`${d.id} · ${d.title}`} selo={d.stage} linhas={['Pedido: '+d.request,d.red&&`Primeiro teste: ${d.red.cases.filter(x=>x.status==='falhou').length} de ${d.red.cases.length} falharam, como esperado`,d.debug&&`Correção: ${d.debug.failed.join(', ')} · hipótese: ${d.debug.hypothesis}`,d.green&&`Teste depois da mudança: ${d.green.cases.length} aprovados`,d.review&&`Revisão: ${d.review.human} com a persona ${d.review.persona}`,d.qa&&`QA: ${d.qa.actor} · ${d.qa.release}`]} tecnico={{'Versão com falha':d.red?.sha,'Versão aprovada':d.green?.sha,Pacote:d.green?.artifact}}
        rotulo="Ver plano" detalhe={()=><><ol aria-label="Plano">{d.plan.etapas.map(x=><li key={x}>{x}</li>)}</ol><p>Documentação usada: aurora-sdk {d.docs.versao} · {d.docs.entradas.join(', ')} · memórias usadas: {d.memory.length}</p></>} acoes={<>
        {d.stage==='Plano aguardando aprovação'&&<Ato {...a('approve_plan')} principal>Aprovar plano</Ato>}{d.stage==='Plano aprovado'&&<Ato {...a('red')} principal>Rodar teste vermelho</Ato>}
        {['Teste vermelho','Depuração'].includes(d.stage)&&<><Ato {...a('implement',{candidate:'primeira'})}>Implementar primeira versão</Ato><Ato {...a('implement',{candidate:'corrigida'})}>Implementar correção</Ato></>}
        {d.stage==='Teste verde'&&<Ato {...a('review',{verdict:'aprovar',note:'Critérios atendidos'})} principal>Aprovar revisão</Ato>}{d.stage==='Revisado'&&<Ato {...a('qa')} principal>Executar QA</Ato>}</>}/>}}</Colecao>
    <div className="conteudo-acoes"><Ato {...ato('demand')} principal={!data.demands.length}>{'Nova demanda: '+data.demand.title}</Ato>{data.demands[0]&&<Ato {...ato('webtest',{id:data.demands[0].id})}>Testar página no navegador isolado</Ato>}</div>
    <h3>Documentação por versão</h3>
    <Operacao titulo="Consultar documentação" op="docs" sobre="Busca só na versão que o projeto usa."><Form op="docs" send={send} title="Consultar documentação" prepara={f=>({consulta:'',...f})} depois={mostra('docs')}>
      <Field name="pacote" label="Pacote" options={['aurora-sdk','boreal-ui']} value="aurora-sdk"/><Field name="consulta" label="Consulta" value="buscar cliente"/><Field name="lock" label="Arquivo de versões do projeto" type="longo" value={data.lock}/></Form></Operacao>
    <p>Pacotes disponíveis: {data.packages.join(' · ')}. Serviço externo de documentação: {data.context7.status}.</p>
    <h3>Memória entre conversas</h3>
    <Operacao titulo="Propor memória" op="memory_propose"><Form op="memory_propose" send={send} title="Propor memória" depois={()=>setOut()} prepara={f=>({eventos:f.eventos.split('\n'),session:f.session,ttl_minutes:+f.ttl*1440,ttl:undefined})}>
      <Field name="eventos" label="O que aconteceu, uma linha por fato" type="longo" value={'plano aprovado\nteste verde do código de cliente'}/><Field name="session" label="Sessão" value="sessão 1"/><Field name="ttl" label="Validade em dias" type="number" min="1" max="365" value="30"/></Form></Operacao>
    <Operacao titulo="Buscar na memória" op="memory_search"><Form op="memory_search" send={send} title="Buscar memória" extra={{session:'nova sessão'}} depois={mostra('memory_search')}><Field name="query" label="Buscar na memória" value="código cliente"/></Form></Operacao>
    <Colecao de="memories" nome={['memória','memórias']} ordem="recentes" filtros={{status:'Situação'}} vazio={['Nenhuma memória','Proponha um resumo do que foi aprendido.']}>{m=>
      <Item key={m.id} titulo={m.session} selo={m.status} linhas={[`Proposta por ${m.proposer}${m.approver?' · aprovada por '+m.approver:''}`]} acoes={<>{m.status==='Proposta'&&<Ato {...ato('memory_approve',{id:m.id})}>Aprovar memória</Ato>}{m.status!=='Esquecida'&&<Ato {...ato('memory_forget',{id:m.id})} perigo confirma="Os agentes deixam de usar esta memória nas próximas conversas.">Esquecer</Ato>}</>}/>}</Colecao>
    <Preparo ativo={data.status.kit?.status==='Ativo'&&data.reviewer.kit?.status==='Ativo'}><Status title="Téo" s={data.status}/><Status title="Ada" s={data.reviewer}/></Preparo>
  </section>
}
