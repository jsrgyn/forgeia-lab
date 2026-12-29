import React,{useState} from 'react'
import {Botao} from './componentes/base.jsx'
import {Field,Form,Marcas} from './campos.jsx'
import {Dados,Tabela} from './Pecas.jsx'
import {Ato,Colecao,Consulta,Item,Operacao,Resultado,baixar} from './Colecao.jsx'
const fmt=v=>v===null||v===undefined?'indefinido':String(v)
export default function BI({data,send}){
 const [result,show]=useState(null),[args,keep]=useState(null),[contract,explain]=useState(null)
 const taxas=result&&Object.fromEntries(result.comparison.map(x=>[x.sector,x.sql.rate])),publica=r=>({platform:'Power BI',operation:'publish',report:r.id})
 return <section><h2>Analistas e BI</h2>
  <p>Perfil {data.role} · setores que você pode consultar: {data.sectors.join(', ')||'nenhum'}. As linhas dos dados nunca vão para um modelo externo.</p>
  {data.sectors.length>0&&<Operacao titulo="Calcular métricas" op="compute" principal><Form op="compute" send={send} title="Calcular" prepara={(f,d)=>{const a={alias:f.alias,start:f.start,end:f.end,sectors:d.getAll('sector')};keep(a);explain(null);return a}} depois={show}>
   <Field name="alias" label="Banco do setor (PostgreSQL)" ajuda="O nome de uso que está em Bancos de dados."/><Field name="start" label="Início" type="date" value="2026-11-01"/><Field name="end" label="Fim, sem contar este dia" type="date" value="2026-12-01"/>
   <Marcas name="sector" label="Setores" options={data.sectors} value={data.sectors}/></Form></Operacao>}
  {result&&<article aria-label="Resultado"><h3>Resultado</h3>
   <Tabela titulo="Conta no banco e conta independente" colunas={['Setor','Retrabalho no banco','Retrabalho conferido','Aprovação no banco (h)','Aprovação conferida (h)','Confere']} linhas={result.comparison.map(x=>[x.sector,fmt(x.sql.rate),fmt(x.python.rate),fmt(x.sql.hours),fmt(x.python.hours),x.match])}/>
   <p>Qualidade · {result.quality.rows} linhas · {result.quality.duplicates} duplicadas · {result.quality.null_returns} devoluções nulas · {result.quality.null_approved} sem aprovação</p>
   <img alt="Taxa de retrabalho por setor" style={{background:'#fff'}} src={'data:image/svg+xml;charset=utf-8,'+encodeURIComponent(result.svg)}/>
   <p>Fonte: {result.provenance.source}</p>
   <div className="conteudo-acoes">{['Produto','Operações','Autoria','Engenharia'].includes(data.role)&&<Ato op="report" args={args}>Gerar relatório reprodutível</Ato>}
   <Ato op="ai" args={{metric:'Taxa de retrabalho',aggregates:taxas}} depois={explain}>Enviar somente agregados ao modelo</Ato></div></article>}
  <Resultado titulo="Resposta" r={contract} fechar={()=>explain(null)}/>
  <Colecao de="reports" nome={['relatório','relatórios']} titulo="Relatórios" ordem="recentes" vazio={['Nenhum relatório gerado','Calcule as métricas e gere o primeiro.']}>{r=>{const review=r.review
   return <Item key={r.id} titulo={r.sectors.join(', ')} selo={review?.decision||'Sem revisão'} linhas={[`${r.period.start} a ${r.period.end} · autoria ${r.author} · ${review?review.decision+' por '+review.actor:'sem revisão'}`]} acoes={<>
    <Botao type="button" onClick={()=>baixar(r.markdown,'relatorio-'+r.id.slice(0,8)+'.md',false,'text/markdown')}>Baixar relatório Markdown</Botao>
    {data.role==='QA'&&!review&&r.author!==data.self&&<><Ato op="review" args={{id:r.id,decision:'Aprovado'}}>Aprovar relatório</Ato><Ato op="review" args={{id:r.id,decision:'Devolvido'}}>Devolver relatório</Ato></>}
    {data.role==='Produto'&&<Ato op="consent" args={publica(r)} confirma="Você autoriza que este relatório seja preparado para o Power BI. Neste ambiente nada é enviado.">Consentir publicação no Power BI</Ato>}
    <Ato op="bi" args={publica(r)} depois={explain}>Montar publicação Power BI</Ato></>}/>}}</Colecao>
  <Consulta titulo="Catálogo de métricas">{Object.entries(data.metrics).map(([k,m])=><section key={k}><h4>{k}</h4><Dados itens={[['Numerador',m.numerator],['Denominador',m.denominator],['Filtro',m.filter],['Período',m.period],['Sem dados',m.zero]]}/></section>)}<p>Origem: {data.provenance.source} · {data.provenance.refresh} · linhas {data.provenance.rows} · colunas {data.provenance.columns}</p></Consulta>
  <Consulta titulo="O que cada plataforma permite"><Tabela titulo="Matriz de capacidades" colunas={['Plataforma','Edição','Ler','Atualizar','Publicar','Alternativa']} linhas={Object.entries(data.platforms).map(([k,p])=>[k,p.edition,p.read,p.refresh,p.publish,p.alternative])}/>
   <p>Nenhuma integração externa foi verificada. Ler exige {data.operations.read}; atualizar, {data.operations.refresh} e consentimento; publicar, {data.operations.publish}, consentimento e revisão.</p><Dados itens={Object.entries(data.runtimes)}/><p>Equipe de dados: {data.team.map(x=>x.name+' ('+x.function+')').join(', ')||'nenhum agente cadastrado'}</p></Consulta>
 </section>
}
