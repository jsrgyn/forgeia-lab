import React,{useState} from 'react'
import {AreaTexto} from './componentes/base.jsx'
import {Field,Form} from './campos.jsx'
import {Campo,Dados,Detalhes} from './Pecas.jsx'
import {Ato,Colecao,Item,Operacao,Resultado} from './Colecao.jsx'
const AUTH={key:'entra com chave',oauth2:'entra com OAuth',service:'entra com conta de serviço'}
export default function Integrations({data,send}){
 const [modelo,troca]=useState(data.examples[0].name),[text,edit]=useState(JSON.stringify(data.examples[0],null,2)),[r,show]=useState(null)
 const ato=(op,alias,operation)=>({op,args:{alias,operation},depois:x=>show(Object.keys(x).length?{alias,x}:null)})
 return <section><h2>Central de integrações</h2>
   <p>Instala conexões prontas, testa e só depois publica cada leitura. Neste ambiente a autenticação e as respostas são locais.</p>
   <Operacao titulo="Instalar integração" op="install" principal sobre="A integração entra desligada. Depois teste cada operação e publique.">
    <Form op="install" send={send} title="Instalar desativada" limpa prepara={f=>({alias:f.alias,account:f.account,sector:f.sector,quota:+f.quota,manifest:JSON.parse(text),destination:data.destination})}>
     <Field name="modelo" label="Modelo pronto" options={data.examples.map(x=>({id:x.name,name:x.name+' · '+x.protocol}))} value={modelo} mudar={v=>{const x=data.examples.find(x=>x.name===v);if(x){troca(v);edit(JSON.stringify(x,null,2))}}}/>
     <Field name="alias" label="Alias da instância" pattern="[a-z][a-z0-9\-]{1,32}" ajuda="Letras minúsculas, números e hífen."/>
     <Field name="account" label="Conta lógica" ajuda="Um apelido para a conta. Nunca a senha."/>
     <Field name="sector" label="Setor autorizado" options={data.sectors}/>
     <Field name="quota" label="Cota por versão" type="number" min="1" max="1000" value="30" ajuda="Quantas chamadas esta integração pode fazer."/>
     <details><summary>Ajustar a definição técnica</summary><Campo rotulo="Definição sem credenciais" ajuda="Formato JSON. Já vem preenchida pelo modelo.">{l=><AreaTexto {...l} value={text} onChange={e=>edit(e.target.value)} rows="12"/>}</Campo><Detalhes titulo="Regras da definição" itens={{Esquema:data.schema}}/></details>
    </Form></Operacao>
   <Colecao de="records" chave="alias" nome={['integração','integrações']} titulo="Integrações instaladas" ordem="recentes" vazio={['Nenhuma integração instalada','Instale a primeira a partir de um modelo pronto.']}>{x=>
    <Item key={x.alias} titulo={x.alias} linhas={[`${x.definition.protocol} ${x.definition.version} · setor ${x.sector} · conta ${x.account}`,`${x.used} de ${x.quota} chamadas · ${AUTH[x.definition.auth]||x.definition.auth}`]} acoes={<>
      <Ato {...ato('rotate',x.alias)} confirma="A credencial é trocada e todas as operações voltam a exigir teste e publicação.">Rotacionar e suspender</Ato>
      <Ato {...ato('revoke',x.alias)} perigo confirma={`${x.alias} para de responder agora. Para voltar, instale de novo.`}>Revogar</Ato></>}>
     <Dados itens={Object.entries(x.operations).map(([key,op])=>[key,<><span>{op.state} · {op.health||'sem verificação atual'}</span>{op.read&&op.state!=='Revogada'&&<div className="acoes">
       <Ato {...ato('test',x.alias,key)}>Testar conexão</Ato><Ato {...ato('publish',x.alias,key)} disabled={op.state!=='Testada'}>Publicar leitura</Ato><Ato {...ato('call',x.alias,key)} disabled={op.state!=='Publicada'}>Consultar por alias</Ato></div>}</>])}/>
     {r?.alias===x.alias&&<Resultado titulo={'Resposta de '+x.alias} r={r.x} fechar={()=>show(null)}/>}
    </Item>}</Colecao>
 </section>
}
