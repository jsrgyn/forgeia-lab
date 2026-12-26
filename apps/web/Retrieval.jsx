import React,{useState} from 'react'
import {Antes} from './Dependencias.jsx'

const options=values=>values.map(v=><option key={v}>{v}</option>)
const numbers={dimension:['Dimensão',256],size:['Tamanho do trecho',450],overlap:['Sobreposição',40],limit:['Resultados',5],minimum:['Relevância mínima',0.18],context:['Contexto em caracteres',2000],retention:['Retenção em dias',30]}
function values(e){e.preventDefault();return Object.fromEntries(new FormData(e.currentTarget))}
export default function Retrieval({data,send,trial,session}){
 const [selected,pick]=useState('')
 const [answer,show]=useState()
 const [fmt,format]=useState('md')
 const s=data.configs.find(x=>x.alias===selected)||data.configs[0]
 const run=(op,args={})=>{show(null);return send(op,{alias:s.alias,...args})}
 const agents=Object.entries(data.agents).map(([id,name])=><option key={id} value={id}>{name}</option>)
 async function create(e){
   const a=values(e)
   for(const key of Object.keys(numbers))a[key]=Number(a[key])
   a.default=!!a.default;a.rerank=!!a.rerank
   const r=await send('wizard',a)
   if(r){pick(r.alias);show(null)}
 }
 async function ingest(e){
   const a=values(e),file=a.file
   if(file.size){
     if(file.size>200000){show({error:'Limite de arquivo de 200 KB'});return}
     if(['pdf','docx'].includes(fmt)){
       let bytes=''
       for(const byte of new Uint8Array(await file.arrayBuffer()))bytes+=String.fromCharCode(byte)
       a.body=btoa(bytes)
     }else a.body=await file.text()
   }
   delete a.file
   await run('ingest',{...a,rights:!!a.rights})
 }
 return <section style={{overflowWrap:'anywhere'}}>
 <h2>Conhecimento · RAG</h2>
 <p>{data.configs.length} bases visíveis · {data.env} · PostgreSQL JSONB. Vetores locais por frequência de termos, revisão 1, normalização L2. Sem envio externo.</p>
 <details open={!s}><summary>Assistente de configuração</summary>
 <Antes {...{session}} cadastro="base" titulo="Assistente de configuração">{()=><form onSubmit={create} className="decision">
 <label>Nome<input name="name" required defaultValue="Manual da horta"/></label>
 <label>Alias único<input name="alias" pattern="[a-z][a-z0-9\-]{2,39}" required placeholder="horta-local"/></label>
 <label>Descrição<input name="description"/></label>
 <label>Escopo<select name="scope" defaultValue="Agente">{options(data.scopes)}</select></label>
 <label>Agente autorizado<select name="agent" required>{agents}</select></label>
 <label>Coleção<input name="collection" required defaultValue="Manuais"/></label>
 <label>Busca padrão<select name="mode" defaultValue="Híbrida">{options(data.modes)}</select></label>
 {Object.entries(numbers).map(([key,[label,n]])=><label key={key}>{label}{key==='dimension'?<select name={key} defaultValue={256}>{options([128,256,512])}</select>:<input name={key} type="number" step={key==='minimum'?0.01:1} defaultValue={n} required/>}</label>)}
 <label><input name="rerank" type="checkbox" defaultChecked/>Priorizar frase exata</label>
 <label><input name="default" type="checkbox"/>Padrão do agente</label>
 <p>O escopo organiza a base. Somente o agente escolhido, seu responsável e o gestor da base {trial?'participam do ensaio. O assistente testa a fonte Mudas antes da ativação.':'consultam a base. Ela fica ativa depois que você indexar a primeira fonte.'}</p>
 <button>{trial?'Criar e testar base':'Criar base'}</button>
 </form>}</Antes></details>
 {s&&<div key={s.id}>
 <label>Configuração<select value={s.alias} onChange={e=>{pick(e.target.value);show(null)}}>{options(data.configs.map(x=>x.alias))}</select></label>
 <h3>{s.name} · {s.active?'Ativa':'Inativa'}</h3>
 <p>{s.description} · {s.id} · responsável {s.owner} · {s.project} · {s.sector} · {s.scope} · {data.agents[s.agent]} · {s.collection}</p>
 <p>{s.provider} / {s.model} · {s.dimension} dimensões · {s.online?'Disponível':'Indisponível'} · {s.privacy} · custo indisponível</p>
 <p>{s.count} documentos indexados · {s.fragments} fragmentos · {s.bytes} bytes · {s.retention} dias · {s.updated?new Date(s.updated*1000).toLocaleString('pt-BR'):'Sem índice'}</p>
 <p role="status">Indexação · {s.job.status} {s.job.error}</p>
 <button onClick={()=>send()}>Atualizar indexação</button>
 <button onClick={()=>run('reindex')}>Reindexar</button>
 <button disabled={!s.rollback} onClick={()=>run('rollback')}>Retornar ao índice anterior</button>
 {trial&&<button onClick={()=>run('provider')}>{s.online?'Simular indisponibilidade':'Restabelecer provedor'}</button>}
 <button onClick={()=>run('disable')}>Desativar base</button>
 <form onSubmit={e=>run('dimension',{dimension:Number(values(e).dimension)})}>
 <label>Nova dimensão<select name="dimension">{options([128,256,512].filter(n=>n!==s.dimension))}</select></label><button>Trocar e reindexar</button></form>
 <details><summary>Fontes, documentos e biblioteca SQL</summary>
 <p>Envie apenas material autorizado. Git, Wiki, GLPI e metadados usam exportações locais. SQL é texto. Mesmo título cria outra versão.</p>
 <form onSubmit={ingest} className="decision">
 <label>Título da fonte<input name="title" required/></label>
 <label>Categoria<select name="category" defaultValue="Manuais">{options(data.categories)}</select></label>
 <label>Formato<select name="format" value={fmt} onChange={e=>format(e.target.value)}>{options(data.formats)}</select></label>
 <label>Licença<select name="license">{options(['Própria','CC0'])}</select></label>
 <label>Arquivo local<input type="file" name="file"/></label>
 <label>Ou cole o texto<textarea name="body"/></label>
 <label><input type="checkbox" name="rights" required/>Tenho autorização para indexar este material</label>
 <button>Indexar fonte</button></form>
 {s.docs.map(d=><article key={d.title}><strong>{d.title} · v{d.version}</strong> {d.category} · {d.language} · {d.license}
 <button onClick={()=>run('remove',{title:d.title})}>Revogar fonte {d.title}</button></article>)}
 </details>
 <h3>Teste de recuperação</h3>
 <form onSubmit={async e=>{const a=values(e);show(await run('search',{...a,related:!!a.related}))}} className="decision">
 <label>Agente da consulta<select name="agent" defaultValue={s.agent}>{agents}</select></label>
 <label>Coleção da consulta<select name="collection">{options([s.collection])}</select></label>
 <label>Estratégia<select name="mode" defaultValue={s.mode}>{options(data.modes)}</select></label>
 <label>Filtro<select name="category"><option value="">Todas</option>{options(data.categories)}</select></label>
 <label>Seção<input name="section"/></label>
 <label>Pergunta<input name="question" defaultValue="Qual o prazo de revisão das mudas?" required/></label>
 <label><input type="checkbox" name="related"/>Incluir trechos da mesma seção</label>
 <button disabled={!s.active}>Buscar trechos</button></form>
 {answer?.hits&&<article><p>{answer.ms} ms · {answer.characters}/{s.context} caracteres · {answer.gap}</p>
 {answer.hits.map(h=><div key={h.source+h.part}><strong>{h.source} · v{h.version} · {h.section} · {h.score}</strong><p>{h.text}</p></div>)}
 <button onClick={()=>run('rate',{agent:s.agent,useful:true})}>Útil</button><button onClick={()=>run('rate',{agent:s.agent,useful:false})}>Insuficiente</button></article>}
 </div>}
 {answer?.error&&<p role="alert">{answer.error}</p>}
 </section>
}
