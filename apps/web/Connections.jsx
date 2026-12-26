import React,{useState} from 'react'
import {Field,Form} from './campos.jsx'
import {Ato,Colecao,Item,Operacao} from './Colecao.jsx'
export default function Connections({data,send,trial}){
 const [provider,pick]=useState(data.providers[0]),pessoal=data.personal.includes(provider)
 return <section>
  <h2>IA · Conexões · {data.scope}</h2>
  <p>{trial?'Somente simulação: nenhum provedor é chamado e nada é cobrado. Cadastrar uma conexão não autoriza tarefas.':`Quem responde agora: ${data.engine.name}. Cadastrar uma conexão não chama o provedor: a chamada real exige autorização e controle de saída de rede.`}</p>
  <Operacao titulo="Cadastrar conexão" op="create" principal>
   <Form op="create" title="Configurar" send={send}>
    <Field name="provider" label="Provedor" options={[...data.providers,...data.personal]} value={provider} mudar={v=>v&&pick(v)} ajuda={pessoal?'Entre pelo aplicativo oficial, com seu próprio login. Aqui fica só um apelido: nunca envie senha, token ou arquivo.':'A credencial fica no cofre local. Aqui aparece só a referência.'}/>
    <Field name="account" label="Apelido" value="conta-lab"/>
    <Field name="model" label={trial?'Modelo simulado':'Modelo'} value={trial?'modelo-lab':''} ajuda="O nome do modelo como o provedor escreve."/>
    <Field name="region" label="Região" value="local"/><Field name="quota" label="Cota de testes" type="number" min="1" value="10"/><Field name="expires" label="Válida até" type="date"/>
   </Form></Operacao>
  <Colecao de="records" nome={['conexão','conexões']} titulo="Conexões" ordem="recentes" filtros={{provider:'Provedor',status:'Situação'}} vazio={['Sem conexões','Cadastre a primeira para os modelos terem de onde responder.']}>{r=>
   <Item key={r.id} titulo={`${r.provider} · ${r.account}`} selo={r.status} linhas={[`${r.provider} · ${r.account} · ${r.status} · ${r.real}`,`${r.product} · modelo ${r.model} · ${r.used} de ${r.quota} testes · vale até ${r.expires}`]} tecnico={{Referência:r.ref,Execução:r.runtime,Escopo:r.scope,Região:r.region,'Último teste':r.last}} acoes={<>
     {r.ref&&<Ato op="rotate" args={{id:r.id}} confirma="A credencial guardada é trocada e a conexão precisa de novo teste.">Rotacionar</Ato>}
     {r.status!=='Revogado'&&<Ato op="revoke" args={{id:r.id}} perigo confirma={`${r.provider} · ${r.account} deixa de responder para esta fábrica.`}>Revogar</Ato>}</>}>
    {r.ref&&trial&&<Operacao titulo="Testar simulação" op="test"><Form op="test" title="Testar simulação" send={send} extra={{id:r.id}}><Field name="case" label="Resposta simulada" options={[{id:'200',name:'Funciona'},{id:'401',name:'Credencial inválida'},{id:'403',name:'Sem permissão'},{id:'429',name:'Limite atingido'},{id:'timeout',name:'Demora demais'}]} value="200"/></Form></Operacao>}
   </Item>}</Colecao>
 </section>
}
