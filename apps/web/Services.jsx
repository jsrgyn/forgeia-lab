import React,{useState} from 'react'
import {Botao,Caixa,Selecao} from './componentes/base.jsx'
import {Field,Form} from './campos.jsx'
import {Campo} from './Pecas.jsx'
import {Ato,Colecao,Item,Operacao} from './Colecao.jsx'
export default function Services({data,send}){
 const [provider,set]=useState('Trello'),[page,show]=useState(null),[query,search]=useState(''),[wiki,choose]=useState('manual')
 const browse=async offset=>show(await send('browse',{provider,offset,query,wiki}))
 const git=['GitHub','Forgejo'].includes(provider)
 return <section><h2>Serviços e Git</h2>
 <p>Consulta e sincroniza serviços de trabalho com as demandas. Neste ambiente as respostas são locais: nada é publicado e nada é cobrado.</p>
 <form className="decision" aria-label="Consultar serviço" onSubmit={e=>{e.preventDefault();browse(0)}}>
  <Campo rotulo="Serviço">{l=><Selecao {...l} name="provider" value={provider} onChange={e=>{set(e.target.value);show(null);search('')}}>{data.providers.map(k=><option key={k}>{k}</option>)}</Selecao>}</Campo>
  {provider==='Wiki'&&<Campo rotulo="Fonte">{l=><Selecao {...l} value={wiki} onChange={e=>{choose(e.target.value);show(null)}}><option value="manual">Manual</option><option value="operacao">Operação</option></Selecao>}</Campo>}
  <Campo rotulo="Busca">{l=><Caixa {...l} type="search" value={query} onChange={e=>search(e.target.value)}/>}</Campo>
  <Botao>Consultar</Botao></form>
 {page&&<section className="colecao" aria-label="Resposta do serviço"><h3>{provider} · {page.edition} {page.version}</h3>
  {!page.items.length&&<p>Nada encontrado.</p>}
  <div className="fichas">{page.items.map(x=><Item key={x.key} titulo={x.title} linhas={[`${x.title} · ${x.source} · ${provider.endsWith('Ads')?'Cliques ':''}${x.value}`]}
   acoes={data.canImport&&['Trello','GLPI'].includes(provider)&&<Ato op="sync" args={{provider,key:x.key}}>{'Sincronizar '+x.key}</Ato>}/>)}</div>
  {page.next!==null&&<Botao type="button" onClick={()=>browse(page.next)}>Próxima página</Botao>}</section>}
 {git&&<Operacao titulo="Propor alteração de código" op="link" sobre="Liga uma demanda ao código testado e cria o pedido de revisão local.">
  <Form op="link" send={send} title="Propor PR local" prepara={f=>({...f,provider,branch:'tarefa/'+f.code})}>
   <Field name="code" label="Demanda" placeholder="D01"/><Field name="sha" label="Identificador do código testado (SHA)" ajuda="Copie do resultado do ensaio."/></Form></Operacao>}
 <Colecao key={provider} de="records" nome={['vínculo','vínculos']} titulo={'Demandas ligadas a '+provider} ordem="recentes" fixos={{provider}} vazio={['Nenhuma demanda ligada a este serviço',git?'Proponha uma alteração de código para criar a ligação.':'Consulte o serviço e sincronize um item.']}>{x=>
  <Item key={x.id} titulo={x.code+(x.external?' · '+x.external:'')} selo={x.status} linhas={[x.comment&&'Retorno registrado localmente']} tecnico={{SHA:x.sha,Caminho:x.comment?.path}} acoes={x.external&&<>
   <Ato op="sync" args={{provider,key:x.external,revision:2}}>Buscar revisão 2</Ato>{!x.comment&&<Ato op="comment" args={{provider,key:x.external}}>Registrar retorno</Ato>}
   {x.status==='Conflito'&&['local','externo'].map(choice=><Ato key={choice} op="resolve" args={{provider,key:x.external,choice}} confirma={`Vale a versão ${choice==='local'?'desta fábrica':'do serviço externo'}. A outra é descartada.`}>{'Manter '+choice}</Ato>)}</>}/>}</Colecao>
 </section>
}
