// Biblioteca editorial: rascunho, revisão por outra pessoa, publicação e entrada no conhecimento dos agentes.
import React,{useContext,useEffect,useMemo,useRef,useState} from 'react'
import {Botao,Caixa,Selecao} from './componentes/base.jsx'
import {Preview,paginaHtml} from './Markdown.jsx'
import {frontMatter} from './arvore.js'
import Escrever from './Escrever.jsx'
import Diferenca from './Diferenca.jsx'
import {reduzir} from './colar.js'
import {Field,Form} from './campos.jsx'
import {Campo} from './Pecas.jsx'
import {confirmar} from './Dialogo.jsx'
import Elo from './Elo.jsx'
import {rotaDe} from './telas.js'
import Autoria from './Autoria.jsx'
import {Ato,Bloco,Colecao,Consulta,Tela,acha,baixar,dataHora} from './Colecao.jsx'
const MODES=['Editar','Prévia','Lado a lado','Leitura','Apresentação']
const PAPEIS={'Como a plataforma':{},Claro:{background:'#fff',color:'#111'},Escuro:{background:'#1d1f21',color:'#e8e8e8'},'Sépia':{background:'#f4ecd8',color:'#3b2f1e'}}
const FIELDS=['slug','folder','title','kind','priority','markdown','files','tags','rag']
const store={get:(k,d)=>{try{return JSON.parse(localStorage.getItem(k))??d}catch{return d}},set:(k,v)=>localStorage.setItem(k,JSON.stringify(v)),del:k=>localStorage.removeItem(k)}
const encode=async f=>btoa(Array.from(new Uint8Array(await f.arrayBuffer()),x=>String.fromCharCode(x)).join(''))
const lista=v=>v.split(',').map(x=>x.trim()).filter(Boolean)
// Texto separado por vírgula: guarda o que a pessoa digita e entrega a lista.
function Varios({rotulo,valor,mudar,ajuda='Separe por vírgula.'}){
 const [v,set]=useState((valor||[]).join(', '));useEffect(()=>{if(lista(v).join()!==(valor||[]).join())set((valor||[]).join(', '))},[(valor||[]).join()])
 return <Campo rotulo={rotulo} ajuda={ajuda}>{l=><Caixa {...l} value={v} onChange={e=>{set(e.target.value);mudar(lista(e.target.value))}}/>}</Campo>
}
export default function Editorial({data,send,ask,selectedAgent}){
 const t=useContext(Tela),blank={slug:'',folder:'Geral',title:'',priority:3,kind:data.kinds[0],markdown:'',files:{},tags:[],rag:{},base:0}
 const prefix=`forgeia84:${data.project}:${data.person||''}:`,author=data.role==='autor'
 const [tabs,setTabs]=useState([{key:'novo',doc:blank,saved:''}]),[cur,setCur]=useState('novo'),[mode,setMode]=useState(data.role==='autor'?'Editar':'Leitura'),[papel,setPapel]=useState(()=>store.get(prefix+'papel','Como a plataforma'))
 const [width,setWidth]=useState(50),[sync,setSync]=useState(true),[full,setFull]=useState(false),[found,setFound]=useState(null)
 const [favorites,setFavorites]=useState(()=>store.get(prefix+'favoritas',[])),[recent,setRecent]=useState(()=>store.get(prefix+'recentes',[]))
 const [recover,setRecover]=useState(null),[notice,warn]=useState(''),[diff,setDiff]=useState(''),[notes,setNotes]=useState(null),[rag,setRag]=useState(null),[slide,setSlide]=useState(0),[busy,wait]=useState(false),[conflito,setConflito]=useState(null),[visto,ver]=useState(null)
 const preview=useRef(),root=useRef(),timer=useRef(),modos=author?MODES:MODES.filter(m=>!['Editar','Lado a lado'].includes(m))
 const tab=tabs.find(x=>x.key===cur)||tabs[0],doc=tab.doc,dirty=doc.markdown!==tab.saved,perto=data.records.find(x=>x.id===doc.id),selected=doc.id?perto||(visto?.id===doc.id?visto:doc):null
 const published=data.records.filter(x=>x.status==='Publicado'),suggestions=[...published.map(x=>x.slug+'.md'),...Object.keys(doc.files||{}).map(k=>'anexos/'+k)]
 const patchTab=(patch,key=cur)=>setTabs(ts=>ts.map(x=>x.key===key?{...x,...patch}:x)),patchDoc=(p,key=cur)=>setTabs(ts=>ts.map(x=>x.key===key?{...x,doc:{...x.doc,...(typeof p==='function'?p(x.doc):p)}}:x)),change=p=>patchDoc(p)
 // Rascunho automático por documento e versão de origem; sobrevive a recarga e troca de aba.
 useEffect(()=>{
  clearTimeout(timer.current);if(!author||!dirty)return
  timer.current=setTimeout(()=>store.set(prefix+'rascunho:'+(doc.slug||'novo'),{doc:{...doc},base:doc.base||0,at:Date.now()}),500)
 },[doc.markdown,doc.title,doc.slug])
 useEffect(()=>{const f=e=>{if(tabs.some(x=>x.doc.markdown!==x.saved)){e.preventDefault();e.returnValue=''}};addEventListener('beforeunload',f);return()=>removeEventListener('beforeunload',f)},[tabs])
 useEffect(()=>{store.set(prefix+'papel',papel)},[papel])
 useEffect(()=>{const f=()=>setFull(!!document.fullscreenElement);document.addEventListener('fullscreenchange',f);return()=>document.removeEventListener('fullscreenchange',f)},[])
 // Documento fora da parte que veio com o módulo: a situação é relida a cada gravação.
 useEffect(()=>{if(doc.id&&!perto)acha(t,'records',{id:doc.id}).then(r=>r&&ver(r)).catch(()=>{})},[doc.id,data.version])
 // Rascunho de um documento que ainda não foi salvo: oferece o mais recente ao abrir a tela.
 useEffect(()=>{
  // O endereço traz o documento: a versão ou, vindo de Prontidão, o identificador que não muda.
  if(selectedAgent)acha(t,'records',{slug:selectedAgent,atual:'True'}).catch(()=>null).then(x=>open(x?.id||selectedAgent))
  if(!author||doc.markdown)return
  const drafts=Object.keys(localStorage).filter(k=>k.startsWith(prefix+'rascunho:')).map(k=>store.get(k,null)).filter(d=>d?.doc?.markdown&&!d.base).sort((a,b)=>b.at-a.at)
  if(drafts[0])setRecover(drafts[0])
 },[])
 function switchTo(key){
  // Cada documento aberto mantém o próprio editor montado: cursor, desfazer e rolagem voltam como estavam.
  setCur(key);setDiff('');setNotes(null);setRag(null);setSlide(0);setConflito(null)
 }
 async function open(id){
  const r=await ask('open',{id});if(!r)return
  const top=await acha(t,'records',{slug:r.slug,atual:'True'}).catch(()=>null),d={...blank,...r,base:top?.revision||r.revision},key=r.slug
  setTabs(ts=>ts.some(x=>x.key===key)?ts.map(x=>x.key===key?{key,doc:d,saved:r.markdown}:x):[...ts,{key,doc:d,saved:r.markdown}]);switchTo(key);warn('')
  const n=[{slug:r.slug,title:r.title},...recent.filter(y=>y.slug!==r.slug)].slice(0,8);setRecent(n);store.set(prefix+'recentes',n)
  const local=store.get(prefix+'rascunho:'+r.slug,null);setRecover(author&&local&&local.base===d.base&&local.doc.markdown!==r.markdown?local:null)
 }
 const abre=async slug=>{const x=await acha(t,'records',{slug,atual:'True'});x&&!x.critical?open(x.id):warn('Este documento não está disponível.')}
 async function closeTab(key,semPerguntar){
  const x=tabs.find(y=>y.key===key)
  if(!semPerguntar&&x.doc.markdown!==x.saved&&!await confirmar({titulo:'Fechar o documento?',texto:'Ele tem alterações que você não enviou. O rascunho continua guardado neste navegador.',botao:'Fechar documento'}))return
  const rest=tabs.filter(y=>y.key!==key);setTabs(rest.length?rest:[{key:'novo',doc:blank,saved:''}]);if(cur===key)switchTo(rest[0]?.key||'novo')
 }
 function newDoc(){setTabs(ts=>ts.some(x=>x.key==='novo')?ts:[...ts,{key:'novo',doc:blank,saved:''}]);switchTo('novo')}
 async function follow(path){
  const anexo=path.startsWith('anexos/')&&doc.files[path.slice(7)];if(anexo)return baixar(anexo,path.slice(7))
  const x=await acha(t,'records',{slug:path.split('#')[0].slice(0,-3),status:'Publicado'}).catch(()=>null)
  x?open(x.id):warn('Referência indisponível.')
 }
 async function upload(list){
  const files=[...(list||[])];if(!files.length)return
  if(files.some(f=>f.size>160000))return warn('Cada arquivo pode ter até 160 KB.')
  const mds=files.filter(f=>f.name.endsWith('.md'))
  if(files.length===1&&files[0].name.endsWith('.zip'))return send('import',{zip:await encode(files[0])})
  if(mds.length>1)return warn((await send('import-md',{folder:doc.folder||'Importados',items:await Promise.all(mds.map(async f=>({name:f.name,markdown:await f.text()})))}))?`${mds.length} arquivos em revisão.`:'')
  const f=files[0]
  if(f.name.endsWith('.md'))return change({slug:f.name.slice(0,-3).toLowerCase().replace(/[^a-z0-9-]/g,'-'),markdown:await f.text(),external:true})
  // Imagem grande é reduzida aqui mesmo; os outros tipos precisam caber.
  if(f.size>60000&&!/\.png$/i.test(f.name))return warn('Um anexo pode ter até 60 KB.')
  try{const dado=f.size>60000?await reduzir(f,60000):await encode(f);patchDoc(d=>({files:{...d.files,[f.name]:dado}}))}catch(e){warn(e.message)}
 }
 async function save(e){
  e.preventDefault()
  if(busy)return;wait(true);let r;try{r=await send('draft',{document:Object.fromEntries(FIELDS.map(k=>[k,doc[k]])),external:!!doc.external,base:doc.base||0,...(doc.restored?{restored:doc.restored}:{})})}finally{wait(false)}
  if(!r){
   const top=await acha(t,'records',{slug:doc.slug,atual:'True'},true).catch(()=>null)
   if(top&&!top.critical&&top.revision>(doc.base||0)){const novo=await ask('open',{id:top.id});if(novo){setConflito(novo);return warn('Não salvo: há uma versão mais nova. Compare antes de enviar.')}}
   return warn('Não salvo: confira a mensagem acima. Seu rascunho foi preservado.')
  }
  store.del(prefix+'rascunho:'+(doc.slug||'novo'));store.del(prefix+'rascunho:novo')
  const key=doc.slug;setTabs(ts=>[...ts.filter(x=>x.key!==key&&x.key!==cur),{key,doc:{...doc,id:r.id,revision:r.revision,status:'Revisão',owner:data.person,base:r.revision,restored:undefined},saved:doc.markdown}])
  setCur(key);warn(`Versão v${r.revision} enviada para revisão independente.`)
 }
 // Seguir com o próprio texto passa a valer sobre a versão mais nova; a outra continua no histórico.
 function resolve(deles){
  patchTab({doc:{...doc,...(deles?{markdown:conflito.markdown,files:conflito.files}:{}),id:conflito.id,revision:conflito.revision,status:conflito.status,owner:conflito.owner,base:conflito.revision},saved:conflito.markdown})
  setConflito(null);warn(deles?`Texto da v${conflito.revision} carregado.`:`Seu texto continua aqui. Ao enviar, ele vira uma versão nova depois da v${conflito.revision}.`)
 }
 function onScroll(e){
  if(!sync||mode!=='Lado a lado'||!preview.current)return
  preview.current.scrollTop=e.scrollTop/Math.max(1,e.scrollHeight-e.clientHeight)*(preview.current.scrollHeight-preview.current.clientHeight)
 }
 async function exportAs(kind){
  if(kind==='MD')return baixar(doc.markdown,doc.slug+'.md',false,'text/markdown')
  const r=await ask({HTML:'export-html',PDF:'export-pdf',Pasta:'export-folder',ZIP:'export'}[kind],{id:doc.id});if(!r)return
  if(kind==='HTML')baixar(await paginaHtml(r),r.name,false,'text/html');else if(kind==='PDF')baixar(r.pdf,r.name,true,'application/pdf');else baixar(r.zip,(kind==='Pasta'?r.folder:doc.slug)+'.zip')
 }
 const toggleFull=()=>{if(document.fullscreenElement)document.exitFullscreen();else if(root.current?.requestFullscreen)root.current.requestFullscreen().catch(()=>setFull(f=>!f));else setFull(f=>!f)}
 const fav=x=>{const f=favorites.some(y=>y.slug===x.slug)?favorites.filter(y=>y.slug!==x.slug):[...favorites,{slug:x.slug,title:x.title}];setFavorites(f);store.set(prefix+'favoritas',f)}
 const slides=useMemo(()=>{const [,body]=frontMatter(doc.markdown||'');return body.split(/\n(?=#{1,2}\s)/).filter(x=>x.trim())},[doc.markdown])
 const editing=['Editar','Lado a lado'].includes(mode),palette=PAPEIS[papel],ragOf=doc.rag||{},mudaRag=p=>change({rag:{...ragOf,...p}}),desc=ragOf.base&&selected?.status==='Publicado'
 const comenta=async()=>setNotes((await ask('comments',{id:doc.id}))?.comments||[])
 return <section ref={root} className="estudio" data-cheia={full||undefined}>
 <h2>Biblioteca editorial · Markdown</h2>
 <p>Escreva manuais, regras e procedimentos. Outra pessoa revisa e publica, e só o que foi publicado chega aos agentes. {author?'Você escreve.':'Você revisa.'}</p>
 <Bloco titulo="Documentos" aberto={!doc.id}>
  {[['Favoritos',favorites],['Abertos há pouco',recent]].map(([n,l])=>l.length>0&&<Consulta key={n} titulo={`${n} (${l.length})`}><div className="acoes">{l.map(x=><Botao key={x.slug} type="button" onClick={()=>abre(x.slug)}>{x.title}</Botao>)}</div></Consulta>)}
  <Colecao de="records" fixos={{atual:'True'}} nome={['documento','documentos']} ordem="recentes" filtros={{folder:'Pasta',status:'Situação',kind:'Tipo'}} vazio={['Nenhum documento','Escreva o primeiro no editor abaixo.']} desenha={l=><ul className="ligados" aria-label="Documentos">{l.map(x=>{const f=favorites.some(y=>y.slug===x.slug);return <li key={x.id}><Botao type="button" className="link" aria-current={x.slug===doc.slug||undefined} disabled={x.critical} onClick={()=>open(x.id)}>{x.title} · v{x.revision} · {x.status}</Botao> <span>{x.folder}{x.tags?.length?' · '+x.tags.join(', '):''}{x.comments?` · ${x.comments} comentário(s)`:''}</span> <Botao type="button" aria-label={(f?'Desfavoritar ':'Favoritar ')+x.title} aria-pressed={f} onClick={()=>fav(x)}>{f?'★':'☆'}</Botao></li>})}</ul>}/>
  <Form send={ask} op={undefined} title="Procurar dentro dos textos" fazer={x=>ask('find',x)} depois={r=>setFound(r.found)}><Field name="q" label="Palavra dentro do documento" minLength={2} maxLength={80}/></Form>
  {found&&<ul aria-label="Resultados da busca">{found.length?found.map(x=><li key={x.id}><Botao type="button" className="link" onClick={()=>open(x.id)}>{x.title} v{x.revision} · {x.status}</Botao> {x.snippet}</li>):<li>Nada encontrado.</li>}</ul>}</Bloco>
 <div className="abas" role="group" aria-label="Documentos abertos">{tabs.map(x=><span key={x.key}><Botao type="button" aria-pressed={x.key===cur} onClick={()=>switchTo(x.key)}>{x.doc.title||'Novo'}{x.doc.markdown!==x.saved?' ●':''}</Botao><Botao type="button" aria-label={'Fechar '+(x.doc.title||'Novo')} onClick={()=>closeTab(x.key)}>×</Botao></span>)}{author&&<Botao type="button" onClick={newDoc}>Novo documento</Botao>}</div>
 <p>{doc.folder||'—'} › {doc.title||'Novo documento'}{selected?` · v${selected.revision} · ${selected.status}`:''}{doc.external?' · veio de fora: o texto não dá ordens aos agentes':''}{dirty&&<strong role="status"> ● Alterações pendentes</strong>}</p>
 <p role="status">{notice}</p>
 {recover&&<div role="alert">Rascunho de {dataHora(recover.at)} encontrado neste navegador. <Botao type="button" onClick={()=>{patchTab({doc:{...doc,...recover.doc,id:doc.id,base:recover.base}});setRecover(null);warn('Rascunho recuperado.')}}>Recuperar rascunho</Botao> <Botao type="button" onClick={()=>{store.del(prefix+'rascunho:'+(recover.doc.slug||'novo'));setRecover(null)}}>Descartar rascunho</Botao></div>}
 {!selected?.critical&&<form onSubmit={save}>
  <Bloco titulo="Dados do documento" aberto={!doc.id}><fieldset className="campos" disabled={!author}>
   <Campo rotulo="Identificador" obrigatorio ajuda="Letras minúsculas, números e hífen. Use ele para ligar um documento a outro.">{l=><Caixa {...l} required value={doc.slug} onChange={e=>change({slug:e.target.value})}/>}</Campo><Campo rotulo="Título editorial" obrigatorio>{l=><Caixa {...l} required value={doc.title} onChange={e=>change({title:e.target.value})}/>}</Campo><Campo rotulo="Pasta editorial">{l=><Caixa {...l} value={doc.folder} onChange={e=>change({folder:e.target.value})}/>}</Campo>
   <Campo rotulo="Prioridade editorial" ajuda="De 1 a 5. Maior vem primeiro para os agentes.">{l=><Caixa {...l} type="number" min="1" max="5" value={doc.priority} onChange={e=>change({priority:Number(e.target.value)})}/>}</Campo><Campo rotulo="Tipo documental">{l=><Selecao {...l} value={doc.kind} onChange={e=>change({kind:e.target.value})}>{data.kinds.map(k=><option key={k}>{k}</option>)}</Selecao>}</Campo><Varios key={'t'+cur} rotulo="Etiquetas" valor={doc.tags} mudar={tags=>change({tags})}/>
   <Botao type="button" disabled={!!doc.markdown} onClick={()=>change({markdown:data.templates[doc.kind]})}>Inserir modelo</Botao>
   {author&&<Campo rotulo="Importar MD (um ou vários), ZIP editorial ou anexar TXT, PNG, PDF">{l=><Caixa {...l} type="file" multiple accept=".md,.zip,.txt,.png,.pdf" onChange={e=>upload(e.target.files)}/>}</Campo>}</fieldset></Bloco>
  <Bloco titulo="Uso pelos agentes" aberto={false}><p>Só a versão publicada entra no conhecimento dos agentes.</p><fieldset className="campos" disabled={!author}>
   <Campo rotulo="Base de conhecimento">{l=><Selecao {...l} value={ragOf.base||''} onChange={e=>mudaRag({base:e.target.value})}><option value="">Não usar</option>{data.bases.map(b=><option key={b.alias} value={b.alias}>{b.name||b.alias}{b.active?'':' (inativa)'}</option>)}</Selecao>}</Campo>
   <p className="ajuda">Quais agentes, setores e processos consultam o documento se decide na base. {ragOf.base&&<Elo para={rotaDe('Conhecimento · RAG',ragOf.base)+'?ver=usa'}>Ver quem usa esta base</Elo>}</p>
   <Campo rotulo="Classificação">{l=><Selecao {...l} value={ragOf.classification||'Interno'} onChange={e=>mudaRag({classification:e.target.value})}>{data.classes.map(k=><option key={k}>{k}</option>)}</Selecao>}</Campo><label><Caixa type="checkbox" checked={!!ragOf.mandatory} onChange={e=>mudaRag({mandatory:e.target.checked})}/> Obrigatório em toda tarefa</label></fieldset></Bloco>
  <div className="conteudo-acoes"><span role="group" aria-label="Modo de exibição">{modos.map(m=><Botao key={m} type="button" aria-pressed={mode===m} onClick={()=>{setMode(m);setSlide(0)}}>{m}</Botao>)}</span><Botao type="button" onClick={toggleFull} aria-pressed={full}>{full?'Sair da tela cheia':'Tela cheia'}</Botao></div>
  <Consulta titulo="Ajustes de leitura"><div className="consulta"><Campo rotulo="Papel da prévia">{l=><Selecao {...l} value={papel} onChange={e=>setPapel(e.target.value)}>{Object.keys(PAPEIS).map(k=><option key={k}>{k}</option>)}</Selecao>}</Campo><label>Largura do editor<Caixa type="range" min="25" max="75" value={width} onChange={e=>setWidth(+e.target.value)}/></label><label><Caixa type="checkbox" checked={sync} onChange={e=>setSync(e.target.checked)}/> Rolar editor e prévia juntos</label></div></Consulta>
  {conflito&&<section className="conflito" role="alert" aria-label="Conflito de versão" tabIndex={-1} ref={e=>e&&!e.dataset.visto&&(e.dataset.visto=1,e.focus())}><h3>Outra pessoa salvou uma versão mais nova</h3><p>{conflito.owner} salvou a v{conflito.revision} enquanto você escrevia. Nada foi perdido: compare os dois textos e escolha.</p>
   <Diferenca de={doc.markdown} para={conflito.markdown} nomes={['O seu texto',`A v${conflito.revision}, de ${conflito.owner}`]}/>
   <div className="acoes"><Botao type="button" className="principal" onClick={()=>resolve(false)}>Continuar com o meu texto</Botao><Botao type="button" onClick={()=>resolve(true)}>Usar o texto da v{conflito.revision}</Botao></div></section>}
  <div className={mode==='Lado a lado'?'dupla':undefined} data-parte="" style={{'--parte':width+'%'}}>
   {author&&<div hidden={!editing}>{tabs.map(x=><div key={x.key} hidden={x.key!==cur}><Escrever rotulo="Markdown" valor={x.doc.markdown} mudar={markdown=>patchDoc({markdown},x.key)} arquivos={x.doc.files} mudarArquivos={f=>patchDoc(d=>({files:f(d.files||{})}),x.key)} sugestoes={suggestions} max={16000} previa={false} modelo={x.doc.kind==='Skill'?'habilidade':x.doc.kind==='Personalidade'?'instrucao':x.doc.kind.toLowerCase()} estado={busy&&x.key===cur?'Salvando':x.doc.markdown===x.saved?(x.doc.id?'Salvo':''):'Não salvo'} aoRolar={onScroll}/></div>)}</div>}
   {mode==='Apresentação'?<div role="group" aria-label="Apresentação" aria-roledescription="apresentação" tabIndex={0} className="slides" onKeyDown={e=>{if(e.key==='ArrowRight')setSlide(s=>Math.min(slides.length-1,s+1));if(e.key==='ArrowLeft')setSlide(s=>Math.max(0,s-1))}}>
     <Preview value={slides[slide]||''} files={doc.files} follow={follow} style={palette} label={`Slide ${slide+1} de ${slides.length}`}/><p><Botao type="button" disabled={slide<=0} onClick={()=>setSlide(slide-1)}>Anterior</Botao> {slide+1} de {slides.length} <Botao type="button" disabled={slide>=slides.length-1} onClick={()=>setSlide(slide+1)}>Próximo</Botao></p></div>
   :mode!=='Editar'&&<Preview value={doc.markdown} files={doc.files} follow={follow} innerRef={preview} style={{...palette,...(mode==='Lado a lado'?{maxHeight:'65vh',overflow:'auto'}:mode==='Leitura'?{maxWidth:'72ch',margin:'auto'}:{})}}/>}</div>
  {Object.keys(doc.files||{}).length>0&&<p>Anexos: {Object.keys(doc.files).join(', ')}</p>}
  {author&&<Botao className="principal">Enviar para revisão</Botao>}</form>}
 {desc&&<section aria-label="Conferir no conhecimento"><h3>Conferir no conhecimento</h3><div className="acoes"><Botao type="button" onClick={async()=>setRag(await ask('fragments',{id:doc.id}))}>Ver trechos guardados</Botao>{!author&&<Ato op="reindex" args={{id:doc.id}}>Reindexar</Ato>}</div>
  <Form send={ask} title="Testar recuperação" fazer={x=>ask('rag-test',{id:doc.id,...x})} depois={setRag}><Field name="question" label="Pergunta de teste"/></Form>
  {rag&&<div role="status" aria-label="Resultado da busca no conhecimento">{'indexed' in rag&&<p>{rag.indexed?`Guardado: md:${doc.slug} v${rag.version} em ${data.bases.find(b=>b.alias===rag.alias)?.name||rag.alias}`:'Ainda não foi para o conhecimento'+(rag.status?' ('+rag.status+')':'')}</p>}{(rag.parts||[]).map((p,i)=><blockquote key={i}><strong>{p.section}</strong> {p.text}</blockquote>)}
   {rag.cited&&(rag.cited.length?<ul>{rag.cited.map((h,i)=><li key={i}>Citação: {h.source} v{h.version} · {h.section} · nota {h.score}</li>)}</ul>:<p>A busca não trouxe este documento.</p>)}</div>}</section>}
 {selected&&<section aria-label="Versão aberta"><h3>Versão aberta</h3><p>v{selected.revision} · {selected.status} · escrita por {selected.owner} em {dataHora(selected.created)} · {selected.reviewer?'revisão de '+selected.reviewer:'Revisão pendente'}</p><Autoria session={t.session} tipo="Documentos" id={doc.slug}/>
  <div className="acoes">{!author&&selected.status==='Revisão'&&<Ato op="approve" args={{id:doc.id}} principal>Aprovar e publicar</Ato>}{!author&&selected.status==='Publicado'&&<Ato op="archive" args={{id:doc.id}} confirma="O documento sai do conhecimento dos agentes.">Arquivar</Ato>}
   {!author&&['Publicado','Histórico'].includes(selected.status)&&<><Ato op="revoke" args={{id:doc.id,critical:false}} perigo confirma="Esta versão deixa de valer. O histórico continua guardado." depois={()=>closeTab(cur,true)}>Revogar</Ato><Ato op="revoke" args={{id:doc.id,critical:true}} perigo confirma="Ninguém mais consegue abrir esta versão. Use quando o conteúdo é perigoso." depois={()=>closeTab(cur,true)}>Bloqueio crítico</Ato></>}</div>
  <div role="group" aria-label="Exportar" className="acoes">{['MD','HTML','PDF','ZIP','Pasta'].map(k=><Botao type="button" key={k} disabled={k!=='MD'&&selected.status!=='Publicado'} onClick={()=>exportAs(k)}>{k==='Pasta'?'Exportar pasta em ZIP':'Exportar '+k}</Botao>)}</div>
  <Consulta titulo="Versões deste documento"><Colecao de="records" fixos={{slug:doc.slug}} nome={['versão','versões']} ordem="recentes" desenha={l=><ul className="ligados">{l.map(x=><li key={x.id}><span>v{x.revision} · {x.status} · {x.owner} · {dataHora(x.created)}{x.restored?` · recuperada da v${x.restored}`:''}</span>
   {x.id!==doc.id&&!x.critical&&<> <Botao type="button" onClick={async()=>setDiff((await ask('compare',{id:doc.id,other:x.id}))?.diff||'Sem diferenças')}>Comparar com v{x.revision}</Botao>{author&&<> <Botao type="button" onClick={async()=>{const r=await ask('open',{id:x.id});if(r){change({markdown:r.markdown,restored:x.revision});warn(`Texto da v${x.revision} carregado. Envie para revisão para criar uma versão nova.`)}}}>Recuperar v{x.revision} como nova versão</Botao></>}</>}</li>)}</ul>}/>{diff&&<pre aria-label="Comparação" tabIndex={0}>{diff}</pre>}</Consulta>
  <details onToggle={e=>{if(e.currentTarget.open&&!notes)comenta()}}><summary>Comentários ({selected.comments||0})</summary>{(notes||[]).map(n=><div key={n.id}><p><strong>{n.author}</strong> · v{n.revision} · {dataHora(n.created)}</p><Preview value={n.comment} label={'Comentário de '+n.author} indice={false}/></div>)}
   <Form op="comment" send={send} title="Comentar" extra={{id:doc.id}} limpa depois={comenta}><Field name="text" label="Novo comentário" type="markdown" compacta maxLength={2000}/></Form></details></section>}
 <Colecao de="activities" nome={['trabalho','trabalhos']} titulo="Trabalhos que citaram documentos" vazio={['Nenhuma citação','Quando um agente usar um documento, aparece aqui.']} desenha={l=><ul className="ligados">{l.map(a=><li key={a.id}><span>Trabalho {a.id}</span> {a.citations.map(x=><Botao type="button" className="link" key={x.id} disabled={x.blocked} onClick={()=>open(x.id)}>{x.slug} v{x.revision}{x.blocked?' · bloqueada':''}</Botao>)}</li>)}</ul>}/>
 </section>
}
