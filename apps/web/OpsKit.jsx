import React from 'react'
import {AreaKit} from './AreaKit.jsx'
import {Dados} from './Pecas.jsx'
import {Ato,Colecao,Consulta,Item,baixar} from './Colecao.jsx'
const PASSO={'Triagem humana':['communicate','Revisar comunicado'],'Comunicação revisada':['execute','Simular POP e retorno com Ivo'],'Contenção simulada':['report','Produzir pós-mortem'],'Pós-mortem':['approve','Aprovar pós-mortem']}
export default function OpsKit({data}){
  return <AreaKit title="Kit de Operações" data={data}>
    <Ato op="open" principal>Simular incidente na fila</Ato>
    <Colecao de="cases" nome={['incidente','incidentes']} titulo="Incidentes" ordem="recentes" filtros={{stage:'Etapa'}} vazio={['Nenhum incidente','Simule um incidente para acompanhar do aviso ao pós-mortem.']}>{d=>{const p=PASSO[d.stage]
      return <Item key={d.id} titulo={d.id} selo={d.stage} linhas={[d.analysis.summary+' Sem correção automática.',d.notice&&`Prioridade ${d.severity.priority} · ${d.notice}`,d.metrics&&d.metrics.risk+' · '+d.decision]} acoes={<>
        {p&&<Ato op={p[0]} args={{id:d.id}} principal>{p[1]}</Ato>}{d.metrics&&<Ato op="files" args={{id:d.id}} depois={f=>baixar(f.content,'controle.xlsx')}>Baixar controle</Ato>}</>} detalhe={()=><>
        <h5>Linha do tempo</h5><ol>{d.timeline.map(t=><li key={t.at}>{t.at} · {t.actor} · {t.stage}</li>)}</ol>
        {d.faq&&<p>{d.faq}</p>}{d.checks?.map(c=><p key={c.step}>{c.step} · fila {c.state}</p>)}
        <Consulta titulo="Procedimento e roteiro de retorno"><p>{d.pop.owner} · {d.pop.input} → {d.pop.output} · {d.pop.control}</p><ol>{[...d.pop.steps,...d.run.steps].map(s=><li key={s}>{s}</li>)}</ol><p>{d.run.rollback}</p></Consulta>
        {d.metrics&&<><h5>Indicadores do relatório</h5><Dados itens={[['Incidentes simulados',d.metrics.total],['Aprovados',d.metrics.approved],['Horas estimadas',d.metrics.hours+' (duas por ocorrência)'],['Lições',d.lessons]]}/></>}</>}/>}}</Colecao>
  </AreaKit>
}
