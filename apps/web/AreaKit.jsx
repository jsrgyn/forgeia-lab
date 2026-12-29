import React from 'react'
import {Etiqueta} from './componentes/selo.jsx'
import {Ato,Bloco} from './Colecao.jsx'
const pct=x=>Math.round(x*100)+'%'
// Situação de um kit: versão, agente, persona e habilidades que faltam avaliar.
export function Status({title,s}){
  return <article className="item" aria-label={title}>
    <header><h4>{title}</h4><Etiqueta>{s.kit?.status||'Não preparado'}</Etiqueta></header>
    <p>Kit: {s.kit?`${s.kit.name} v${s.kit.version} · ${s.kit.status}`:'não preparado'} · Agente: {s.agent?.name||'—'} · Persona efetiva: {s.agent?.effective?.persona_name||'nenhuma'}</p>
    {s.skills.length>0&&<details><summary>{s.skills.length} habilidade(s) · {s.skills.filter(k=>!k.evaluation).length} sem avaliação</summary><ul aria-label={'Skills de '+title}>{s.skills.map(k=><li key={k.id}>
      {k.name} v{k.version} · {k.status} · avaliação {k.evaluation?`${pct(k.evaluation.score)} (${k.evaluation.tests} testes, ${k.evaluation.ms} ms)`:'pendente'}
      {' '}<Ato op="evaluate" args={{id:k.id}}>{'Avaliar '+k.name}</Ato></li>)}</ul></details>}
    {s.tools.length>0&&<p>Ferramentas: {s.tools.map(t=>`${t.name} (${t.risk}, ${t.status})`).join(' · ')}</p>}
  </article>
}
// Preparo do kit em um bloco só. Depois de ativo, ele começa recolhido e o trabalho vem primeiro.
export function Preparo({ativo,children}){
  return <Bloco titulo="Preparação do kit" sobre="Prepare os rascunhos, crie o agente e avalie as habilidades. Depois revise, aprove e atribua em Personas e kits." aberto={!ativo}>
    <div className="conteudo-acoes"><Ato op="setup">Preparar rascunhos</Ato><Ato op="agents">Criar agente</Ato></div>{children}</Bloco>
}
export function AreaKit({title,data,children}){
  return <section>
    <h2>{title}</h2>
    <p>Trabalha com dados inventados. O que a IA escreve precisa de revisão humana, e nada é enviado para fora.</p>
    {children}
    <Preparo ativo={data.status.kit?.status==='Ativo'}>
      <Status title={data.status.persona?.name||'Persona'} s={data.status}/>
      {data.operator&&<p>Verificação independente · {data.operator.agent?.effective?.persona_name||'aguardando atribuição'}</p>}
      {data.adapters.length>0&&<p>Conectores desativados: {data.adapters.join(', ')}.</p>}</Preparo>
  </section>
}
export const reais=n=>n==null?'Ausente':(n/100).toLocaleString('pt-BR',{style:'currency',currency:'BRL'})
