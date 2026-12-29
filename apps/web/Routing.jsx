import React,{useState} from 'react'
import {Field,Form} from './campos.jsx'
import {Colecao,EscolhaDe,Item,Operacao,Resultado} from './Colecao.jsx'
export default function Routing({data,send}){
 const options=data.profiles,[r,show]=useState(null),nomes=Object.fromEntries(options.map(x=>[x.id,x.name]))
 const legivel=x=>x&&Object.fromEntries(Object.entries(x).map(([k,v])=>[k,k==='rejected'&&v&&!Array.isArray(v)?Object.entries(v).map(([m,why])=>(nomes[m]||m)+': '+why):typeof v==='string'?nomes[v]||v:v]))
 return <section>
  <h2>IA · Políticas de seleção</h2>
  <p>Decide qual modelo responde cada pedido. O orçamento e a cota são créditos de ensaio. O gasto real segue os tetos. Quando há mais de uma preferência, vale a primeira desta ordem: {data.order.join(', ')}.</p>
  <Operacao titulo="Nova política" op="create" principal><Form send={send} op="create" title="Salvar política" prepara={({first,second,scope,model,...f})=>({...f,choices:[first,second].filter(Boolean),rules:scope&&model?{[scope]:[model]}:{}})}>
    <Field label="Nome" name="name"/><Field label="Modo" name="mode" options={data.modes} value={data.modes[0]}/>
    <EscolhaDe label="Primeiro modelo" name="first" de="profiles"/><EscolhaDe label="Alternativa" name="second" optional de="profiles"/>
    <Field label="Só modelo deste Mac" name="local" options={['Não','Sim']} value="Não" ajuda="Com Sim, modelo de provedor externo fica de fora."/>
    <Field label="Onde vale a preferência" name="scope" optional options={data.order}/><EscolhaDe label="Modelo preferido" name="model" optional de="profiles"/>
    {[['budget','Orçamento em créditos'],['quota','Cota de pedidos'],['quality','Peso da qualidade'],['cost','Peso do custo'],['latency','Peso da rapidez'],['timeout','Tempo limite em segundos']].map(([name,label])=><Field key={name} {...{name,label}} type="number" min="0" value={name==='cost'?0:5}/>)}
  </Form></Operacao>
  <Colecao de="records" nome={['política','políticas']} titulo="Políticas" ordem="recentes" filtros={{mode:'Modo'}} vazio={['Sem políticas','Cadastre um perfil de modelo e crie a primeira política.']}>{x=>
   <Item key={x.id} titulo={x.name} selo={x.mode} linhas={[x.local==='Sim'?'Só modelo deste Mac':'Aceita modelo de provedor externo',`${x.spent} de ${x.budget} créditos usados`,'Modelos: '+(x.choices.map(c=>nomes[c]||c).join(', ')||'nenhum')]} rotulo="Simular e reservar" detalhe={()=><>
    {['simulate','reserve'].map(op=><Form key={op} op={op} send={send} title={op==='simulate'?'Simular':'Reservar'} extra={{id:x.id}} depois={a=>show({id:x.id,a})}>
     <Field label="Atividade" name="activity" ajuda="Código da demanda. Por exemplo: D01."/><Field label="Dados" name="data" options={['Restrita','Sintética']}/>
     <EscolhaDe label="Modelo da sessão" name="session" optional de="profiles"/><EscolhaDe label="Modelo do orquestrador" name="agent" optional de="profiles"/></Form>)}
    {Object.keys(x.holds).map(hold=><Form key={hold} op="settle" title="Reconciliar" send={send} extra={{hold,id:x.id}}><Field label="Como terminou a reserva" name="outcome" options={['Sucesso','Falha',{id:'Timeout',name:'Passou do tempo'}].map(o=>o.id?o:{id:o,name:o})}/></Form>)}
    <Form op="revoke" title="Revogar modelo" send={send} extra={{id:x.id}} confirm="Esta política para de usar o modelo escolhido."><Field label="Modelo" name="model" options={x.choices.map(id=>({id,name:nomes[id]||id}))}/></Form></>}>
    {r?.id===x.id&&<Resultado titulo="Escolha da política" r={legivel(r.a)} fechar={()=>show(null)}/>}</Item>}</Colecao>
 </section>
}
