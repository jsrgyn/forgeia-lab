import React from 'react'
import {Botao} from './componentes/base.jsx'
import {AreaKit,reais} from './AreaKit.jsx'
import {Field,Form} from './campos.jsx'
import {Tabela} from './Pecas.jsx'
import {Colecao,Consulta,Item,Operacao,baixar} from './Colecao.jsx'
export default function DirectionKit({data,send}){
  const b=data.board
  return <AreaKit title="Kit de Direção" data={data}>
    <h3>Prioridades por pendências de aprovação</h3>
    <p>Quanto mais pendências, maior o risco de atraso. A qualidade considera aprovações e verificações técnicas.</p>
    <div className="fichas">{b.priorities.map(k=>{const v=b.indicators[k];return <Item key={k} titulo={k} selo={v.pending?v.pending+' pendentes':'Em dia'} linhas={[`${v.count} registros · ${v.verified} verificados · ${v.pending} pendentes`]} rotulo="Ver registros"
      detalhe={()=><Colecao de={['board','indicators',k,'evidence']} chave="seq" nome={['registro','registros']}>{x=><Item key={x.seq} titulo={x.id} selo={x.quality?'Verificado':'Sem validação final'} linhas={[x.stage||x.action]} tecnico={{Registro:x.seq}}/>}</Colecao>}/>})}</div>
    <Consulta titulo={`Capacidade configurada · ${b.capacity}`}><Tabela colunas={['Agente','Capacidade']} linhas={b.agents.map(x=>[x.name,x.capacity])}/></Consulta>
    <Consulta titulo={`Consumo de IA · ${b.spent} créditos simulados`}><Colecao de={['board','jobs']} nome={['pedido','pedidos']}>{x=><Item key={x.id} titulo={x.cost+' crédito(s)'} tecnico={{Pedido:x.id}}/>}</Colecao></Consulta>
    <Operacao titulo="Planejar trimestre" op="plan" principal><Form op="plan" send={send} title="Planejar trimestre" prepara={f=>({...f,budget:Math.round(+f.budget*100)})}>
      <Field name="quarter" label="Trimestre" options={[1,2,3,4].map(i=>'2027-T'+i)} value="2027-T1"/><Field name="budget" label="Orçamento em reais" type="number" min="1" max="1000000" value="25000"/></Form></Operacao>
    <Colecao de="plans" nome={['plano','planos']} titulo="Planos" ordem="recentes" filtros={{quarter:'Trimestre'}} vazio={['Nenhum plano','Informe o orçamento e planeje o primeiro trimestre.']}>{p=>
      <Item key={p.id} titulo={`Plano ${p.quarter} · ${reais(p.budget)}`} selo={p.decision?'Decidido':'Aguarda decisão'} linhas={['Sugestão da persona: '+p.suggestion,p.decision&&`${p.decision.person} decidiu por ${p.decision.scenario} · ${p.decision.reason}`]} rotulo="Ver plano"
        acoes={<Botao type="button" onClick={()=>baixar(JSON.stringify(p,null,2),p.quarter+'.json',false,'application/json')}>Baixar relatório de diretoria</Botao>} detalhe={()=><>
        <h5>Metas</h5><p>Contam a partir da base registrada quando o plano foi criado.</p><Tabela titulo="Metas do trimestre" colunas={['Meta','De','Para','Aumento']} linhas={p.okrs.map(o=>[o.title,o.base,o.target,'+'+o.increment])}/>
        <Tabela titulo="Cenários" colunas={['Cenário','Do orçamento','Comprometido','Reserva']} linhas={Object.entries(p.scenarios).map(([k,v])=>[k,v.rate+'%',reais(v.allocation),reais(v.reserve)])}/>
        <Consulta titulo="Base do plano e metas"><p>{p.provenance}</p>{p.okrs.map(o=><p key={o.area}>{o.area} · registros verificados {p.snapshot.indicators[o.area].evidence.filter(x=>x.quality).map(x=>x.seq).join(', ')||'nenhum'}</p>)}</Consulta>
        {!p.decision&&<Form op="decide" send={send} title="Registrar decisão" extra={{id:p.id}}><Field name="scenario" label="Cenário" options={Object.keys(p.scenarios)}/><Field name="reason" label="Motivo da decisão" type="longo" minLength={10} maxLength={300}/></Form>}</>}/>}</Colecao>
  </AreaKit>
}
