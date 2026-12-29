import React,{useState} from 'react'
import {Selecao} from './componentes/base.jsx'
import {quem} from './nomes.js'
import {Field,Form,Marcas} from './campos.jsx'
import {Campo} from './Pecas.jsx'
import {Ato,Colecao,Consulta,Item,Operacao,Resultado} from './Colecao.jsx'
const STEPS=['Cadastrada','Conectada','Testada','Ativa']
export default function Google({data,send,trial}){
  const [out,show]=useState(),[agent,setAgent]=useState(''),agentes=Object.entries(data.agents).map(([id,name])=>({id,name}))
  const retorno=f=>{let q;try{q=new URL(f.back).searchParams}catch{throw Error('Cole o endereço completo, começando por http.')}
    if(q.get('error')||!q.get('code'))throw Error(q.get('error')?'Consentimento recusado: '+q.get('error').slice(0,60):'O endereço não contém o código de autorização.')
    return {back:undefined,code:q.get('code'),state:q.get('state')||''}}
  return <section>
   <h2>Google Drive e Workspace</h2>
   <p>Deixa os agentes usarem arquivos do Google, só nas pastas e operações que você liberar. As credenciais ficam cifradas no servidor e nunca aparecem na tela. {trial?'Nesta simulação, use o servidor simulado.':'Sem uma conta autorizada, a conexão real ainda não foi testada.'}</p>
   <Operacao titulo="Nova conexão" op="register" principal><Form op="register" send={send} title="Cadastrar" prepara={(f,d)=>({gcp_project:'',...f,operations:d.getAll('operations'),shared_drives:[],delegation:false})}>
    <Field name="name" label="Nome" value="Drive do laboratório"/><Field name="alias" label="Alias" pattern="[a-z][a-z0-9\-]{2,30}" ajuda="Letras minúsculas, números e hífen."/><Field name="gcp_project" label="Projeto Google Cloud" placeholder="projeto-ficticio" optional/>
    <Field name="auth" label="Autenticação" options={['OAuth de usuário','Conta de serviço']} value="OAuth de usuário"/><Field name="client_id" label="Client ID OAuth" placeholder="000000-laboratorio.apps.googleusercontent.com" ajuda="Copie do cadastro do aplicativo no Google."/>
    <Field name="client_secret_ref" label="Referência do segredo no cofre" placeholder="cofre/google" ajuda="Só o nome. Nunca cole o segredo."/><Field name="redirect_uri" label="URI de retorno (HTTPS)" ajuda="Para onde o Google volta depois do consentimento."/><Field name="root" label="ID da pasta raiz" ajuda="Os agentes só enxergam esta pasta e o que está dentro dela."/>
    {trial&&<Field name="endpoint" label="Servidor simulado" placeholder="http://127.0.0.1:porta" optional/>}
    <Marcas name="operations" label="Operações permitidas" options={Object.entries(data.operations).map(([id,v])=>({id,name:`${id} · ${v.risk}${v.authorization?' · exige autorização específica':''}`}))}/></Form></Operacao>
   <Colecao de="connections" nome={['conexão','conexões']} titulo="Conexões" ordem="recentes" filtros={{status:'Situação'}} vazio={['Nenhuma conexão','Cadastre a primeira para liberar uma pasta aos agentes.']}>{c=>{const x={connection:c.id},fora=['Cadastrada','Desconectada'].includes(c.status)
    return <Item key={c.id} nome={'Conexão '+c.alias} titulo={`${c.name} · ${c.alias} · ${c.status}`} selo={c.status} linhas={[`Serviços: ${c.apis.join(', ')||'nenhum'}`,`Permissões pedidas: ${c.scopes.map(s=>s.split('/').pop()).join(', ')}${c.missing?.length?' · faltam '+c.missing.join(', '):''}`,c.capabilities&&'Verificado: '+Object.entries(c.capabilities).map(([k,v])=>k+(v?' funciona':' não funciona')).join(', ')]} acoes={<>
      {fora&&<Ato op="authorize" args={x} principal depois={r=>show({...r,id:c.id})}>Conectar (consentimento)</Ato>}
      {STEPS.slice(1).includes(c.status)&&<Ato op="test" args={x} depois={r=>show({...r,id:c.id})}>Testar sem alterar</Ato>}{c.status==='Testada'&&<Ato op="activate" args={x} principal>Ativar</Ato>}
      {c.status!=='Revogada'&&<><Ato op="disconnect" args={x} confirma="A credencial guardada é apagada. Para voltar, faça o consentimento de novo.">Desconectar</Ato><Ato op="revoke" args={x} perigo confirma="A conexão e as atribuições dela deixam de valer de vez.">Revogar</Ato></>}</>}>
     <ol className="trilha-etapas" aria-label="Etapas">{STEPS.map(s=><li key={s} aria-current={s===c.status?'step':undefined}>{s}</li>)}</ol>
     {out?.id===c.id&&out.url&&<p>Abra o consentimento: <a href={out.url} target="_blank" rel="noreferrer">{new URL(out.url).host}</a></p>}
     {out?.id===c.id&&out.capabilities&&<Resultado titulo="Teste da conexão" r={{situacao:out.ok?'aprovado':'pendente',pasta:out.root,alteracoes:out.changes}} fechar={()=>show()}/>}
     {fora&&<Form op="callback" send={send} title="Concluir conexão" nome={'Concluir retorno '+c.alias} extra={x} prepara={retorno} limpa depois={()=>show()}><Field name="back" label="Endereço de retorno após o consentimento" placeholder={c.redirect_uri+'?code=…'} ajuda="Copie o endereço inteiro da página que o Google abriu no fim."/></Form>}
     <Operacao titulo="Quem pode usar esta conexão">
      <Campo rotulo="Acesso efetivo do agente">{l=><Selecao {...l} value={agent} onChange={async e=>{setAgent(e.target.value);const r=e.target.value&&await send('effective',{...x,agent:e.target.value});show(r&&{...r,id:c.id})}}><option value="">Escolha</option>{agentes.map(a=><option key={a.id} value={a.id}>{a.name}</option>)}</Selecao>}</Campo>
      {out?.id===c.id&&out.allowed&&<p role="status">{out.mode} · {out.allowed.join(', ')||'nenhuma operação'} · origem {out.origins.join(', ')||'—'} {out.reason}</p>}
      <Form op="assign" send={send} title="Atribuir" nome={'Atribuir '+c.alias} extra={x} prepara={(f,d)=>({target:f.target,value:f.value,mode:f.mode,persona:f.persona||'',actions:d.getAll('actions'),folders:f.folders?f.folders.split(',').map(y=>y.trim()):[],formats:[],skills:f.persona?[f.persona]:[]})}>
       <Field name="target" label="Vale para" options={data.targets} value={data.targets[0]}/><Field name="value" label="Qual" list={'ag-'+c.id} ajuda="O agente ou o nome do setor, processo, atividade ou sessão."/><datalist id={'ag-'+c.id}>{agentes.map(a=><option key={a.id} value={a.id}>{a.name}</option>)}</datalist>
       <Field name="mode" label="Modo" options={data.modes} value={data.modes[0]}/><Field name="persona" label="Persona" options={data.personas.map(p=>({id:p.name,name:p.name}))} optional vazio="Nenhuma"/><Field name="folders" label="Pastas" optional ajuda="IDs separados por vírgula. Vazio usa a pasta raiz."/><Marcas name="actions" label="Ações" options={c.operations}/></Form>
      <ul>{data.assignments.filter(y=>y.connection===c.id&&y.active).map(y=><li key={y.id}>{y.target} {data.agents[y.value]||quem(y.value)} · {y.mode} · {y.persona||'sem persona'} · {y.actions.join(', ')} <Ato op="unassign" args={{...x,assignment:y.id}} confirma="O acesso dado por esta atribuição termina agora.">Remover</Ato></li>)}</ul></Operacao></Item>}}</Colecao>
   <Consulta titulo="Personas sugeridas">{data.personas.map(p=><p key={p.alias}>{p.name} · {p.operations.join(', ')}</p>)}<p>Edite em Personas e especialidades, na aba Personalidades. Uma persona nunca dá acesso sozinha.</p></Consulta>
  </section>
}
