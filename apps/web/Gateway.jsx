import React,{useState} from 'react'
import {Botao} from './componentes/base.jsx'
import {Field,Form} from './campos.jsx'
import {Ato,Colecao,Consulta,EscolhaDe,Item,Operacao,baixar} from './Colecao.jsx'
const EXT={texto:'txt',imagem:'svg','vídeo':'svg','áudio':'wav',embeddings:'json'}
export default function Gateway({data,send}){
  const [mode,select]=useState('texto'),provedor=p=>({id:p.id,name:p.name+' · '+(p.enabled?'ativo':'desativado')})
  if(!data.enabled)return <section><h2>Gateway de IA</h2><p>Indisponível neste ambiente.</p></section>
  return <section>
    <h2>Gateway de IA</h2>
    <p>Um ponto único para pedir texto, imagem, vídeo e áudio, com orçamento e aprovação. Neste ambiente a resposta é simulada e os créditos são fictícios. Use somente dados inventados.</p>
    <Operacao titulo="Fazer pedido" op="submit" principal>
      <Form op="submit" send={send} title="Enfileirar pedido" prepara={f=>({mode,prompt:f.prompt,seed:+f.seed,policy:f.policy,choices:[f.primary,f.other].filter(Boolean)})}>
        <Field name="mode" label="Modalidade" options={Object.keys(data.formats)} value={mode} mudar={v=>v&&select(v)} ajuda={`Entrega ${data.formats[mode]} · ${data.rates[mode]} crédito(s).`}/>
        <EscolhaDe name="primary" label="Provedor principal" de="providers" opcao={provedor}/>
        <EscolhaDe name="other" label="Alternativa autorizada" de="providers" opcao={provedor} optional ajuda="Usada se o principal falhar."/>
        <Field name="policy" label="Classificação" options={['Interna','Restrita']} value="Interna"/>
        <Field name="seed" label="Semente" type="number" min="0" value="7" ajuda="O mesmo número repete o mesmo resultado."/>
        <Field name="prompt" label="Pedido" type="longo" maxLength={512}/>
      </Form></Operacao>
    <Colecao de="jobs" nome={['pedido','pedidos']} titulo="Pedidos" ordem="recentes" filtros={{mode:'Modalidade',status:'Situação'}} vazio={['Nenhum pedido','Cadastre um provedor e faça o primeiro pedido.']}>{j=>
      <Item key={j.id} titulo={`${j.mode} · ${j.status}`} selo={j.approved?'Aprovado':j.status} linhas={[j.prompt,`${j.label} · pedido por ${j.author}`]} acoes={<>
        {j.status==='Na fila'&&<><Botao type="button" onClick={()=>send()}>Atualizar estado</Botao><Ato op="cancel" args={{id:j.id}} confirma="O pedido sai da fila. Você pode retomar depois.">Cancelar pedido</Ato></>}
        {j.status!=='Concluído'&&<Ato op="resume" args={{id:j.id}}>Retomar pedido</Ato>}
        {j.status==='Concluído'&&(j.approved?<Ato op="export" args={{id:j.id}} depois={r=>baixar(r.content,'ia-'+r.metadata.hash.slice(0,12)+'.'+EXT[r.metadata.mode],true,r.metadata.format)}>Baixar ativo aprovado</Ato>:<Ato op="approve" args={{id:j.id}}>Aprovar como revisor</Ato>)}</>}>
        <Consulta titulo="Proveniência e custo" r={j}/></Item>}</Colecao>
    <h3>Provedores e orçamento</h3>
    <Operacao titulo="Cadastrar provedor" op="register" sobre="Crie antes a referência em Central de APIs. A cota vale para toda a organização.">
      <Form op="register" send={send} title="Cadastrar simulador" limpa prepara={f=>({...f,budget:+f.budget,quota:+f.quota})}>
        <Field name="name" label="Nome do provedor"/><Field name="ref" label="Referência" options={Object.entries(data.refs).map(([id,name])=>({id,name}))}/>
        <Field name="budget" label="Orçamento em créditos" type="number" min="1" value="50"/><Field name="quota" label="Cota de pedidos" type="number" min="1" value="20"/></Form></Operacao>
    <Colecao de="providers" nome={['provedor','provedores']} ordem="recentes" vazio={['Nenhum provedor cadastrado','Cadastre um provedor para começar a fazer pedidos.']}>{p=>
      <Item key={p.id} titulo={p.name} selo={p.enabled?'Ativo':'Desativado'} linhas={[`Versão ${p.version} · ${p.spent} de ${p.budget} créditos gastos · ${p.reserved} reservados · ${p.calls} de ${p.quota} pedidos`]}
       acoes={<Ato op="toggle" args={{id:p.id}} confirma={p.enabled?'Novos pedidos deixam de usar este provedor.':undefined}>{(p.enabled?'Desativar ':'Ativar ')+p.name}</Ato>}/>}</Colecao>
  </section>
}
