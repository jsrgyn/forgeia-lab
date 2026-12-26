import React,{useState} from 'react'
import {Field,Form} from './campos.jsx'
import {Detalhes} from './Pecas.jsx'
import {Ato,Colecao,Consulta,EscolhaDe,Item,Operacao,Resultado} from './Colecao.jsx'
export default function CentralMCP({data,send}){
  const [out,mostra]=useState(null),[pending,espera]=useState(null)
  if(!data.enabled)return <section><h2>Central MCP</h2><p>Disponível apenas na simulação.</p></section>
  // A execução tem duas voltas: a primeira devolve a prévia e um código; a segunda só vale com esse código.
  const recebe=(id,args)=>r=>{if(r.confirm){espera({id,args:{...args,confirm:r.confirm}});mostra({id,titulo:'Prévia: nada foi executado',r:r.preview})}else{espera(null);mostra(r.kind==='server'?null:{id,titulo:r.untrusted?'Resposta da ferramenta':'Rascunho criado: '+r.name,r:r.untrusted||{}})}}
  return <section>
    <h2>Central MCP</h2>
    <p>Liga ferramentas de outros programas aos agentes pelo protocolo MCP. Só servidores locais. O que eles respondem é tratado como dado, nunca como ordem.</p>
    <Operacao titulo="Cadastrar servidor" op="create" principal><Form op="create" send={(op,{mode,...f})=>send(mode,{mode,...f})} title="Criar rascunho" limpa prepara={f=>({vault:'',...f})}>
      <Field name="mode" label="Origem" options={[{id:'create',name:'Servidor de teste'},{id:'build',name:'Gerar um servidor que conta caracteres'}]} value="create"/><Field name="name" label="Nome do servidor" pattern="[a-z][a-z0-9\-]{1,20}" ajuda="Letras minúsculas, números e hífen."/>
      <Field name="transport" label="Transporte" options={[{id:'stdio',name:'Processo isolado (stdio)'},{id:'http',name:'Rede local (HTTP)'}]} value="stdio"/><EscolhaDe name="vault" label="Referência da Central de APIs" de="vault" optional vazio="Sem referência" ajuda="Necessária só para HTTP."/></Form></Operacao>
    <Colecao de="servers" nome={['servidor','servidores']} titulo="Servidores" ordem="recentes" filtros={{status:'Situação'}} vazio={['Nenhum servidor','Cadastre um servidor de teste para começar.']}>{s=>{const a=(op,args={})=>({op,args:{id:s.id,...args},depois:recebe(s.id,args)}),ferramentas=data.tools.filter(t=>t.mcp.server===s.id&&t.status==='Ativo')
      return <Item key={s.id} titulo={s.name+' · '+s.status} selo={s.status} linhas={[`${s.transport==='http'?'Rede local':'Processo isolado'} · ${s.protocol||'aguardando conexão'} · permissões: ${s.scopes.join(', ')||'nenhuma'}`,s.status==='Ativo'&&`Recursos: ${s.resources.join(', ')||'nenhum'} · Pedidos prontos: ${s.prompts.join(', ')||'nenhum'}`]} acoes={<>
        {s.status==='Rascunho'&&<Ato {...a('review')} principal>Revisar, testar e conectar</Ato>}{s.status==='Ativo'&&<Ato {...a('discover')}>Redescobrir ferramentas</Ato>}
        {s.status!=='Revogado'&&<Ato {...a('revoke')} perigo confirma="O servidor é desligado de vez e as ferramentas dele param. Não dá para reativar.">Revogar servidor</Ato>}</>} tecnico={{Público:s.audience,'Manifesto do Builder':s.manifest}}>
        {out?.id===s.id&&<Resultado titulo={out.titulo} r={out.r} fechar={()=>{mostra(null);espera(null)}}>{pending?.id===s.id&&<Ato {...a('call',pending.args)} principal>Confirmar execução</Ato>}</Resultado>}
        {s.status==='Ativo'&&<><Consulta titulo={`Ferramentas (${Object.keys(s.tools).length})`}>{Object.entries(s.tools).map(([name,t])=><section key={name}><h5>{name} · leitura</h5><p>{t.description}</p><Ato {...a('generate',{name})}>{'Gerar rascunho de '+name}</Ato><Detalhes itens={{'Dados de entrada':t.input_schema,'SHA-256':s.hashes[name]}}/></section>)}<p>Depois de gerar o rascunho, aprove a ferramenta e atribua o kit em Personas e kits.</p></Consulta>
          <Operacao titulo="Usar uma ferramenta" op="call" sobre="Primeiro você vê a prévia. A ferramenta só roda depois de confirmar."><Form op="call" send={send} title="Conferir prévia" extra={{id:s.id}} prepara={f=>({agent:f.agent,tool:f.tool,input:{texto:f.texto}})} fazer={async x=>{const r=await send('call',x),{id,...args}=x;if(r)recebe(id,args)(r);return r}}>
            <EscolhaDe name="agent" label="Agente" de="agents"/><Field name="tool" label="Ferramenta MCP" options={ferramentas}/><Field name="texto" label="Texto" maxLength={512}/></Form></Operacao>
          <Operacao titulo="Simular mudança de descrição" op="change" sobre="Prova que uma ferramenta alterada por fora é bloqueada."><Form op="change" send={send} title="Alterar definição local" extra={{id:s.id}}><Field name="description" label="Descrição nova"/></Form></Operacao></>}</Item>}}</Colecao>
  </section>
}
