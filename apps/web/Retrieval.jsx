import React,{useState} from 'react'
import {quem} from './nomes.js'
import {Antes} from './Dependencias.jsx'
import {Field,Form,Marca} from './campos.jsx'
import {Dados} from './Pecas.jsx'
import {Ato,Colecao,EscolhaDe,Item,Operacao,abreRegistro,dataHora} from './Colecao.jsx'
const NUMEROS={size:['Tamanho do trecho',450,'Em caracteres. Cada documento é dividido em trechos.'],overlap:['Sobreposição',40,'Quanto um trecho repete do anterior.'],limit:['Resultados',5],minimum:['Relevância mínima',0.18,'De 0 a 1. Abaixo disso, o trecho é descartado.'],context:['Contexto em caracteres',2000],retention:['Retenção em dias',30]}
const BUSCA={Textual:'pelas palavras',Vetorial:'pelo significado','Híbrida':'pelas palavras e pelo significado'},modos=l=>l.map(id=>({id,name:BUSCA[id]?`${id}: ${BUSCA[id]}`:id}))
const base64=async f=>{let t='';for(const b of new Uint8Array(await f.arrayBuffer()))t+=String.fromCharCode(b);return btoa(t)}
async function fonte({file:_,...a},d){
 const x=d.get('file')
 if(x?.size){if(x.size>200000)throw Error('O arquivo passa do limite de 200 KB.');a.body=['pdf','docx'].includes(a.format)?await base64(x):await x.text()}
 if(!a.body)throw Error('Escolha um arquivo ou cole o texto.')
 return {...a,file:undefined,rights:!!a.rights}
}
export default function Retrieval({data,send,trial,session,selectedAgent}){
 const [answer,show]=useState()
 return <section>
 <h2>Conhecimento · RAG</h2>
 <p>Guarda documentos para os agentes consultarem. A busca acha o trecho certo e o agente responde com base nele. Tudo fica neste ambiente.</p>
 <Operacao titulo="Assistente de configuração" op="wizard" principal>
 <Antes {...{session}} cadastro="base" titulo="Assistente de configuração">{()=><Form op="wizard" send={send} title={trial?'Criar e testar base':'Criar base'} prepara={a=>({description:'',...a,dimension:+a.dimension,...Object.fromEntries(Object.keys(NUMEROS).map(k=>[k,+a[k]])),default:!!a.default,rerank:!!a.rerank})} depois={r=>{show(null);abreRegistro(r.alias)}}>
  <Field name="name" label="Nome" value="Manual da horta"/><Field name="alias" label="Alias único" pattern="[a-z][a-z0-9\-]{2,39}" placeholder="horta-local" ajuda="Letras minúsculas, números e hífen."/><Field name="description" label="Descrição" optional/>
  <EscolhaDe name="agent" label="Agente autorizado" de="agents" ajuda={'Só ele, quem responde por ele e quem cuida da base podem consultar. '+(trial?'O assistente testa uma fonte de exemplo antes de ativar.':'A base fica ativa depois que você indexar a primeira fonte.')}/><Field name="scope" label="Escopo" options={data.scopes} value="Agente"/><Field name="collection" label="Coleção" value="Manuais"/><Field name="mode" label="Busca padrão" options={modos(data.modes)} value="Híbrida"/>
  <Marca name="rerank" label="Priorizar frase exata" value/><Marca name="default" label="Padrão do agente"/>
  <details><summary>Ajustes da busca</summary><Field name="dimension" label="Dimensão" options={['128','256','512']} value="256" ajuda="Tamanho da representação numérica do texto. Maior é mais preciso e mais lento."/>{Object.entries(NUMEROS).map(([k,[label,v,ajuda]])=><Field key={k} name={k} label={label} type="number" step={k==='minimum'?0.01:1} value={v} ajuda={ajuda}/>)}</details></Form>}</Antes></Operacao>
 <Colecao de="configs" chave="alias" nome={['base','bases']} titulo="Bases" ordem="recentes" aberto={selectedAgent} filtros={{active:'Ativa',scope:'Escopo'}} vazio={['Nenhuma base','Use o assistente para criar a primeira.']}>{s=>{const x=(op,args={})=>({op,args:{alias:s.alias,...args},depois:()=>show(null)}),f=(op,title)=>({op,title,send,extra:{alias:s.alias}})
 return <Item key={s.alias} id={s.alias} titulo={s.name} selo={s.active?'Ativa':'Inativa'} linhas={[s.alias,`${s.scope} · ${data.agents[s.agent]||quem(s.agent)||'agente de outra pessoa'} · ${s.collection} · responsável ${s.owner}`,`${s.count} documentos em ${s.fragments} trechos · ${s.updated?'indexado em '+dataHora(s.updated):'sem índice'}`]} rotulo="Abrir base" tecnico={{Base:s.id}} detalhe={()=><>
  {s.description&&<p>{s.description}</p>}<p role="status">Indexação · {s.job.status} {s.job.error}</p>
  <div className="acoes"><button type="button" onClick={()=>send()}>Atualizar indexação</button><Ato {...x('reindex')}>Reindexar</Ato>{s.rollback&&<Ato {...x('rollback')} confirma="As buscas voltam a usar o índice de antes.">Retornar ao índice anterior</Ato>}{trial&&<Ato {...x('provider')}>{s.online?'Simular indisponibilidade':'Restabelecer provedor'}</Ato>}{s.active&&<Ato {...x('disable')} perigo confirma="Os agentes deixam de consultar esta base. Os documentos continuam guardados.">Desativar base</Ato>}</div>
  <h5>Buscar nesta base</h5>
  <Form {...f('search','Buscar trechos')} prepara={a=>({category:'',section:'',...a,related:!!a.related})} depois={r=>show({alias:s.alias,...r})}>
   <Field name="question" label="Pergunta" value="Qual o prazo de revisão das mudas?"/><EscolhaDe name="agent" label="Agente da consulta" de="agents" value={s.agent}/><Field name="collection" label="Coleção da consulta" options={[s.collection]} value={s.collection}/><Field name="mode" label="Estratégia" options={modos(data.modes)} value={s.mode}/>
   <Field name="category" label="Categoria" options={data.categories} optional vazio="Todas"/><Field name="section" label="Seção" optional/><Marca name="related" label="Incluir trechos da mesma seção"/></Form>
  {!s.active&&<p>A base precisa estar ativa para responder.</p>}
  {answer?.alias===s.alias&&answer.hits&&<section className="resultado" aria-label="Trechos encontrados"><h5>{answer.hits.length} trecho(s)</h5><p>{answer.ms} ms · {answer.characters} de {s.context} caracteres {answer.gap&&'· '+answer.gap}</p>{answer.hits.map(h=><div key={h.source+h.part}><strong>{h.source} · v{h.version} · {h.section} · nota {h.score}</strong><p>{h.text}</p></div>)}
   <p>Este resultado ajudou?</p><Ato op="rate" args={{alias:s.alias,agent:s.agent,useful:true}}>Útil</Ato><Ato op="rate" args={{alias:s.alias,agent:s.agent,useful:false}}>Insuficiente</Ato></section>}
  <Operacao titulo="Indexar fonte" op="ingest" sobre="Envie só material autorizado. O mesmo título cria outra versão."><Form {...f('ingest','Indexar fonte')} prepara={fonte} limpa>
   <Field name="title" label="Título da fonte"/><Field name="category" label="Categoria da fonte" options={data.categories} value="Manuais"/><Field name="format" label="Formato" options={data.formats} value="md"/><Field name="license" label="Licença" options={['Própria','CC0']} value="Própria"/>
   <Field name="file" label="Arquivo local" type="file" optional/><Field name="body" label="Ou cole o texto" type="longo" optional/><Marca name="rights" label="Tenho autorização para indexar este material" obrigatorio/></Form></Operacao>
  <h5>Fontes</h5>{s.docs.length?<ul>{s.docs.map(d=><li key={d.title}><strong>{d.title}</strong> · versão {d.version} · {d.category} · {d.language} · {d.license} <Ato {...x('remove',{title:d.title})} perigo confirma="Os agentes deixam de achar esta fonte.">{'Revogar fonte '+d.title}</Ato></li>)}</ul>:<p>Nenhuma fonte indexada.</p>}
  <Operacao titulo="Ajustes técnicos" op="dimension"><Dados itens={[['Provedor',`${s.provider} · ${s.model}`],['Situação',s.online?'Disponível':'Indisponível'],['Dimensão',s.dimension],['Privacidade',s.privacy],['Tamanho',s.bytes+' bytes'],['Retenção',s.retention+' dias']]}/><Form {...f('dimension','Trocar e reindexar')} prepara={a=>({dimension:+a.dimension})}><Field name="dimension" label="Nova dimensão" options={['128','256','512'].filter(n=>+n!==s.dimension)}/></Form></Operacao></>}/>}}</Colecao>
 </section>
}
