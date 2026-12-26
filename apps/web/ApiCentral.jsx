import React,{useState} from 'react'
import {Field,Form,Marca,Marcas} from './campos.jsx'
import {Ato,Colecao,Consulta,EscolhaDe,Item,Operacao,Resultado,abreRegistro} from './Colecao.jsx'
const NUMEROS={timeout:['Tempo limite em segundos',5],rate:['Chamadas por minuto',30],retries:['Tentativas adicionais',2],backoff:['Espera entre tentativas, em segundos',0.2],cache:['Guardar resposta por, em segundos',0],max_pages:['Máximo de páginas',3]}
const AUTH={nenhuma:'Sem autenticação',chave:'Chave de API',bearer:'Token no cabeçalho',basic:'Usuário e senha','oauth2-cliente':'OAuth 2.0 entre sistemas','oauth2-pkce':'OAuth 2.0 com consentimento',mtls:'Certificado (indisponível)'}
const configura=(f,d)=>({...f,headers:JSON.parse(f.headers||'{}'),vault:f.vault||'',mock:true,base_url:'http://mock',private:!!f.private,scopes:d.getAll('scopes'),idempotency:!!f.idempotency,pagination:{type:f.pagination},...Object.fromEntries(Object.keys(NUMEROS).map(k=>[k,+f[k]]))})
const Campos=({c,data})=><>
  <Field name="name" label="Nome da conexão" value={c?.name} pattern="[a-z][a-z0-9\-]{1,39}" ajuda="Letras minúsculas, números e hífen."/><Field name="type" label="Tipo" options={data.kinds} value={c?.type||data.kinds[0]}/>
  <Field name="auth" label="Autenticação" options={data.auth.filter(k=>k!=='mtls'||c?.auth===k).map(id=>({id,name:AUTH[id]||id}))} value={c?.auth||data.auth[0]}/>
  <EscolhaDe name="vault" label="Referência" de="vault" filtro={v=>v.status==='Ativa'} value={c?.vault} optional vazio="Sem referência" ajuda="O nome da credencial guardada no cofre. Nunca escreva a senha aqui."/>
  <Marca name="private" label="Autorizar rede local" value={c?.private} obrigatorio ajuda="Só a loja fictícia local (http://mock) pode ser chamada."/><Field name="private_reason" label="Motivo do acesso local" value={c?.private_reason}/>
  <Marcas name="scopes" label="O que a conexão pode fazer" options={[{id:'read',name:'Leitura'},{id:'write',name:'Escrita'}]} value={c?.scopes||['read']}/>
  <details><summary>Limites e detalhes de chamada</summary>
   {Object.entries(NUMEROS).map(([k,[label,v]])=><Field key={k} name={k} label={label} type="number" min="0" step={k==='backoff'?0.1:1} value={c?.[k]??v}/>)}
   <Field name="pagination" label="Paginação" options={[{id:'nenhuma',name:'Nenhuma'},{id:'cursor',name:'Por cursor'}]} value={c?.pagination.type||'nenhuma'}/><Marca name="idempotency" label="Não repetir a mesma escrita" value={c?.idempotency??true} ajuda="Se a chamada for reenviada, o efeito acontece uma vez só."/>
   <Field name="headers" label="Cabeçalhos públicos (JSON)" type="longo" optional value={JSON.stringify(c?.headers||{})}/></details></>
export default function ApiCentral({data,send,selectedAgent}){
  const [out,show]=useState(null),[pending,espera]=useState(null)
  const recebe=(id,args,titulo)=>r=>{espera(r.confirm?{id,args:{...args,confirm:r.confirm}}:null);show(r.operations&&r.id?null:{id,titulo:r.confirm?'Prévia da escrita: nada foi enviado':r.problem?'O destino recusou':titulo,r:r.confirm?r.preview:r})}
  const liga=<Ato op="flag" args={{enabled:!data.enabled}} confirma={data.enabled?'Os agentes deixam de usar todas as conexões até você ativar de novo.':undefined}>{(data.enabled?'Desativar':'Ativar')+' central'}</Ato>
  return <section>
    <h2>Central de APIs</h2>
    <p>Liga serviços de fora aos agentes: conecte, importe as operações e gere ferramentas para aprovar. Neste ambiente, só a loja fictícia local aceita chamadas. Use dados inventados.</p>
    {!data.enabled?<><p>A central está desativada.</p>{liga}</>:<>
    <Operacao titulo="Nova conexão" op="create" principal><Form op="create" send={send} title="Criar conexão" prepara={configura} depois={r=>abreRegistro(r.id)}><Campos data={data}/></Form></Operacao>
    <Colecao de="connections" nome={['conexão','conexões']} titulo="Conexões" ordem="recentes" aberto={selectedAgent} filtros={{status:'Situação',type:'Tipo'}} vazio={['Nenhuma conexão','Crie a primeira para importar as operações da loja fictícia.']}>{c=>{const id=c.id,a=(op,args={},titulo)=>({op,args:{id,...args},depois:recebe(id,args,titulo)}),f=(op,title)=>({op,title,send,extra:{id}})
      const ferramentas=data.tools.filter(t=>t.api.connection===id).map(t=>({id:t.id,name:`${t.name} · ${t.risk} · ${t.status}`})),ops=Object.entries(c.operations)
      return <Item key={id} id={id} titulo={`${c.name} · versão ${c.version}`} selo={c.status} linhas={[`${c.type} · ${ops.length} operação(ões) importada(s)`]} rotulo="Abrir conexão" detalhe={()=><>
        {c.status!=='Revogada'&&<><div className="acoes"><Ato {...a('test',{},'Teste da conexão')}>Testar conexão</Ato>{c.status==='Rascunho'&&<Ato {...a('activate')} principal>Ativar como revisor</Ato>}</div>
        {out?.id===id&&<Resultado titulo={out.titulo} r={out.r} fechar={()=>{show(null);espera(null)}}>{pending?.id===id&&c.status==='Ativa'&&<Ato {...a('call',pending.args,'Resposta')} principal>Confirmar escrita</Ato>}</Resultado>}
        <Operacao titulo="Importar operações" op="import"><Form {...f('import','Importar contrato')} prepara={x=>({doc:undefined,...(x.doc?.trim()?{document:JSON.parse(x.doc)}:{})})} depois={recebe(id,{},'Contrato importado')}><Field name="doc" label="Contrato ou coleção (JSON)" type="longo" optional ajuda="Deixe vazio para importar o contrato da loja fictícia."/></Form></Operacao>
        {ops.length>0&&<Operacao titulo={'Operações de '+c.contract.title} op="generate" sobre="Marque o que vira ferramenta. Depois aprove e atribua em Personas e kits."><Form {...f('generate','Gerar ferramentas em rascunho')} prepara={(x,d)=>({op:undefined,operations:d.getAll('op')})} depois={recebe(id,{},'Rascunhos criados')}><Marcas name="op" label="Operações" options={ops.map(([k,o])=>({id:k,name:`${o.method} ${o.path} · ${k}`}))}/></Form></Operacao>}
        {c.status==='Ativa'&&<Operacao titulo="Usar uma ferramenta" op="call" sobre="Leitura roda na hora. Escrita mostra a prévia e espera você confirmar."><Form {...f('call','Executar leitura ou pré-visualizar escrita')} prepara={x=>({agent:x.agent,tool:x.tool,input:JSON.parse(x.input||'{}')})} fazer={async({id:_,...x})=>{const r=await send('call',{id,...x});if(r)recebe(id,x,'Resposta')(r);return r}}>
          <EscolhaDe name="agent" label="Agente" de="agents"/><Field name="tool" label="Ferramenta" options={ferramentas}/><Field name="input" label="Dados de entrada (JSON)" type="longo" value="{}"/></Form></Operacao>}
        <Operacao titulo="Editar conexão" op="edit" sobre="Salvar cria uma versão nova."><Form {...f('edit','Salvar nova versão')} prepara={(x,d)=>({...Object.fromEntries(Object.keys(x).map(k=>[k,undefined])),data:configura(x,d)})}><Campos {...{c,data}}/></Form></Operacao>
        <Operacao titulo="Suspender, retomar ou revogar" op="revoke"><Form {...f('revoke','Aplicar ação')} send={(_,{action,...x})=>send(action,x)} confirm="A mudança vale agora para todos os agentes que usam esta conexão."><Field name="action" label="Ação" options={[c.status==='Ativa'&&{id:'suspend',name:'Suspender'},c.status==='Suspensa'&&{id:'resume',name:'Retomar'},{id:'revoke',name:'Revogar de vez'}].filter(Boolean)}/><Field name="reason" label="Motivo da ação"/></Form></Operacao></>}
        <Consulta titulo="Versões anteriores">{data.history[id]?.map(v=><p key={v.seq}>Versão {v.version} · {v.status} · {v.actor} · {v.reason}</p>)}</Consulta></>}/>}}</Colecao>
    <h3>Referências do cofre</h3>
    <Operacao titulo="Criar referência" op="vault_add" sobre="É só o nome. A credencial fica guardada fora do portal."><Form op="vault_add" send={send} title="Criar referência" limpa><Field name="name" label="Nome da referência"/></Form></Operacao>
    <Colecao de="vault" nome={['referência','referências']} ordem="recentes" vazio={['Nenhuma referência','Crie uma para conexões que pedem credencial.']}>{v=>
      <Item key={v.id} titulo={v.name} selo={v.status} acoes={v.status==='Ativa'&&<Ato op="vault_revoke" args={{id:v.id}} perigo confirma="As conexões que usam esta referência param de funcionar.">{'Revogar referência '+v.name}</Ato>}/>}</Colecao>
    <Consulta titulo="Manutenção"><p>Liga ou desliga todas as conexões desta fábrica de uma vez.</p>{liga}</Consulta></>}
  </section>
}
