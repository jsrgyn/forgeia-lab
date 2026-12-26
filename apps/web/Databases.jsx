import React,{useState} from 'react'
import {Field,Form,Marca} from './campos.jsx'
import {Dados} from './Pecas.jsx'
import {Ato,Colecao,Item,MarcasDe,Operacao,Resultado} from './Colecao.jsx'
const LEIGO={host:'Servidor',port:'Porta',database:'Banco',service:'Serviço',instance:'Instância',schema_name:'Esquema',tls:'Conexão protegida',certificate:'Certificado',reference:'Referência no cofre'}
const local=e=>['SQLite','PostgreSQL'].includes(e)
export default function Databases({data,send}){
 const [engine,select]=useState('SQLite'),[r,show]=useState(null)
 const t=data.templates[engine],mostra=alias=>r=>show({alias,r})
 const run=(op,alias)=>({op,args:{alias,values:{}},depois:mostra(alias)})
 return <section><h2>Bancos de dados</h2>
 <p>Setor {data.sector}. Só leitura: nenhuma tela ou agente consegue gravar nestes bancos.</p>
 <Operacao titulo="Registrar banco" op="register" principal sobre="Escolha o motor. O endereço já vem definido para este ambiente.">
  <Form op="register" send={send} title="Registrar perfil" prepara={(f,d)=>({...t,alias:f.alias,sector:data.sector,default:d.has('default'),agents:d.getAll('agent'),timeout:+f.timeout})}>
   <Field name="engine" label="Motor" options={Object.keys(data.templates)} value={engine} mudar={v=>v&&select(v)}/>
   <Field name="alias" label="Nome de uso" ajuda="Letras minúsculas, números e hífen. É como os agentes vão chamar este banco."/>
   <Field name="timeout" label="Prazo em segundos" type="number" min="1" max="3" value="2"/>
   <Marca name="default" label="Padrão do setor"/>
   <MarcasDe name="agent" label="Agentes que podem consultar" de="agents"/>
   <section><h3>{engine} · {local(engine)?'conexão local':'só o contrato, sem servidor'}</h3><Dados itens={[['Conector',data.drivers[engine][0]],['Licença',data.drivers[engine][2]],...Object.entries(LEIGO).filter(([k])=>k in t).map(([k,l])=>[l,t[k]]).map(([l,v])=>[l,v===true?'sim':v===false?'não':String(v)])]}/></section>
  </Form></Operacao>
 <Colecao de="records" nome={['banco','bancos']} titulo="Bancos registrados" ordem="recentes" fixos={{active:'True'}} filtros={{engine:'Motor'}} vazio={['Nenhum banco registrado','Registre o primeiro para os agentes consultarem dados.']}>{x=>
  <Item key={x.id} titulo={x.alias} selo={x.default?'Padrão do setor':'Ativo'} linhas={[x.engine+' · '+(local(x.engine)?'conexão local':'só o contrato')]} acoes={<>
    <Ato {...run('test',x.alias)}>Testar conexão</Ato>{local(x.engine)&&<Ato {...run('metadata',x.alias)}>Ver metadados</Ato>}
    <Ato op="revoke" args={{id:x.id}} perigo confirma={`${x.alias} deixa de atender telas e agentes.`} depois={()=>show(null)}>{'Revogar '+x.alias}</Ato></>}>
   {local(x.engine)&&<Operacao titulo="Consultar amostra" op="query"><Form op="query" send={send} title="Consultar amostra" nome={'Consultar amostra de '+x.alias} prepara={f=>({alias:x.alias,values:{after:+f.after,limit:+f.limit}})} depois={mostra(x.alias)}>
     <Field name="after" label="Depois do registro número" type="number" min="0" value="0"/><Field name="limit" label="Linhas" type="number" min="1" max="20" value="5"/></Form></Operacao>}
   {r?.alias===x.alias&&<Resultado titulo={'Resposta de '+x.alias} r={r.r} fechar={()=>show(null)}/>}
  </Item>}</Colecao>
 </section>
}
