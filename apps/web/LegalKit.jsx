import React from 'react'
import {Caixa} from './componentes/base.jsx'
import {AreaKit} from './AreaKit.jsx'
import {Field,Form} from './campos.jsx'
import {Tabela} from './Pecas.jsx'
import {Ato,Colecao,Item,Operacao,baixar} from './Colecao.jsx'
export default function LegalKit({data,send}){
  return <AreaKit title="Kit Jurídico" data={data}>
    <p>{data.label}</p>
    <Operacao titulo="Revisar contrato" op="review" principal><Form op="review" send={send} title="Revisar contrato fictício" prepara={f=>({limit:+f.limit})}>
      <Field name="limit" label="Prazo de alerta em meses" type="number" min="1" max="60" value="24" ajuda="Confidencialidade acima deste prazo fica amarela."/></Form></Operacao>
    <Colecao de="cases" nome={['revisão','revisões']} titulo="Revisões" ordem="recentes" filtros={{stage:'Etapa'}} vazio={['Nenhuma revisão','Peça a primeira revisão para ver os riscos do contrato.']}>{d=>
      <Item key={d.id} titulo={d.id} selo={d.stage} linhas={['Quem aprova: '+d.designated,d.pending.length>0&&'Lançamento bloqueado · falta conferir '+d.pending.join(', ')]} acoes={<>
        {!d.pending.length&&!d.approved&&<Ato op="approve" args={{id:d.id}} principal>Aprovar em simulação</Ato>}
        <Ato op="files" args={{id:d.id}} depois={f=>Object.entries(f).forEach(([ext,x])=>x?.content&&baixar(x.content,'revisao.'+ext.toLowerCase()))}>Baixar documentos</Ato></>} detalhe={()=><>
        <h5>Riscos do contrato</h5><Tabela titulo="Probabilidade vezes impacto" colunas={['Cláusula','Texto','Por quê','Nota','Sugestão']} linhas={d.lines.map(x=>[x.number,x.text,x.reason,`${x.probability} × ${x.impact} = ${x.score}`,x.score?x.suggestion:'—'])}/>
        <h5>Confidencialidade</h5><p>Exclusividade gera alerta vermelho. Acima de {d.limit} meses, amarelo. Nos demais casos, verde.</p><Tabela titulo="Acordos" colunas={['Acordo','Meses','Exclusividade','Alerta']} linhas={d.ndas.map(n=>[n.id,n.months,n.exclusive?'exclusivo':'sem exclusividade',n.colour])}/>
        <h5>Controles de lançamento · versão {d.version}</h5>
        {d.approved?<ul>{Object.entries(data.controls).map(([k,v])=><li key={k}>{k} · {v}</li>)}</ul>:<Form op="check" send={send} title="Registrar conferência" extra={{id:d.id}} prepara={(f,x)=>({control:undefined,checked:x.getAll('control')})}><fieldset className="varios"><legend>O que já foi conferido</legend><div className="marcas">{Object.entries(data.controls).map(([k,v])=><label key={k}><Caixa type="checkbox" name="control" value={k} defaultChecked={!d.pending.includes(k)}/> {k} · {v}</label>)}</div></fieldset></Form>}</>}/>}</Colecao>
  </AreaKit>
}
