// Biblioteca, editor e prévias de SQL. Só os botões de execução, amostra e plano acionam o banco.
import React,{useContext,useEffect,useRef,useState} from 'react'
import {Botao,Caixa,Selecao} from './componentes/base.jsx'
import {CodeEditor} from './Markdown84.jsx'
import {Preview} from './Markdown.jsx'
import {Field,Form,Marca,Marcas} from './campos.jsx'
import {Campo,Dados,Procura,Tabela,Valor} from './Pecas.jsx'
import {chama} from './chamada.js'
import {confirmar} from './Dialogo.jsx'
import {Ato,Bloco,Colecao,Consulta,EscolhaDe,Operacao,Tela,acha,baixar,dataHora} from './Colecao.jsx'
const MODES=['Editor','Código formatado','Documentação','Amostra','Resultados','Plano estimado','Diagrama']
const TEMPLATES={'Listagem paginada':'SELECT id, label\nFROM sample\nWHERE id > :minimo\nORDER BY id','Contagem por grupo':'SELECT state, count(*) AS total\nFROM work_items\nGROUP BY state\nORDER BY state','Últimos registros':'SELECT id, demand, state\nFROM work_items\nORDER BY id DESC'}
const store={get:(k,d)=>{try{return JSON.parse(localStorage.getItem(k))??d}catch{return d}},set:(k,v)=>localStorage.setItem(k,JSON.stringify(v))}
const list=s=>String(s||'').split(',').map(x=>x.trim()).filter(Boolean)
const used=sql=>[...new Set([...sql.replace(/'(?:[^']|'')*'|--[^\n]*|\/\*[\s\S]*?\*\//g,' ').matchAll(/(^|[^:\w]):([A-Za-z_]\w*)/g)].map(m=>m[2]))]
export default function SqlStudio({data,send,ask,selectedAgent}){
 const t=useContext(Tela),prefix=`forgeia85:${data.project}:${data.person}:`
 const blank={name:'',slug:'',folder:'Consultas',description:'',goal:'',category:'Consulta',module:data.module,alias:data.aliases[0]?.alias||'',dialect:data.dialects.includes(data.aliases[0]?.engine)?data.aliases[0].engine:'PostgreSQL',sql:'',params:{},columns:[],masked:[],entities:[],tags:[],sectors:[],rag:true,base:0}
 const [tabs,setTabs]=useState([{key:'novo',q:blank,saved:''}]),[cur,setCur]=useState('novo')
 const [mode,setMode]=useState('Editor'),[fav,setFav]=useState(()=>store.get(prefix+'favoritas',[])),[recent,setRecent]=useState(()=>store.get(prefix+'recentes',[]))
 const [meta,setMeta]=useState(null),[text,setText]=useState(null),[res,setRes]=useState(null),[values,setValues]=useState({}),[page,setPage]=useState({limit:50,offset:0,order:'',desc:false,filter:'',filter_column:''})
 const [wide,setWide]=useState(null),[notice,warn]=useState(''),[diff,setDiff]=useState(''),[visto,ver]=useState(null),[outros,soma]=useState([])
 const vistos=useRef({}),view=useRef(),ticket=useRef(null)
 const tab=tabs.find(x=>x.key===cur)||tabs[0],q=tab.q,bancos=[...data.aliases,...outros.filter(x=>!data.aliases.some(a=>a.alias===x.alias))],alias=bancos.find(a=>a.alias===q.alias),perto=data.records.find(r=>r.id===q.id),saved=q.id&&(perto||(visto?.id===q.id?visto:q))
 const names=used(q.sql),dirty=q.sql!==tab.saved
 const set=p=>{setTabs(ts=>ts.map(x=>x.key===tab.key?{...x,q:{...x.q,...p}}:x));if('sql' in p)store.set(prefix+'rascunho',{...q,...p})}
 const words=Object.entries(meta?.physical||{}).flatMap(([k,v])=>[k,...v.columns.map(c=>c.name)])
 useEffect(()=>{setText(null);setRes(null);setDiff('')},[cur])
 // Consulta fora da parte que veio com o módulo: a situação é relida a cada gravação.
 useEffect(()=>{if(q.id&&!perto)ask('open',{id:q.id}).then(r=>r&&ver(r))},[q.id,data.version])
 // O mesmo para o banco da consulta, quando ele não está entre os mais novos.
 useEffect(()=>{if(q.alias&&!alias&&data.cortes?.aliases)acha(t,'aliases',{alias:q.alias}).then(a=>a&&soma(l=>[...l,a])).catch(()=>{})},[q.alias,data.version])
 useEffect(()=>{if(selectedAgent)ask('open',{id:selectedAgent}).then(r=>r&&open(r))},[selectedAgent])
 async function open(r){
  const top=r.atual?r:await acha(t,'records',{slug:r.slug,atual:'True'})||r
  setTabs(ts=>[...ts.filter(x=>x.key!==r.slug),{key:r.slug,q:{...blank,...r,base:top.revision},saved:r.sql}]);setCur(r.slug);warn('')
  const n=[{slug:r.slug,name:r.name},...recent.filter(x=>x.slug!==r.slug)].slice(0,8);setRecent(n);store.set(prefix+'recentes',n)
 }
 const abre=async slug=>{const r=await acha(t,'records',{slug,atual:'True'});r?open(r):warn('Esta consulta não está mais disponível.')}
 const marca=r=>{const n=fav.some(x=>x.slug===r.slug)?fav.filter(x=>x.slug!==r.slug):[...fav,{slug:r.slug,name:r.name}];setFav(n);store.set(prefix+'favoritas',n)}
 async function close(key){const x=tabs.find(y=>y.key===key);if(x.q.sql!==x.saved&&!await confirmar({titulo:'Fechar a consulta?',texto:'O que você mudou nela e não salvou será perdido.',botao:'Fechar sem salvar',perigo:true}))return
  const rest=tabs.filter(y=>y.key!==key);setTabs(rest.length?rest:[{key:'novo',q:blank,saved:''}]);if(cur===key)setCur(rest[0]?.key||'novo')}
 const fields=()=>({...Object.fromEntries(['name','slug','folder','description','goal','category','module','alias','dialect','sql','columns','masked','entities','tags','sectors','rag'].map(k=>[k,q[k]])),params:Object.fromEntries(names.map(n=>[n,q.params[n]||'texto']))})
 // O cadastro sai do formulário e volta para a aba, para as prévias usarem os mesmos dados.
 function prepara(f,d){
  if(!q.sql.trim())throw Error('Escreva a consulta no editor antes de salvar.')
  return {...fields(),...Object.fromEntries(['name','slug','folder','description','goal','category','module'].map(k=>[k,f[k]])),params:Object.fromEntries(names.map(n=>[n,f['tipo:'+n]||'texto'])),columns:list(f.columns),masked:list(f.masked),tags:list(f.tags),sectors:list(f.sectors),entities:d.getAll('entities'),rag:!!f.rag,base:q.base}
 }
 function salvo(r){setTabs(ts=>[...ts.filter(x=>x.key!==tab.key&&x.key!==r.slug),{key:r.slug,q:{...blank,...r,base:r.revision},saved:r.sql}]);setCur(r.slug);warn(`v${r.revision} · ${r.status}${r.report.problems.length?' · '+r.report.problems.join('; '):''}`)}
 async function show(m){setMode(m);setText(null)
  if(m==='Código formatado')setText((await ask('format',{sql:q.sql}))?.sql)
  if(m==='Documentação')setText(saved&&!dirty?(await ask('document',{id:q.id}))?.markdown:'# Documentação\n\nSalve a versão para gerar a documentação.')
  if(m==='Diagrama')metadados()}
 const metadados=async()=>{if(!meta&&alias?.real)setMeta(await ask('metadata',{alias:q.alias}))}
 async function start(op,extra={}){
  setRes({state:'Executando'});setWide(null);const p={...page,...extra};setPage(p)
  const r=await ask(op,{...(saved&&!dirty?{id:q.id,alias:q.alias}:fields()),values:Object.fromEntries(names.map(n=>[n,values[n]??''])),...p})
  if(!r)return setRes(null)
  ticket.current=r.ticket
  for(let i=0;i<60;i++){await new Promise(f=>setTimeout(f,150));const v=await ask('result',{ticket:r.ticket});if(!v)break;setRes(v);if(v.state!=='Executando')break}
 }
 async function download(format){const r=await ask('export',{ticket:ticket.current,format});if(r)baixar(r.content,r.name)}
 const current=()=>{const v=view.current;if(!v)return;const p=v.state.selection.main.head,s=v.state.doc.toString();let a=s.lastIndexOf(';',p-1)+1,b=s.indexOf(';',p);if(b<0)b=s.length;while(/\s/.test(s[a])&&a<b)a++;v.dispatch({selection:{anchor:a,head:b}});v.focus()}
 const comment=()=>{const v=view.current;if(!v)return;const l=v.state.doc.lineAt(v.state.selection.main.head);v.dispatch({changes:l.text.startsWith('-- ')?{from:l.from,to:l.from+3}:{from:l.from,insert:'-- '}});v.focus()}
 const execute=['Amostra','Resultados','Plano estimado'].includes(mode),outra=saved&&saved.author!==data.person,rascunho=store.get(prefix+'rascunho',null)
 const escolha=(rotulo,k,opcoes,vazio)=><Campo rotulo={rotulo}>{l=><Selecao {...l} value={page[k]} onChange={e=>setPage({...page,[k]:e.target.value})}><option value="">{vazio}</option>{opcoes.map(c=><option key={c}>{c}</option>)}</Selecao>}</Campo>
 return <section className="estudio">
 <h2>Biblioteca SQL</h2>
 <p>Guarde consultas, confira o que elas fazem e libere só as aprovadas aos agentes. Abrir, formatar e ler a documentação não toca no banco. Aqui rodam {data.executed.join(' e ')}. Os outros bancos têm só a conferência do texto.</p>
 <Bloco titulo="Consultas guardadas" aberto={!q.id}>
  {[['Favoritas',fav],['Abertas há pouco',recent]].map(([n,l])=>l.length>0&&<Consulta key={n} titulo={`${n} (${l.length})`}><div className="acoes">{l.map(x=><Botao key={x.slug} type="button" onClick={()=>abre(x.slug)}>{x.name}</Botao>)}</div></Consulta>)}
  <Colecao de="records" fixos={{atual:'True'}} nome={['consulta','consultas']} ordem="recentes" filtros={{folder:'Pasta',status:'Situação'}} vazio={['Nenhuma consulta','Escreva a primeira no editor e salve.']} desenha={l=><ul className="ligados" aria-label="Consultas">{l.map(r=>{const f=fav.some(x=>x.slug===r.slug);return <li key={r.id}><Botao type="button" className="link" aria-current={r.slug===q.slug||undefined} onClick={()=>open(r)}>{r.name} · v{r.revision} · {r.status}</Botao> <span>{r.folder}{r.tags.length?' · '+r.tags.join(', '):''}</span> <Botao type="button" aria-label={(f?'Desfavoritar ':'Favoritar ')+r.name} aria-pressed={f} onClick={()=>marca(r)}>{f?'★':'☆'}</Botao></li>})}</ul>}/></Bloco>
 <div className="abas" role="group" aria-label="Consultas abertas">{tabs.map(x=><span key={x.key}><Botao type="button" aria-pressed={x.key===cur} onClick={()=>setCur(x.key)}>{x.q.name||'Nova consulta'}{x.q.sql!==x.saved?' ●':''}</Botao><Botao type="button" aria-label={'Fechar '+(x.q.name||'Nova consulta')} onClick={()=>close(x.key)}>×</Botao></span>)}
  <Botao type="button" onClick={()=>{setTabs(ts=>ts.some(x=>x.key==='novo')?ts:[...ts,{key:'novo',q:blank,saved:''}]);setCur('novo')}}>Nova consulta</Botao>
  {rascunho?.sql&&cur==='novo'&&!q.sql&&<Botao type="button" onClick={()=>set({...blank,...rascunho,id:undefined,base:0})}>Recuperar rascunho</Botao>}</div>
 <div className="consulta"><Campo rotulo="Alias da execução" ajuda={alias&&!alias.real?'Este banco não tem conexão aqui.':undefined}>{l=><Selecao {...l} value={q.alias} onChange={e=>{const a=bancos.find(x=>x.alias===e.target.value);set({alias:e.target.value,...(a?{dialect:a.engine}:{})});setMeta(null)}}><option value="">Sem conexão, só edição</option>{bancos.map(a=><option key={a.alias} value={a.alias}>{a.alias} · {a.engine}</option>)}</Selecao>}</Campo>
  {data.cortes?.aliases&&<Campo rotulo="Procurar outro banco" ajuda="A lista ao lado traz só os mais novos.">{l=><Procura liga={l} valor="" mudar={id=>{const a=vistos.current[id];soma(x=>[...x,a]);set({alias:id,dialect:a.engine});setMeta(null)}} procurar={b=>chama(t.session,t.area,'colecao',{caminho:['aliases'],chave:'alias',busca:b.slice(0,80),tamanho:50}).then(r=>r.itens.map(a=>{vistos.current[a.alias]=a;return {id:a.alias,name:a.alias+' · '+a.engine}}))}/>}</Campo>}
  <Campo rotulo="Dialeto">{l=><Selecao {...l} value={q.dialect} disabled={!!alias} onChange={e=>set({dialect:e.target.value})}>{data.dialects.map(d=><option key={d}>{d}</option>)}</Selecao>}</Campo></div>
 <div className="conteudo-acoes" role="group" aria-label="Modo SQL">{MODES.map(m=><Botao type="button" key={m} aria-pressed={mode===m} onClick={()=>show(m)}>{m}</Botao>)}</div>
 <p role="status">{notice}{dirty&&' Alterações pendentes.'}</p>
 {mode==='Editor'&&<div className="conteudo-acoes" role="toolbar" aria-label="Ferramentas SQL"><Botao type="button" onClick={async()=>{const r=await ask('format',{sql:q.sql});if(r)set({sql:r.sql})}}>Formatar</Botao>
  <Botao type="button" onClick={async()=>{const r=await ask('validate',{sql:q.sql,dialect:q.dialect});if(r)warn(r.ok?`Validação estática ${q.dialect}: sem problemas. ${r.warnings.join('. ')}`:r.problems.join('; '))}}>Validar dialeto</Botao>
  <Botao type="button" onClick={current}>Selecionar instrução atual</Botao><Botao type="button" onClick={comment}>Comentar linha</Botao>
  <label>Modelo<Selecao value="" onChange={e=>set({sql:TEMPLATES[e.target.value]})}><option value="">Inserir</option>{Object.keys(TEMPLATES).map(x=><option key={x}>{x}</option>)}</Selecao></label></div>}
 <CodeEditor key={cur} label="SQL" lang="sql" hidden={mode!=='Editor'} value={q.sql} onChange={sql=>set({sql})} viewRef={view} words={words}/>
 {mode==='Código formatado'&&<CodeEditor label="Código formatado (somente leitura)" lang="sql" readOnly value={text||''} onChange={()=>{}}/>}
 {mode==='Documentação'&&<Preview value={text||''} files={{}} label="Documentação da consulta"/>}
 {mode==='Diagrama'&&<div role="group" aria-label="Diagrama">{!meta?<p>Escolha um banco com conexão para ver as tabelas.</p>:<><div className="evo-cards">{Object.entries(meta.physical).map(([k,v])=><article className="item" key={k}><h4>{k}</h4><ul>{v.columns.map(c=><li key={c.name}>{c.name}: {c.type}{c.pk?' · chave':''}</li>)}</ul>{v.links.map(l=><p key={l}>{l}</p>)}</article>)}</div>{!Object.values(meta.physical).some(v=>v.links.length)&&<p>Nenhuma ligação declarada entre as tabelas.</p>}</>}<p>Entidades desta consulta: {q.entities.join(', ')||'nenhuma'}</p></div>}
 {execute&&<div className="execucao">
  <div className="consulta">{names.map(n=><Campo key={n} rotulo={`:${n} (${q.params[n]||'texto'})`}>{l=><Caixa {...l} value={values[n]??''} onChange={e=>setValues({...values,[n]:e.target.value})}/>}</Campo>)}
  {mode==='Resultados'&&<><Campo rotulo="Linhas">{l=><Caixa {...l} type="number" min="1" max="200" value={page.limit} onChange={e=>setPage({...page,limit:+e.target.value})}/>}</Campo>{escolha('Ordenar por','order',q.columns,'Ordem da consulta')}{escolha('Filtrar coluna','filter_column',q.columns.filter(c=>!q.masked.includes(c)),'Sem filtro')}
   <Campo rotulo="Contém">{l=><Caixa {...l} value={page.filter} onChange={e=>setPage({...page,filter:e.target.value})}/>}</Campo><label><Caixa type="checkbox" checked={page.desc} onChange={e=>setPage({...page,desc:e.target.checked})}/> Decrescente</label></>}</div>
  {(!alias?.real||!data.can.Executar)&&<p>{alias?.real?'Seu perfil não executa consultas.':'Escolha um banco com conexão para executar.'}</p>}
  <div className="acoes"><Botao type="button" className="principal" disabled={!alias?.real||!data.can.Executar} onClick={()=>start(mode==='Amostra'?'sample':mode==='Plano estimado'?'plan':'run',{offset:0})}>{mode==='Amostra'?'Buscar amostra':mode==='Plano estimado'?'Estimar plano':'Executar consulta'}</Botao>
  {res?.state==='Executando'&&<Botao type="button" onClick={()=>ask('cancel',{ticket:ticket.current})}>Cancelar execução</Botao>}</div>
  {res&&<div aria-label="Resultado SQL" role="status"><p>{res.state}{res.ms!==undefined&&` · ${res.ms} ms`}{res.count!==undefined&&` · ${res.count} linhas${res.more?' (há mais)':''}`}{res.error&&` · ${res.error}`}</p>
   {res.plan&&<Valor v={res.plan}/>}
   {res.rows&&<><div className="rolavel" tabIndex={0} role="region" aria-label="Linhas"><table className="evo-table"><thead><tr>{res.columns.map(c=><th key={c} scope="col">{c}{q.masked.includes(c)?' (mascarada)':''}</th>)}</tr></thead><tbody>{res.rows.map((r,i)=><tr key={i}>{r.map((v,j)=>{const s=v===null?'sem dado':typeof v==='object'?JSON.stringify(v,null,1):String(v);return <td key={j}>{s.length>60?<Botao type="button" className="link" onClick={()=>setWide(s)}>{s.slice(0,60)}…</Botao>:s}</td>})}</tr>)}</tbody></table></div>
    {wide&&<pre aria-label="Campo completo" tabIndex={0}>{wide}</pre>}
    <div className="acoes"><Botao type="button" disabled={!page.offset} onClick={()=>start('run',{offset:Math.max(0,page.offset-page.limit)})}>Página anterior</Botao><Botao type="button" disabled={!res.more} onClick={()=>start('run',{offset:page.offset+page.limit})}>Próxima página</Botao>
    <Botao type="button" onClick={()=>navigator.clipboard?.writeText(res.rows.map(r=>r.join('\t')).join('\n'))}>Copiar linhas</Botao>{data.can.Exportar&&['CSV','JSON','XLSX'].map(f=><Botao type="button" key={f} onClick={()=>download(f)}>Exportar {f}</Botao>)}</div></>}</div>}
 </div>}
 {data.can.Editar&&<Operacao titulo={q.id?'Editar cadastro e salvar versão':'Salvar consulta'} op="save" sobre="Cada vez que você salva, nasce uma versão. Outra pessoa precisa aprovar."><Form key={cur+(q.id||'')+names.join()} op="save" send={send} title="Salvar versão e enviar à revisão" prepara={prepara} depois={salvo}>
  <Field name="name" label="Nome" value={q.name}/><Field name="slug" label="Alias da consulta (identificador)" value={q.slug} pattern="[a-z0-9\-]{3,40}" ajuda="Letras minúsculas, números e hífen."/><Field name="folder" label="Pasta" value={q.folder}/><Field name="category" label="Categoria" value={q.category}/><Field name="description" label="Descrição" value={q.description}/><Field name="goal" label="Objetivo" value={q.goal}/><Field name="module" label="Módulo" value={q.module}/>
  {names.map(n=><Field key={n} name={'tipo:'+n} label={'Tipo de :'+n} options={data.types} value={q.params[n]||'texto'}/>)}
  <Field name="columns" label="Colunas esperadas (vírgula)" value={q.columns.join(', ')} optional/><Field name="masked" label="Colunas mascaradas (vírgula)" value={q.masked.join(', ')} optional ajuda="O conteúdo delas aparece escondido."/><Field name="tags" label="Etiquetas SQL (vírgula)" value={q.tags.join(', ')} optional/><Field name="sectors" label="Setores (vírgula)" value={q.sectors.join(', ')} optional/>
  <Marcas name="entities" label="Entidades do dicionário" options={Object.keys(data.concept.entities)} value={q.entities}/><Marca name="rag" label="Usar no conhecimento dos agentes depois de aprovada" value={q.rag} ajuda="Entra o texto da consulta, nunca o resultado."/></Form></Operacao>}
 {saved&&<section aria-label="Situação da consulta"><h3>Situação</h3><p>v{saved.revision} · {saved.status} · autoria {saved.author}{saved.reviewer?` · revisão ${saved.reviewer}`:''} · conferência {saved.report.ok?'sem problemas':saved.report.problems.join('; ')}</p>
  <div className="acoes">{data.reviewer&&outra&&saved.status==='Em revisão'&&<Ato op="approve" args={{id:q.id}} principal>Aprovar e publicar consulta</Ato>}{data.reviewer&&outra&&saved.status==='Publicada'&&<Ato op="status" args={{id:q.id,to:'Revogada'}} perigo confirma="Os agentes deixam de usar esta consulta agora.">Revogar consulta</Ato>}</div>
  {saved.status==='Publicada'&&data.can['Autorizar ferramenta']&&<Operacao titulo="Liberar a um agente" op="grant"><Form op="grant" send={send} title={'Liberar versão '+saved.revision} extra={{id:q.id}}><EscolhaDe name="agent" label="Liberar ao agente" de="agents"/></Form></Operacao>}
  {Object.entries(saved.grants).length>0&&<ul>{Object.entries(saved.grants).map(([k,g])=><li key={k}>{g.name} pode usar a versão {g.version}, por {g.by} {data.can['Autorizar ferramenta']&&<Ato op="grant" args={{id:q.id,agent:k,revoke:true}} confirma="O agente deixa de usar esta consulta agora.">{'Retirar de '+g.name}</Ato>}</li>)}</ul>}
  <Consulta titulo="Versões desta consulta"><Colecao de="records" fixos={{slug:q.slug}} nome={['versão','versões']} ordem="recentes" desenha={l=><ul className="ligados">{l.map(r=><li key={r.id}><span>v{r.revision} · {r.status} · {r.author} · {dataHora(r.at)}</span>{r.id!==q.id&&<> <Botao type="button" onClick={()=>open(r)}>Abrir v{r.revision}</Botao> <Botao type="button" onClick={async()=>setDiff((await ask('compare',{id:q.id,other:r.id}))?.diff||'')}>Comparar com v{r.revision}</Botao></>}</li>)}</ul>}/>{diff&&<pre aria-label="Comparação SQL" tabIndex={0}>{diff}</pre>}</Consulta></section>}
 <details onToggle={e=>{if(e.currentTarget.open)metadados()}}><summary>Tabelas, dicionário e funções</summary>
  {meta?Object.entries(meta.physical).map(([k,v])=><Consulta key={k} titulo={k}><Tabela titulo={'Colunas de '+k} colunas={['Coluna','Tipo','Chave']} linhas={v.columns.map(c=>[c.name,c.type,!!c.pk])}/><p>Índices: {v.indexes.join(', ')||'nenhum'}</p></Consulta>):<p>Escolha um banco com conexão local para ver as tabelas.</p>}
  <h4>Dicionário</h4>{Object.keys(data.concept.entities).length?<Dados itens={Object.entries(data.concept.entities).map(([k,v])=>[k,v.join(' · ')])}/>:<p>Nenhum dicionário cadastrado.</p>}<p>Funções: {data.concept.functions.join(', ')||'nenhuma'}</p>{Object.entries(data.concept.helps).map(([k,v])=><p key={k}>{k}: {v}</p>)}</details>
 {data.bases.length>0&&<Operacao titulo="Levar consultas aprovadas ao conhecimento" op="index" sobre={`Bases que já recebem: ${data.indexes.join(', ')||'nenhuma'}.`}><Form op="index" send={send} title="Usar esta base"><Field name="alias" label="Base de conhecimento SQL" options={data.bases}/></Form></Operacao>}
 </section>
}
