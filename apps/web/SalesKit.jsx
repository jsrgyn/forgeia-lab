import React from 'react'
import {AreaKit,reais} from './AreaKit.jsx'
import {Field,Form,Marca} from './campos.jsx'
import {Dados,Tabela} from './Pecas.jsx'
import {Ato,Colecao,Consulta,Item,Operacao,baixar} from './Colecao.jsx'
const centavos=v=>Math.round(+v*100)
export default function SalesKit({data,send}){
  const m=data.metrics
  return <AreaKit title="Kit de Vendas" data={data}>
    <Dados itens={[['Oportunidades',m.count],['Valor em aberto',reais(m.total)],['Conversão',m.conversion+'%'],['Previsão de venda',reais(m.forecast)]]}/>
    <Consulta titulo="Como a previsão é calculada"><Tabela titulo="Cada etapa pesa conforme a chance de fechar" colunas={['Etapa','Oportunidades','Peso']} linhas={Object.entries(m.counts).map(([s,n])=>[s,n,data.weights[s]+'%'])}/></Consulta>
    <Operacao titulo="Criar oportunidade" op="lead" principal sobre="O perfil ideal tem de 10 a 200 pessoas, em Serviços ou Educação.">
     <Form op="lead" send={send} title="Criar oportunidade" limpa prepara={f=>({...f,value:centavos(f.value),size:+f.size,consent:!!f.consent})}>
      <Field name="segment" label="Segmento" options={['Serviços','Educação','Varejo']} value="Serviços"/><Field name="size" label="Pessoas" type="number" min="1" max="5000"/><Field name="value" label="Valor em reais" type="number" step=".01" min=".01" max="1000000"/>
      <Marca name="consent" label="Contato fictício autorizou a abordagem" ajuda="Sem autorização, a oportunidade não avança."/></Form></Operacao>
    <Colecao de="deals" nome={['oportunidade','oportunidades']} titulo="Funil de vendas" ordem="recentes" filtros={{stage:'Etapa',segment:'Segmento'}} vazio={['Nenhuma oportunidade','Crie a primeira conta fictícia para trabalhar o funil.']}>{d=>{const a=(op,mais={})=>({op,args:{id:d.id,...mais}}),form=(op,title)=>({op,title,send,extra:{id:d.id}})
      return <Item key={d.id} titulo={d.account} selo={d.stage} linhas={[`${d.segment} · ${d.size} pessoas · ${reais(d.value)} · ${d.fit?'perfil ideal':'fora do perfil'}`,d.consent?d.contact:'Sem consentimento para contato',d.follow&&`Retorno em ${d.follow.day} · ${d.follow.message} · sem envio`]} acoes={<>
        {d.consent&&d.stage==='Qualificada'&&<Ato {...a('proposal')} principal>Gerar proposta</Ato>}{d.consent&&d.stage==='Proposta'&&<Ato {...a('review')} principal>Confirmar revisão</Ato>}{d.consent&&d.stage==='Revisada'&&<Ato {...a('approve')} principal>Aprovar proposta</Ato>}
        {d.consent&&d.stage==='Aprovada'&&<><Ato {...a('win')} principal>Registrar venda</Ato><Ato {...a('lose')} confirma="A oportunidade sai do funil como perdida.">Registrar perda</Ato></>}
        {d.lines&&<Ato {...a('files')} depois={f=>Object.entries(f).forEach(([ext,x])=>x?.content&&baixar(x.content,d.id+'.'+ext.toLowerCase()))}>Baixar proposta</Ato>}
        {d.consent&&<Ato {...a('revoke')} perigo confirma="O contato não pode mais ser abordado e os dados dele deixam de aparecer.">Revogar consentimento</Ato>}</>}>
        {d.lines&&<Consulta titulo="Ler proposta"><ul>{d.lines.map(l=><li key={l}>{l}</li>)}</ul></Consulta>}
        {d.consent&&d.stage==='Lead'&&d.fit&&<Operacao titulo="Qualificar" op="qualify"><Form {...form('qualify','Qualificar')} prepara={f=>({...f,budget:centavos(f.budget),deadline:+f.deadline,decision:!!f.decision})}>
          <Field name="need" label={data.questions[0]} options={['Agendamento','Relatórios']}/><Field name="budget" label={data.questions[2]+' (R$)'} type="number" min="1" step=".01"/><Field name="deadline" label="Prazo em dias" options={['30','60','90']} value="30"/><Marca name="decision" label="Responsável pela compra identificado" obrigatorio/></Form></Operacao>}
        {d.consent&&d.stage==='Aprovada'&&<Operacao titulo="Agendar retorno" op="follow"><Form {...form('follow','Agendar retorno simulado')} prepara={f=>({...f,days:+f.days})}><Field name="objection" label="Objeção" options={Object.keys(data.guide)}/><Field name="days" label="Retornar em quantos dias?" type="number" min="1" max="30" value="3"/></Form></Operacao>}</Item>}}</Colecao>
    <Consulta titulo="Roteiro de descoberta e objeções"><ol>{data.questions.map(q=><li key={q}>{q}</li>)}</ol><Dados itens={Object.entries(data.guide)}/></Consulta>
  </AreaKit>
}
