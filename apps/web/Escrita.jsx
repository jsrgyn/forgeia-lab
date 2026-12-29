// Editor de texto da plataforma: modo Visual (Milkdown) e modo Markdown (CodeMirror) sobre o mesmo texto.
import './escrita.css'
import React,{useEffect,useId,useMemo,useRef,useState} from 'react'
import {Botao,Caixa,Selecao} from './componentes/base.jsx'
import {createRoot} from 'react-dom/client'
import {Editor,commandsCtx,defaultValueCtx,editorViewCtx,editorViewOptionsCtx,markdownSourceKey,parserCtx,preserveSourceCtx,remarkStringifyOptionsCtx,rootCtx,schemaCtx,serializerCtx,sourceParserCtx} from '@milkdown/core'
import {codeBlockSchema,commonmark,createCodeBlockCommand,htmlSchema,imageSchema,inlineCodeSchema,insertHrCommand,insertImageCommand,remarkPreserveEmptyLinePlugin,remarkUnsupportedPlugin,removeLinkCommand,setLinkCommand,toggleBlockquoteCommand,toggleBulletListCommand,toggleEmphasisCommand,toggleInlineCodeCommand,toggleOrderedListCommand,toggleStrongCommand,turnIntoTextCommand,updateCodeBlockLanguageCommand,updateImageCommand,wrapInHeadingCommand} from '@milkdown/preset-commonmark'
import {addColAfterCommand,addColBeforeCommand,addRowAfterCommand,addRowBeforeCommand,exitTable,getGfmFormat,gfm,insertTableCommand,setAlignCommand,taskCheckboxPlugin,toggleStrikethroughCommand,toggleTaskListCommand} from '@milkdown/preset-gfm'
import {history,redoCommand,undoCommand} from '@milkdown/plugin-history'
import {$prose,$view,getMarkdown} from '@milkdown/utils'
import {NodeSelection,Plugin,TextSelection} from '@milkdown/prose/state'
import {Fragment,Slice} from '@milkdown/prose/model'
import {deleteColumn,deleteRow,deleteTable,isInTable,selectedRect} from '@milkdown/prose/tables'
import {exitCode} from '@milkdown/prose/commands'
import {gapCursor} from '@milkdown/prose/gapcursor'
import {CodeEditor,commands as naFonte,insert,linePrefix,wrap} from './Markdown84.jsx'
import {Mermaid,PNG,Preview,contar} from './Markdown.jsx'
import {frontMatter,partes,sentido} from './arvore.js'
import {limparHtml,limparInterno,reduzir} from './colar.js'
import {guardarRascunho,lerRascunho,tirarRascunho} from './rascunhos.js'
import {confirmar} from './Dialogo.jsx'
import modelos from './conteudo/modelos-texto.json'

const LIMITE=60000,MODO='forgeia.editor.modo',LINGUAGENS=['bash','css','html','java','javascript','json','jsx','markdown','mermaid','python','sql','text','typescript','yaml']
const DIAGRAMA='graph TD\nA[Início] --> B[Fim]',TABELA='\n| Coluna 1 | Coluna 2 |\n| --- | --- |\n|  |  |\n'
export const enderecoAceito=h=>/^(https?:\/\/|mailto:)[^\s<>"()]{3,300}$/i.test(h)||/^#[\p{L}\p{N}_-]{1,60}$/u.test(h)||/^[a-z][a-z0-9-]{1,39}\.md(#[\p{L}\p{N}_-]+)?$/u.test(h)||/^anexos\/[\w-]{1,40}\.(txt|png|pdf)$/i.test(h)

// ---------- Modo Visual ----------
const imagemGuardada=imageSchema.extendSchema(antes=>ctx=>({...antes(ctx),
 parseDOM:[{tag:'span[data-imagem]',getAttrs:d=>({src:d.getAttribute('data-imagem')||'',alt:d.getAttribute('data-alt')||'',title:d.getAttribute('data-titulo')||''})}],
 // Nunca cria <img>: quem desenha é a vista abaixo, só com anexo do próprio documento.
 toDOM:n=>['span',{'data-imagem':n.attrs.src,'data-alt':n.attrs.alt,'data-titulo':n.attrs.title}]}))
// Quem liga o código e digita espera a palavra inteira em código, não só a primeira letra.
const codigoContinuo=inlineCodeSchema.extendSchema(antes=>ctx=>({...antes(ctx),inclusive:true}))
const semVazias=new Set([remarkPreserveEmptyLinePlugin].flat())

function Visual({corpo,mudar,rotulo,id,descrito,invalido,api,arquivos,recebe,aoEstado,aoPerder,tecla,aoMenu,dizer}){
 const casa=useRef(null),ed=useRef(null),ultimo=useRef(corpo),abrindo=useRef(true),vistas=useRef(new Set()),vivo=useRef({});vivo.current={mudar,arquivos,recebe,aoEstado,aoPerder,tecla,aoMenu,dizer}
 const ctxDe=()=>ed.current?.ctx
 function confereSentido(ctx,md){
  try{const {doc}=ctx.get(sourceParserCtx)(md);return sentido(md)===sentido(ctx.get(serializerCtx)(doc))}catch{return false}
 }
 function carrega(ctx,md){
  const view=ctx.get(editorViewCtx),{doc,source}=ctx.get(sourceParserCtx)(md)
  // O acerto que o editor faz sozinho ao abrir, como completar células de uma tabela torta, não conta como mudança da pessoa.
  ultimo.current=md;abrindo.current=true
  try{view.dispatch(view.state.tr.replace(0,view.state.doc.content.size,new Slice(doc.content,0,0)).setMeta(markdownSourceKey,{source}))}finally{abrindo.current=false}
  vivo.current.aoPerder(!confereSentido(ctx,md))
 }
 useEffect(()=>{
  let morto=false
  const acompanha=$prose(ctx=>new Plugin({
   view:()=>({update(view,antes){
    if(view.state.doc!==antes.doc){const md=getMarkdown()(ctx);if(md!==ultimo.current){ultimo.current=md;if(!abrindo.current)vivo.current.mudar(md)}}
    diz(ctx,view)
   }}),
   props:{
    handleDOMEvents:{drop:(view,e)=>{const f=[...(e.dataTransfer?.files||[])];if(!f.length)return false;e.preventDefault();const p=view.posAtCoords({left:e.clientX,top:e.clientY});if(p)view.dispatch(view.state.tr.setSelection(TextSelection.near(view.state.doc.resolve(p.pos))));vivo.current.recebe.soltos(f);return true},blur:()=>{vivo.current.aoMenu(null);return false}},
    transformPastedHTML:html=>{
     if(/data-pm-slice/.test(html))return limparInterno(html)
     const r=limparHtml(html,vivo.current.recebe.embutida)
     if(r.imagens||r.ativos)vivo.current.dizer([r.imagens&&(r.imagens>1?`${r.imagens} imagens de fora não entraram`:'Uma imagem de fora não entrou'),r.ativos&&'O trecho que executa algo foi retirado'].filter(Boolean).join('. ')+'.')
     return r.html
    },
    // O que vem de outro lugar passa pela regra do documento depois de lido, seja qual for o formato.
    transformPasted(s,view){const c=depura(s.content,ctx.get(schemaCtx));return isInTable(view.state)&&!temCelula(c)?numaCelula(c,ctx.get(schemaCtx)):new Slice(c,s.openStart,s.openEnd)},
    // Depois de uma tabela ou de um bloco de código no fim do texto, a seta para baixo ou um toque no espaço vazio abrem um parágrafo.
    handleKeyDown(view,e){
     if(vivo.current.tecla(e))return true
     if(e.key!=='ArrowDown'||e.shiftKey||e.altKey||e.ctrlKey||e.metaKey)return false
     const {doc,selection:{$from,empty}}=view.state,fim=$from.depth>0&&$from.index(0)===doc.childCount-1
     if(!empty||!fim||!fechaTexto(doc.lastChild))return false
     if(isInTable(view.state)){const q=selectedRect(view.state);if(q.bottom<q.map.height)return false}
     else if($from.parent.textBetween($from.parentOffset,$from.parent.content.size).includes('\n'))return false
     return paragrafoNoFim(view)
    },
    handleClick(view,_,e){const u=view.dom.lastElementChild;return view.editable&&!!u&&fechaTexto(view.state.doc.lastChild)&&e.clientY>u.getBoundingClientRect().bottom&&paragrafoNoFim(view)},
    clipboardTextSerializer(s){
     let simples=true;s.content.descendants(n=>{if(n.marks.length||!['paragraph','text'].includes(n.type.name))simples=false})
     const doc=!simples&&ctx.get(schemaCtx).topNodeType.createAndFill(null,s.content)
     return doc?ctx.get(serializerCtx)(doc).trimEnd():s.content.textBetween(0,s.content.size,'\n\n','\n')
    }
   }}))
  const desenhaImagem=$view(imagemGuardada.node,()=>n=>{
   const dom=document.createElement('span');dom.className='escrita-imagem';dom.contentEditable='false';let no=n
   const pinta=()=>{const nome=PNG.exec(no.attrs.src)?.[1],dado=nome&&vivo.current.arquivos?.[nome];dom.replaceChildren();if(dado){const i=document.createElement('img');i.src='data:image/png;base64,'+dado;i.alt=no.attrs.alt||'Imagem sem descrição';dom.append(i)}else dom.textContent=`[imagem bloqueada: ${no.attrs.alt||no.attrs.src}]`;if(!no.attrs.alt)dom.dataset.falta='';else delete dom.dataset.falta}
   pinta();vistas.current.add(pinta)
   return {dom,update:x=>{if(x.type!==no.type)return false;no=x;pinta();return true},selectNode:()=>dom.classList.add('ProseMirror-selectednode'),deselectNode:()=>dom.classList.remove('ProseMirror-selectednode'),destroy:()=>vistas.current.delete(pinta),ignoreMutation:()=>true}
  })
  const desenhaHtml=$view(htmlSchema.node,()=>n=>{const dom=document.createElement('span');dom.className='escrita-etiqueta';dom.title='Etiqueta HTML: fica guardada como texto e não é executada';dom.textContent=n.attrs.value;return {dom}})
  const desenhaCodigo=$view(codeBlockSchema.node,()=>n=>{
   const dom=document.createElement('div'),pre=dom.appendChild(document.createElement('pre')),contentDOM=pre.appendChild(document.createElement('code')),fig=document.createElement('figure');let raiz=null,visto=null
   dom.className='escrita-codigo';fig.contentEditable='false'
   const pinta=x=>{dom.dataset.linguagem=x.attrs.language||'texto';const d=x.attrs.language==='mermaid'?x.textContent:null;if(d===visto)return;visto=d;if(d===null){raiz?.unmount();raiz=null;fig.remove();return}if(!raiz){dom.append(fig);raiz=createRoot(fig)}raiz.render(<Mermaid src={d}/>)}
   pinta(n)
   return {dom,contentDOM,update:x=>{if(x.type!==n.type)return false;pinta(x);return true},ignoreMutation:m=>!contentDOM.contains(m.target),destroy:()=>{const r=raiz;raiz=null;if(r)setTimeout(()=>r.unmount())}}
  })
  const diz=(ctx,view)=>{
   const s=view.state,f=getGfmFormat(ctx,s),{$from,empty}=s.selection,t={formato:f,tabela:null,codigo:null,imagem:null}
   if(isInTable(s))try{const r=selectedRect(s);t.tabela={topo:r.top===0,linhas:r.map.height,colunas:r.map.width}}catch{}
   if(f.block==='code_block'&&$from.parent.type.name==='code_block')t.codigo={pos:$from.before(),linguagem:$from.parent.attrs.language}
   if(s.selection instanceof NodeSelection&&s.selection.node.type.name==='image')t.imagem={pos:$from.pos,...s.selection.node.attrs}
   t.selecao=empty?'':s.doc.textBetween(s.selection.from,s.selection.to,' ')
   vivo.current.aoEstado(t)
   const m=empty&&$from.parent.type.name==='paragraph'&&view.hasFocus()&&$from.parent.textBetween(0,$from.parentOffset,'\n','\ufffc').match(/(?:^|\s)\/([\p{L}\d ]{0,20})$/u)
   if(!m)return vivo.current.aoMenu(null)
   const de=$from.pos-m[1].length-1,c=view.coordsAtPos(de),b=casa.current.getBoundingClientRect()
   vivo.current.aoMenu({q:m[1],de,ate:$from.pos,x:Math.max(0,Math.min(c.left-b.left,b.width-260)),y:c.bottom-b.top+4})
  }
  const e=Editor.make().config(ctx=>{
   ctx.set(rootCtx,casa.current);ctx.set(defaultValueCtx,ultimo.current);ctx.set(preserveSourceCtx,true)
   ctx.update(remarkStringifyOptionsCtx,o=>({...o,handlers:{...o.handlers,text:(n,...r)=>o.handlers.text(n,...r).replace(/(?<=[\p{L}\p{N}])\\_(?=[\p{L}\p{N}_])/gu,'_')},bullet:'-',emphasis:'*',strong:'*',rule:'-',fences:true,listItemIndent:'one',incrementListMarker:true}))
   // Na própria tela, e não em um complemento, para valer antes das regras de tabela do editor.
   ctx.update(editorViewOptionsCtx,o=>({...o,
    handlePaste(view,e,trecho){
     const d=e.clipboardData;if(!d)return false
     const imagens=[...d.files].filter(f=>f.type.startsWith('image/')),html=d.getData('text/html'),texto=d.getData('text/plain')
     if(imagens.length&&!texto.trim()&&!/<(p|td|li|h\d)\b/i.test(html)){vivo.current.recebe.imagens(imagens);return true}
     if(html&&isInTable(view.state)&&!temCelula(trecho.content)){view.dispatch(view.state.tr.replaceSelection(trecho).scrollIntoView().setMeta('paste',true));return true}
     if(html||!texto||view.state.selection.$from.parent.type.spec.code||view.input?.shiftKey)return false
     let doc;try{doc=ctx.get(parserCtx)(texto.replace(/\r\n?/g,'\n'))}catch{return false}
     const c=depura(doc.content,ctx.get(schemaCtx)),um=c.childCount===1&&c.firstChild.type.name==='paragraph'
     if(isInTable(view.state)&&!temCelula(c)){view.dispatch(view.state.tr.replaceSelection(numaCelula(c,ctx.get(schemaCtx))).scrollIntoView().setMeta('paste',true));return true}
     view.dispatch(view.state.tr.replaceSelection(um?Slice.maxOpen(c):new Slice(c,0,0)).scrollIntoView().setMeta('paste',true));return true
    },
    attributes:{...(id?{id}:{}),'aria-label':rotulo,'aria-multiline':'true','aria-haspopup':'listbox',class:'escrita-texto',spellcheck:'true',lang:'pt-BR'}}))
  }).use(commonmark.filter(p=>!semVazias.has(p))).use(imagemGuardada).use(codigoContinuo).use(gfm).use(history).use(taskCheckboxPlugin).use($prose(()=>gapCursor())).use(acompanha).use(desenhaImagem).use(desenhaHtml).use(desenhaCodigo).use(remarkUnsupportedPlugin)
  e.create().then(()=>{
   if(morto)return void e.destroy()
   ed.current=e;const ctx=e.ctx,view=ctx.get(editorViewCtx)
   api.current={
    ctx,view,
    faz:(c,v)=>{ctx.get(commandsCtx).call(c.key,v);view.focus()},
    roda:c=>{c(view.state,view.dispatch,view);view.focus()},
    formato:()=>getGfmFormat(ctx),
    apaga:(de,ate)=>view.dispatch(view.state.tr.delete(de,ate)),
    imagem:(src,alt)=>{const no=ctx.get(schemaCtx).nodes.image.create({src,alt,title:''}),tr=view.state.tr.replaceSelectionWith(no,false);let p=-1;tr.doc.descendants((n,x)=>{if(n.type.name==='image'&&n.attrs.src===src)p=x});if(p>=0)tr.setSelection(NodeSelection.create(tr.doc,p));view.dispatch(tr.scrollIntoView())},
    tiraImagem:src=>{const ps=[];view.state.doc.descendants((n,p)=>{if(n.type.name==='image'&&n.attrs.src===src)ps.push(p)});if(ps.length){const tr=view.state.tr;ps.reverse().forEach(p=>tr.delete(p,p+1));view.dispatch(tr)}},
    foca:()=>view.focus()
   }
   if(descrito)view.dom.setAttribute('aria-describedby',descrito)
   if(corpoRef.current!==corpoNo.current)carrega(ctx,corpoRef.current);else vivo.current.aoPerder(!confereSentido(ctx,corpoNo.current))
   abrindo.current=false;diz(ctx,view)
  }).catch(()=>{if(!morto)vivo.current.aoPerder('falhou')})
  return ()=>{morto=true;api.current=null;if(ed.current){ed.current=null;e.destroy()}}
 },[])
 const corpoRef=useRef(corpo),corpoNo=useRef(corpo);corpoRef.current=corpo
 useEffect(()=>{const c=ctxDe();if(c&&corpo!==ultimo.current)try{carrega(c,corpo)}catch{vivo.current.aoPerder('falhou')}},[corpo])
 useEffect(()=>{vistas.current.forEach(f=>f())},[arquivos])
 useEffect(()=>{const d=api.current?.view.dom;if(d)invalido?d.setAttribute('aria-invalid','true'):d.removeAttribute('aria-invalid')},[invalido])
 return <div ref={casa}/>
}
const fechaTexto=n=>['table','code_block'].includes(n?.type.name)
function paragrafoNoFim(view){const {state:s}=view,p=s.doc.content.size,tr=s.tr.insert(p,s.schema.nodes.paragraph.create());view.dispatch(tr.setSelection(TextSelection.create(tr.doc,p+1)).scrollIntoView());return true}
const temCelula=c=>{let t=false;c.descendants(n=>{if(n.type.name.startsWith('table'))t=true});return t}
/** Uma célula guarda uma linha só: os parágrafos colados viram um texto corrido, em vez de abrir colunas novas. */
function numaCelula(c,schema){
 const r=[];c.descendants(n=>{if(!n.isTextblock)return true;if(r.length&&n.content.size)r.push(schema.text(' '));if(n.type.spec.code)n.textContent&&r.push(schema.text(n.textContent.replace(/\s*\n\s*/g,' ')));else n.content.forEach(x=>r.push(x));return false})
 if(!r.length)c.forEach(x=>x.isInline&&r.push(x))
 return new Slice(Fragment.from(r),0,0)
}
/** Tira do trecho colado a imagem de fora e a ligação com endereço que a plataforma não aceita. O texto fica. */
function depura(frag,schema){
 const r=[]
 frag.forEach(n=>{
  if(n.type.name==='image'&&!PNG.test(n.attrs.src)){r.push(schema.text(`[imagem retirada${n.attrs.alt?': '+n.attrs.alt:''}]`));return}
  const m=n.marks.filter(x=>x.type.name!=='link'||enderecoAceito(x.attrs.href)||/^https?:\/\/[^\s<>"]{3,300}$/i.test(x.attrs.href)),x=m.length===n.marks.length?n:n.mark(m)
  r.push(x.isLeaf?x:x.copy(depura(x.content,schema)))
 })
 return Fragment.from(r)
}

// ---------- Barra ----------
const tira=t=>t.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
function Barra({nome,botoes,compacta}){
 const [em,ir]=useState(0),caixa=useRef(null),vivos=botoes.map((b,i)=>b.fora?-1:i).filter(i=>i>=0),foco=vivos.includes(em)?em:vivos[0]
 function tecla(e){
  const p=vivos.indexOf(foco),n=e.key==='ArrowRight'?vivos[(p+1)%vivos.length]:e.key==='ArrowLeft'?vivos[(p+vivos.length-1)%vivos.length]:e.key==='Home'?vivos[0]:e.key==='End'?vivos.at(-1):null
  if(n===null)return;e.preventDefault();ir(n);caixa.current.children[n].focus()
 }
 return <div role="toolbar" aria-label={nome} className="escrita-barra" data-compacta={compacta||undefined} ref={caixa} onKeyDown={tecla}>{botoes.map((b,i)=><Botao key={b.nome} type="button" tabIndex={i===foco?0:-1} disabled={b.fora} aria-pressed={b.ligado} title={b.dica} aria-keyshortcuts={b.atalho} onFocus={()=>ir(i)} onMouseDown={e=>e.preventDefault()} onClick={b.faz}>{b.nome}</Botao>)}</div>
}
const naLinha=f=>({onKeyDown:e=>{if(e.key==='Enter'){e.preventDefault();e.stopPropagation();f()}}})
function PainelLink({atual,texto,sugestoes,aplica,tirar,fecha}){
 const [h,setH]=useState(atual||''),[t,setT]=useState(texto||''),[erro,fail]=useState(''),i=useId(),faz=()=>{const x=h.trim();enderecoAceito(x)?aplica(x,t.trim()||texto||x):fail('Use um endereço https://, o nome de um documento terminado em .md ou #titulo desta página.')}
 return <div className="escrita-painel" role="group" aria-label="Link" onKeyDown={e=>{if(e.key==='Escape'){e.stopPropagation();fecha()}}}><label>Endereço do link<Caixa autoFocus value={h} list={i} aria-invalid={erro?true:undefined} aria-describedby={erro?i+'e':undefined} onChange={e=>{setH(e.target.value);fail('')}} {...naLinha(faz)}/></label><datalist id={i}>{(sugestoes||[]).map(s=><option key={s} value={s}/>)}</datalist>
  {!atual&&<label>Texto que aparece<Caixa value={t} onChange={e=>setT(e.target.value)} {...naLinha(faz)}/></label>}<span className="acoes"><Botao type="button" onClick={faz}>Aplicar link</Botao>{atual&&<Botao type="button" onClick={tirar}>Tirar link</Botao>}<Botao type="button" onClick={fecha}>Fechar</Botao></span>{erro&&<p className="erro" id={i+'e'} role="alert">{erro}</p>}</div>
}
function PainelImagem({aplica,fecha}){
 const [alt,setAlt]=useState(''),[f,setF]=useState(null),[erro,fail]=useState(''),faz=()=>!f?fail('Escolha um arquivo de imagem.'):!alt.trim()?fail('Descreva a imagem para quem não pode vê-la.'):aplica(f,alt.trim())
 return <div className="escrita-painel" role="group" aria-label="Imagem" onKeyDown={e=>{if(e.key==='Escape'){e.stopPropagation();fecha()}}}><label>Arquivo de imagem<Caixa autoFocus type="file" accept="image/png,image/jpeg,image/webp" onChange={e=>{setF(e.target.files[0]);fail('')}}/></label><label>Texto alternativo<Caixa value={alt} maxLength={120} onChange={e=>{setAlt(e.target.value);fail('')}} {...naLinha(faz)}/></label>
  <span className="acoes"><Botao type="button" onClick={faz}>Colocar imagem</Botao><Botao type="button" onClick={fecha}>Fechar</Botao></span>{erro&&<p className="erro" role="alert">{erro}</p>}</div>
}
function DescreveImagem({alt,muda}){
 const [v,set]=useState(alt);useEffect(()=>set(alt),[alt]);const faz=()=>muda(v.replace(/[\[\]\n]/g,' ').trim())
 return <div className="escrita-painel" role="group" aria-label="Imagem escolhida"><label>Texto alternativo<Caixa value={v} maxLength={120} placeholder="Descreva a imagem" onChange={e=>set(e.target.value)} {...naLinha(faz)}/></label><span className="acoes"><Botao type="button" onClick={faz}>Guardar descrição</Botao></span></div>
}

/* valor/mudar: o texto. arquivos e mudarArquivos(f): anexos; sem eles o campo não aceita imagem.
   rascunho: chave para recuperar texto não salvo. estado: 'Salvo', 'Salvando' ou 'Não salvo'; sem ele, compara com o inicial. */
export default function Escrita({valor='',mudar,rotulo='Texto',id,descrito,invalido,soLer,compacta,max,arquivos,mudarArquivos,sugestoes=[],seguir,rascunho,estado,inicial,modelo,previa=true,fonteRef,aoRolar,palavras=true,altura}){
 const [modo,setModo]=useState(()=>{try{return localStorage.getItem(MODO)==='Markdown'?'Markdown':'Visual'}catch{return 'Visual'}}),[t,setT]=useState(null),[painel,abre]=useState(''),[menu,setMenu]=useState(null),[em,mover]=useState(0),[aviso,dizer]=useState(''),[perde,setPerde]=useState(false),[achado,setAchado]=useState(null),[primeiro]=useState(inicial??valor)
 const api=useRef(null),fonte=useRef(null),arq=useRef(null),md=useRef(null),agora=useRef(valor),fechado=useRef(''),uid=useId();agora.current=valor
 if(fonteRef)fonteRef.current=fonte.current
 const {cabeca,corpo}=useMemo(()=>partes(valor),[valor]),visual=modo==='Visual',base=inicial??primeiro,situacao=estado||(valor===base?(valor?'Salvo':''):'Não salvo')
 const troca=v=>mudar(v),usaImagem=!!mudarArquivos
 function vaiPara(m){if(m!=='Prévia')try{localStorage.setItem(MODO,m)}catch{}setModo(m);setT(null);setMenu(null);abre('')}
 // Recuperação: oferece o que ficou para trás e guarda o que ainda não foi salvo.
 useEffect(()=>{if(!rascunho||soLer)return;const r=lerRascunho(rascunho);if(r?.texto&&r.texto!==valor)setAchado(r);else if(r)tirarRascunho(rascunho)},[rascunho])
 useEffect(()=>{if(!rascunho||soLer)return;if(valor===base){if(!achado)tirarRascunho(rascunho);return}const n=setTimeout(()=>guardarRascunho(rascunho,valor),400);return ()=>clearTimeout(n)},[valor,rascunho,base])
 useEffect(()=>{const f=md.current?.closest('form'),limpa=()=>rascunho&&tirarRascunho(rascunho);f?.addEventListener('texto-salvo',limpa);return ()=>f?.removeEventListener('texto-salvo',limpa)},[rascunho])
 // ---------- Imagens ----------
 const livre=(atual,quer)=>{let n=1,k=quer;while(k in atual)k=quer.replace(/\.png$/,`-${++n}.png`);return k}
 const reservados=useRef({})
 function reserva(){const k=livre({...arquivos,...reservados.current},'imagem.png');reservados.current[k]='';return k}
 async function guarda(nome,origem){
  try{const dado=await reduzir(origem,LIMITE);let coube=true;mudarArquivos(a=>{const novo={...a,[nome]:dado};coube=Object.keys(novo).length<=4&&Object.values(novo).join('').length<=165000;return coube?novo:a});if(!coube)throw Error('O documento já chegou ao limite de anexos: 4 arquivos ou 120 KB.')}
  catch(e){api.current?.tiraImagem('anexos/'+nome);dizer(e.message||'A imagem não pôde ser lida.')}
 }
 function poeImagem(arquivo,alt=''){
  if(!usaImagem)return dizer('Este campo guarda só texto. Coloque a imagem em um documento.')
  const nome=reserva(),src='anexos/'+nome
  if(api.current)api.current.imagem(src,alt);else insert(fonte.current,`![${alt||'Descreva a imagem'}](${src})`)
  guarda(nome,arquivo);dizer(alt?'':'Imagem guardada como anexo. Escreva a descrição dela.')
 }
 const recebe={imagens:l=>l.forEach(f=>poeImagem(f)),embutida:(src)=>{if(!usaImagem)return '';const n=reserva();setTimeout(()=>guarda(n,src));return 'anexos/'+n},soltos:l=>{const m=l.find(f=>/\.(md|markdown|txt)$/i.test(f.name));if(m)return abrir(m);const i=l.filter(f=>f.type.startsWith('image/'));i.length?i.forEach(f=>poeImagem(f)):dizer('Solte uma imagem ou um arquivo .md.')}}
 async function abrir(f){
  if(!f)return;if(f.size>200000)return dizer('O arquivo passa de 200 KB.')
  if(agora.current.trim()&&!await confirmar({titulo:'Trocar o texto pelo arquivo?',texto:'O texto atual do editor dá lugar ao conteúdo do arquivo.',botao:'Abrir arquivo'}))return
  const x=(await f.text()).replace(/^\ufeff/,'').replace(/\r\n?/g,'\n');troca(x);dizer(max&&x.length>max?`${f.name} aberto. Ele tem ${x.length} caracteres e o limite aqui é ${max}: divida o texto antes de salvar.`:`${f.name} aberto.`)
 }
 async function usaModelo(k){
  if(!k)return;if(agora.current.trim()&&!await confirmar({titulo:'Trocar o texto pelo modelo?',texto:'O texto atual do editor dá lugar ao modelo.',botao:'Usar modelo'}))return
  troca(modelos[k].texto);dizer(`Modelo ${modelos[k].nome} aplicado.`)
 }
 // ---------- Ações, iguais nos dois modos ----------
 const f=t?.formato||{},V=(c,v)=>()=>api.current?.faz(c,v),F=g=>()=>g(fonte.current),dois=(v,g)=>()=>visual?v():g(fonte.current)
 const titulo=n=>dois(()=>api.current?.faz(f.headingLevel===n?turnIntoTextCommand:wrapInHeadingCommand,n),v=>linePrefix(v,'#'.repeat(n)+' '))
 const diagrama=()=>{const a=api.current;a.faz(createCodeBlockCommand,'mermaid');const {$from}=a.view.state.selection;if(!$from.parent.textContent)a.view.dispatch(a.view.state.tr.insertText(DIAGRAMA))}
 const ACOES=[
  {nome:'Desfazer',atalho:'Control+Z',dica:'Desfaz a última mudança · Ctrl+Z',faz:dois(V(undoCommand),naFonte.undo)},{nome:'Refazer',atalho:'Control+Shift+Z',dica:'Refaz o que foi desfeito · Ctrl+Shift+Z',faz:dois(V(redoCommand),naFonte.redo)},
  {nome:'Título 1',menu:1,atalho:'Control+Alt+1',dica:'Título principal · Ctrl+Alt+1',ligado:visual?f.headingLevel===1:undefined,faz:titulo(1)},{nome:'Título 2',menu:1,atalho:'Control+Alt+2',dica:'Título de seção · Ctrl+Alt+2',ligado:visual?f.headingLevel===2:undefined,faz:titulo(2)},{nome:'Título 3',menu:1,atalho:'Control+Alt+3',dica:'Título menor · Ctrl+Alt+3',ligado:visual?f.headingLevel===3:undefined,faz:titulo(3)},
  {nome:'Negrito',curta:1,atalho:'Control+B',dica:'Deixa o trecho em negrito · Ctrl+B',ligado:visual?!!f.strong:undefined,faz:dois(V(toggleStrongCommand),v=>wrap(v,'**'))},{nome:'Itálico',curta:1,atalho:'Control+I',dica:'Deixa o trecho em itálico · Ctrl+I',ligado:visual?!!f.emphasis:undefined,faz:dois(V(toggleEmphasisCommand),v=>wrap(v,'*'))},{nome:'Riscado',dica:'Risca o trecho · Ctrl+Alt+X',atalho:'Control+Alt+X',ligado:visual?!!f.strikethrough:undefined,faz:dois(V(toggleStrikethroughCommand),v=>wrap(v,'~~'))},
  {nome:'Lista',curta:1,menu:1,atalho:'Control+Alt+8',dica:'Lista com marcadores · Ctrl+Alt+8',ligado:visual?f.list==='bullet':undefined,faz:dois(V(toggleBulletListCommand),v=>linePrefix(v,'- '))},{nome:'Lista numerada',curta:1,menu:1,atalho:'Control+Alt+7',dica:'Lista com números · Ctrl+Alt+7',ligado:visual?f.list==='ordered':undefined,faz:dois(V(toggleOrderedListCommand),v=>linePrefix(v,'1. '))},{nome:'Tarefa',menu:1,dica:'Lista de tarefas com caixa de marcar',ligado:visual?f.list==='task':undefined,faz:dois(V(toggleTaskListCommand),v=>linePrefix(v,'- [ ] '))},
  {nome:'Citação',menu:1,atalho:'Control+Shift+B',dica:'Trecho citado · Ctrl+Shift+B',ligado:visual?!!f.blockquote:undefined,faz:dois(V(toggleBlockquoteCommand),v=>linePrefix(v,'> '))},{nome:'Código',curta:1,atalho:'Control+E',dica:'Código dentro da frase · Ctrl+E',ligado:visual?!!f.inlineCode:undefined,faz:dois(V(toggleInlineCodeCommand),v=>wrap(v,'`'))},{nome:'Bloco de código',menu:1,atalho:'Control+Alt+C',dica:'Bloco de código com linguagem · Ctrl+Alt+C',ligado:visual?f.block==='code_block':undefined,faz:dois(()=>api.current?.faz(f.block==='code_block'?turnIntoTextCommand:createCodeBlockCommand),v=>wrap(v,'```text\n','\n```','código'))},
  {nome:'Link',curta:1,atalho:'Control+K',dica:'Liga o trecho a um endereço · Ctrl+K',ligado:visual?!!f.link:undefined,faz:()=>abre(painel==='link'?'':'link')},...(usaImagem?[{nome:'Imagem',menu:1,dica:'Coloca uma imagem como anexo',faz:()=>abre(painel==='imagem'?'':'imagem')}]:[]),
  {nome:'Tabela',menu:1,dica:'Tabela com linhas e colunas',fora:visual&&!!t?.tabela,faz:dois(V(insertTableCommand,{row:3,col:3}),v=>insert(v,TABELA))},{nome:'Linha',menu:1,dica:'Linha para separar assuntos',faz:dois(V(insertHrCommand),v=>insert(v,'\n---\n'))},{nome:'Diagrama',menu:1,dica:'Diagrama de fluxo escrito em Mermaid',faz:dois(diagrama,v=>insert(v,'\n```mermaid\n'+DIAGRAMA+'\n```\n'))}]
 const barra=ACOES.filter(a=>!compacta||a.curta),opcoes=menu&&menu.q!==undefined?ACOES.filter(a=>a.menu&&tira(a.nome).includes(tira(menu.q.trim()))):[]
 function escolhe(a){const m=menu;setMenu(null);api.current.apaga(m.de,m.ate);a.faz()}
 function tecla(e){
  if((e.ctrlKey||e.metaKey)&&!e.altKey&&!e.shiftKey&&e.key.toLowerCase()==='k'){e.preventDefault();abre('link');return true}
  if(!opcoes.length)return false
  if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();mover((em+(e.key==='ArrowDown'?1:opcoes.length-1))%opcoes.length);return true}
  if(e.key==='Enter'||e.key==='Tab'){e.preventDefault();escolhe(opcoes[Math.min(em,opcoes.length-1)]);return true}
  if(e.key==='Escape'){e.stopPropagation();fechado.current=menu.de;setMenu(null);return true}
  return false
 }
 function aoMenu(m){if(!m){fechado.current='';setMenu(null);return}if(fechado.current===m.de)return;setMenu(a=>{if(a?.q!==m.q)mover(0);return m})}
 useEffect(()=>{const d=api.current?.view.dom;if(!d)return;if(opcoes.length){d.setAttribute('aria-controls',uid+'menu');d.setAttribute('aria-activedescendant',uid+'m'+em)}else{d.removeAttribute('aria-controls');d.removeAttribute('aria-activedescendant')}},[opcoes.length,em])
 function aplicaLink(h,x){
  if(!visual){const v=fonte.current,r=v.state.selection.main;insert(v,`[${v.state.sliceDoc(r.from,r.to)||x}](${h})`)}
  else api.current.faz(setLinkCommand,{href:h,text:x})
  abre('')
 }
 const [meta]=useMemo(()=>frontMatter(valor),[valor]),n=contar(valor),semAlt=usaImagem&&(corpo.match(/!\[\s*\]\(/g)||[]).length,passou=max&&valor.length>max
 if(soLer)return <div className="escrita" data-leitura=""><Preview value={valor} files={arquivos} follow={seguir} label={rotulo} indice={!compacta}/></div>
 return <div className="escrita" ref={md} data-compacta={compacta||undefined} style={altura?{'--altura':altura}:undefined} onPasteCapture={e=>{if(visual)return;const i=[...e.clipboardData.files].filter(x=>x.type.startsWith('image/'));if(i.length&&!e.clipboardData.getData('text/plain').trim()&&fonte.current?.dom.contains(e.target)){e.preventDefault();recebe.imagens(i)}}}>
  <div className="escrita-topo"><span role="group" aria-label={'Modo do editor'+(compacta?' de '+rotulo:'')}>{['Visual','Markdown',...(previa?['Prévia']:[])].map(m=><Botao key={m} type="button" aria-pressed={modo===m} onClick={()=>vaiPara(m)}>{m}</Botao>)}</span>
   {!compacta&&modo!=='Prévia'&&<span className="escrita-extra"><Selecao aria-label="Usar modelo de texto" value="" onChange={e=>usaModelo(e.target.value)}><option value="">Usar um modelo…</option>{Object.entries(modelos).sort(([a],[b])=>(b===modelo)-(a===modelo)).map(([k,m])=><option key={k} value={k}>{m.nome}</option>)}</Selecao><Botao type="button" onClick={()=>arq.current.click()}>Abrir arquivo .md</Botao><Caixa ref={arq} type="file" hidden accept=".md,.markdown,.txt" onChange={e=>{abrir(e.target.files[0]);e.target.value=''}}/>{!visual&&<Botao type="button" onClick={()=>naFonte.search(fonte.current)}>Buscar e substituir</Botao>}</span>}</div>
  {achado&&<div role="alert" className="escrita-aviso">Há um texto não salvo de {new Date(achado.at).toLocaleString('pt-BR',{dateStyle:'short',timeStyle:'short'})}. <Botao type="button" onClick={()=>{troca(achado.texto);setAchado(null)}}>Recuperar texto</Botao> <Botao type="button" onClick={()=>{tirarRascunho(rascunho);setAchado(null)}}>Descartar</Botao></div>}
  {perde&&modo!=='Markdown'&&<div role="note" className="escrita-aviso">{perde==='falhou'?'O modo Visual não conseguiu abrir este texto. Nada foi mudado: continue no modo Markdown.':'Este texto tem uma parte que o modo Visual não mostra por completo. Ela fica guardada enquanto você não mexer nela; para mudar essa parte, use o modo Markdown.'} <Botao type="button" onClick={()=>vaiPara('Markdown')}>Ir para o Markdown</Botao></div>}
  {modo!=='Prévia'&&<Barra nome={compacta?'Formatação de '+rotulo:'Formatação'} botoes={barra} compacta={compacta}/>}
  {painel==='link'&&<PainelLink atual={f.link?.href} texto={visual?t?.selecao:fonte.current&&fonte.current.state.sliceDoc(fonte.current.state.selection.main.from,fonte.current.state.selection.main.to)} sugestoes={sugestoes} aplica={aplicaLink} tirar={()=>{api.current.faz(removeLinkCommand);abre('')}} fecha={()=>{abre('');api.current?.foca()}}/>}
  {painel==='imagem'&&<PainelImagem aplica={(x,alt)=>{poeImagem(x,alt);abre('')}} fecha={()=>{abre('');api.current?.foca()}}/>}
  {visual&&t?.imagem&&!painel&&<DescreveImagem key={t.imagem.src} alt={t.imagem.alt} muda={alt=>api.current.faz(updateImageCommand,{alt})}/>}
  {visual&&t?.tabela&&<Barra nome="Tabela" botoes={[{nome:'Linha acima',fora:t.tabela.topo,faz:V(addRowBeforeCommand)},{nome:'Linha abaixo',faz:V(addRowAfterCommand)},{nome:'Coluna antes',faz:V(addColBeforeCommand)},{nome:'Coluna depois',faz:V(addColAfterCommand)},{nome:'Tirar linha',dica:'A linha de título fica',fora:t.tabela.topo||t.tabela.linhas<3,faz:()=>api.current.roda(deleteRow)},{nome:'Tirar coluna',fora:t.tabela.colunas<2,faz:()=>api.current.roda(deleteColumn)},{nome:'Tirar tabela',faz:()=>api.current.roda(deleteTable)},{nome:'Alinhar à esquerda',faz:V(setAlignCommand,'left')},{nome:'Centralizar',faz:V(setAlignCommand,'center')},{nome:'Alinhar à direita',faz:V(setAlignCommand,'right')},{nome:'Continuar abaixo da tabela',atalho:'Control+Enter',dica:'Ctrl+Enter',faz:V(exitTable)}]}/>}
  {visual&&t?.codigo&&<div className="escrita-painel" role="group" aria-label="Bloco de código"><label>Linguagem do código<Caixa list={uid+'l'} value={t.codigo.linguagem} maxLength={20} onChange={e=>api.current.ctx.get(commandsCtx).call(updateCodeBlockLanguageCommand.key,{pos:t.codigo.pos,language:e.target.value.replace(/[^\w+#-]/g,'')})} {...naLinha(()=>api.current.foca())}/></label><datalist id={uid+'l'}>{LINGUAGENS.map(l=><option key={l} value={l}/>)}</datalist><span className="acoes"><Botao type="button" onClick={()=>api.current.roda(exitCode)}>Continuar abaixo do código</Botao></span></div>}
  {visual&&cabeca&&<details className="escrita-cabeca"><summary>Dados no início do documento ({Object.keys(meta).length})</summary><dl>{Object.entries(meta).map(([k,v])=><div key={k}><dt>{k}</dt><dd>{v||'—'}</dd></div>)}</dl><p className="ajuda">Para mudar estes dados, use o modo Markdown.</p></details>}
  <div className="escrita-folha" data-modo={modo} onScroll={aoRolar&&visual?e=>aoRolar(e.currentTarget):undefined}>
   {visual&&<Visual corpo={corpo} mudar={x=>troca(partes(agora.current).cabeca+x)} {...{rotulo,id,descrito,invalido,api,arquivos,recebe,aoMenu,tecla,dizer}} aoEstado={setT} aoPerder={setPerde}/>}
   {modo==='Markdown'&&<CodeEditor value={valor} onChange={troca} viewRef={fonte} label={rotulo} suggestions={sugestoes} onScroll={v=>aoRolar?.(v.scrollDOM)}/>}
   {modo==='Prévia'&&<Preview value={valor} files={arquivos} follow={seguir} label={'Prévia · '+rotulo}/>}
   {opcoes.length>0&&<ul id={uid+'menu'} className="escrita-menu" role="listbox" aria-label="Inserir" style={{left:menu.x,top:menu.y}}>{opcoes.map((a,i)=><li key={a.nome} id={uid+'m'+i} role="option" aria-selected={i===em} onMouseDown={e=>e.preventDefault()} onClick={()=>escolhe(a)}>{a.nome}<small>{a.dica}</small></li>)}</ul>}
  </div>
  <div className="escrita-pe">{situacao&&<strong role="status" data-estado={situacao}>{situacao}</strong>}{palavras&&<span>{n} {n===1?'palavra':'palavras'}</span>}{max&&<span className={passou?'erro':undefined}>{valor.length} de {max} caracteres</span>}{semAlt>0&&<span className="erro">{semAlt===1?'Falta descrever 1 imagem':`Falta descrever ${semAlt} imagens`}</span>}{!compacta&&modo!=='Prévia'&&<span className="ajuda">{visual?'Digite / para inserir. Tab sai do texto.':'Esc e depois Tab sai do texto.'}</span>}</div>
  {aviso&&<p role="status" className="escrita-aviso">{aviso} <Botao type="button" aria-label="Fechar mensagem do editor" onClick={()=>dizer('')}>Fechar</Botao></p>}
 </div>
}
