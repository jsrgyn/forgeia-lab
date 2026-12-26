// Editor de código e prévia Markdown segura (elementos React, nunca innerHTML).
import React,{useEffect,useId,useRef,useState} from 'react'
import {EditorView,basicSetup} from 'codemirror'
import {markdown} from '@codemirror/lang-markdown'
import {sql,StandardSQL} from '@codemirror/lang-sql'
import {yaml} from '@codemirror/lang-yaml'
import {EditorState,Compartment} from '@codemirror/state'
import {keymap} from '@codemirror/view'
import {indentWithTab,undo,redo} from '@codemirror/commands'
import {openSearchPanel} from '@codemirror/search'
import {autocompletion} from '@codemirror/autocomplete'

// ---------- Renderização ----------
export function frontMatter(text){
 if(!text.startsWith('---\n'))return [{},text]
 const end=text.indexOf('\n---',4)
 if(end<0)return [{},text]
 const meta={}
 for(const line of text.slice(4,end).split('\n')){const m=line.match(/^([\w -]{1,40}):\s*(.{0,200})$/);if(m)meta[m[1].trim()]=m[2].trim().replace(/^["']|["']$/g,'')}
 return [meta,text.slice(end+4).replace(/^\n+/,'')]
}
export const anchor=t=>(t.toLowerCase().replace(/[^\p{L}\p{N}\s-]/gu,'').trim().replace(/\s+/g,'-').slice(0,60)||'secao')
const LIST=/^\s*([-*+]|\d+\.)\s+/
export function blocks(md){
 const lines=md.replace(/\r\n/g,'\n').split('\n'),out=[]
 let i=0
 while(i<lines.length){
  const line=lines[i]
  const f=line.match(/^```([\w+-]{0,20})\s*$/)
  if(f){let j=i+1;while(j<lines.length&&!lines[j].startsWith('```'))j++;out.push({kind:'code',lang:f[1].toLowerCase(),text:lines.slice(i+1,j).join('\n'),line:i});i=j+1;continue}
  const h=line.match(/^(#{1,6})\s+(.+)$/)
  if(h){out.push({kind:'h',level:h[1].length,text:h[2].trim(),line:i});i++;continue}
  if(/^\s*(-{3,}|\*{3,})\s*$/.test(line)){out.push({kind:'hr',line:i});i++;continue}
  if(line.startsWith('|')&&i+1<lines.length&&/^\|?\s*:?-{2,}/.test(lines[i+1])){
   const rows=[];let j=i
   while(j<lines.length&&lines[j].startsWith('|')){if(j!==i+1)rows.push(lines[j].trim().replace(/^\||\|$/g,'').split('|').map(x=>x.trim()));j++}
   out.push({kind:'table',rows,line:i});i=j;continue}
  if(line.startsWith('>')){let j=i;while(j<lines.length&&lines[j].startsWith('>'))j++;out.push({kind:'quote',text:lines.slice(i,j).map(x=>x.slice(1).trim()).join(' '),line:i});i=j;continue}
  if(LIST.test(line)){
   const items=[],ordered=/^\s*\d+\./.test(line),start=i
   while(i<lines.length&&LIST.test(lines[i])){const t=lines[i].replace(LIST,''),task=t.match(/^\[([ xX])\]\s+(.*)$/);items.push(task?{done:task[1]!==' ',text:task[2]}:{done:null,text:t});i++}
   out.push({kind:'list',ordered,items,line:start});continue}
  if(!line.trim()){i++;continue}
  let j=i
  while(j<lines.length&&lines[j].trim()&&!/^(#{1,6}\s|```|>|\||\s*([-*+]|\d+\.)\s)/.test(lines[j]))j++
  j=Math.max(j,i+1);out.push({kind:'p',text:lines.slice(i,j).join(' '),line:i});i=j
 }
 return out
}
const EDGE=/^\s*([A-Za-z][\w-]{0,30})(?:\[([^\]\n]{1,60})\])?\s*--[->]\s*(?:\|([^|\n]{1,40})\|\s*)?([A-Za-z][\w-]{0,30})(?:\[([^\]\n]{1,60})\])?\s*;?\s*$/
export function Mermaid({src}){
 const ponta='seta'+useId().replace(/\W/g,'')
 const lines=src.trim().split('\n').filter(x=>x.trim())
 const head=lines[0]?.match(/^\s*(graph|flowchart)\s+(TD|TB|LR)\s*$/)
 const labels={},edges=[]
 let ok=!!head
 for(const l of ok?lines.slice(1):[]){const m=l.match(EDGE);if(!m){ok=false;break}
  const [,a,la,lab,b,lb]=m;if(!(a in labels)||la)labels[a]=la||a;if(!(b in labels)||lb)labels[b]=lb||b;edges.push([a,b,lab||''])}
 const keys=Object.keys(labels)
 if(!ok||!edges.length||keys.length>24)return <div><p>Diagrama não renderizado (fora do subconjunto seguro: graph TD/LR com A[Texto] --&gt; B).</p><pre><code>{src}</code></pre></div>
 const horizontal=head[2]==='LR',rank=Object.fromEntries(keys.map(k=>[k,0]))
 for(let n=0;n<keys.length;n++)for(const [a,b] of edges)if(rank[b]<=rank[a]&&rank[a]<keys.length)rank[b]=rank[a]+1
 const lanes={},pos={}
 for(const k of keys){const n=lanes[rank[k]]||0;lanes[rank[k]]=n+1;pos[k]=[rank[k],n]}
 const W=150,H=44,xy=k=>{const [r,n]=pos[k];return horizontal?[20+r*(W+50),20+n*(H+30)]:[20+n*(W+30),20+r*(H+50)]}
 const w=Math.max(...keys.map(k=>xy(k)[0]))+W+20,h=Math.max(...keys.map(k=>xy(k)[1]))+H+20
 return <svg role="img" aria-label={'Diagrama de fluxo: '+edges.map(([a,b])=>labels[a]+' para '+labels[b]).join('; ')} width={w} height={h} viewBox={`0 0 ${w} ${h}`} style={{maxWidth:'100%',height:'auto'}}>
  <defs><marker id={ponta} markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="currentColor"/></marker></defs>
  {edges.map(([a,b,lab],i)=>{const [x1,y1]=xy(a),[x2,y2]=xy(b),s=horizontal?[x1+W,y1+H/2]:[x1+W/2,y1+H],e=horizontal?[x2,y2+H/2]:[x2+W/2,y2]
   return <g key={i}><line x1={s[0]} y1={s[1]} x2={e[0]} y2={e[1]} stroke="currentColor" markerEnd={`url(#${ponta})`}/>{lab&&<text x={(s[0]+e[0])/2} y={(s[1]+e[1])/2-4} fontSize="11" fill="currentColor">{lab}</text>}</g>})}
  {keys.map(k=>{const [x,y]=xy(k);return <g key={k}><rect x={x} y={y} width={W} height={H} rx="6" fill="none" stroke="currentColor"/><text x={x+W/2} y={y+H/2+4} textAnchor="middle" fontSize="12" fill="currentColor">{labels[k].slice(0,22)}</text></g>})}
 </svg>
}
function Inline({text,files,follow}){
 const parts=text.split(/(`[^`]+`|!\[[^\]]*\]\([^)\s]*\)|\[[^\]]+\]\([^)\s]*\)|\*\*[^*]+\*\*|~~[^~]+~~|\*[^*\s][^*]*\*)/g)
 return parts.map((s,j)=>{
  if(!s)return null
  if(/^`[^`]+`$/.test(s))return <code key={j}>{s.slice(1,-1)}</code>
  let m=s.match(/^!\[([^\]]*)\]\(([^)\s]*)\)$/)
  if(m){const name=m[2].startsWith('anexos/')?m[2].slice(7):null
   return name&&files?.[name]&&/\.png$/i.test(name)?<img key={j} alt={m[1]} src={'data:image/png;base64,'+files[name]} style={{maxWidth:'100%'}}/>:<span key={j}>[imagem bloqueada: {m[1]}]</span>}
  m=s.match(/^\[([^\]]+)\]\(([^)\s]*)\)$/)
  if(m){const href=m[2]
   if(/^[a-z][a-z0-9-]{1,39}\.md(#[\w-]+)?$/.test(href)||href.startsWith('anexos/'))return <button type="button" className="link" key={j} onClick={()=>follow?.(href)}>{m[1]}</button>
   if(/^#[\p{L}\p{N}_-]+$/u.test(href))return <a key={j} href={'#md-'+href.slice(1)} onClick={e=>{e.preventDefault();document.getElementById('md-'+href.slice(1))?.scrollIntoView()}}>{m[1]}</a>
   return <span key={j} title="Link externo não seguido">{m[1]} ({href}, externo)</span>}
  if(/^\*\*[^*]+\*\*$/.test(s))return <strong key={j}>{s.slice(2,-2)}</strong>
  if(/^~~[^~]+~~$/.test(s))return <del key={j}>{s.slice(2,-2)}</del>
  if(/^\*[^*\s][^*]*\*$/.test(s))return <em key={j}>{s.slice(1,-1)}</em>
  return s})
}
export function Block({b,files,follow}){
 const I=t=><Inline text={t} files={files} follow={follow}/>
 if(b.kind==='h')return React.createElement('h'+Math.min(6,b.level+1),{id:'md-'+anchor(b.text),'data-line':b.line},I(b.text))
 if(b.kind==='code')return b.lang==='mermaid'?<figure data-line={b.line}><Mermaid src={b.text}/></figure>:
  <pre data-line={b.line} aria-label={'Código '+(b.lang||'texto')}><code data-lang={b.lang||'texto'}>{b.text}</code></pre>
 if(b.kind==='hr')return <hr/>
 if(b.kind==='table'){const [head,...rows]=b.rows;return <div style={{overflowX:'auto'}} data-line={b.line}><table><thead><tr>{head.map((x,i)=><th key={i}>{I(x)}</th>)}</tr></thead>
  <tbody>{rows.map((r,i)=><tr key={i}>{r.map((x,k)=><td key={k}>{I(x)}</td>)}</tr>)}</tbody></table></div>}
 if(b.kind==='quote')return <blockquote data-line={b.line}>{I(b.text)}</blockquote>
 if(b.kind==='list')return React.createElement(b.ordered?'ol':'ul',{'data-line':b.line},b.items.map((x,i)=><li key={i}>{x.done!==null&&<input type="checkbox" disabled checked={x.done} aria-label={x.done?'Concluída':'Pendente'}/>} {I(x.text)}</li>))
 return <p data-line={b.line}>{I(b.text)}</p>
}
export function Preview({value,files,follow,label='Prévia Markdown',innerRef,style}){
 const [meta,body]=frontMatter(value||'')
 const list=blocks(body),heads=list.filter(b=>b.kind==='h')
 return <article aria-label={label} ref={innerRef} className="md84" style={{overflowWrap:'anywhere',...style}}>
  {Object.keys(meta).length>0&&<table aria-label="Front matter (dado, não executado)"><tbody>{Object.entries(meta).map(([k,v])=><tr key={k}><th>{k}</th><td>{v}</td></tr>)}</tbody></table>}
  {heads.length>1&&<nav aria-label="Índice do documento"><ol>{heads.map((h,i)=><li key={i} style={{marginLeft:(h.level-1)*10}}><a href={'#md-'+anchor(h.text)} onClick={e=>{e.preventDefault();document.getElementById('md-'+anchor(h.text))?.scrollIntoView()}}>{h.text}</a></li>)}</ol></nav>}
  {list.map((b,i)=><Block key={i} b={b} files={files} follow={follow}/>)}
 </article>
}

// ---------- Editor ----------
const DARK=EditorView.theme({'&':{color:'#e8e8e8',backgroundColor:'#1d1f21'},'.cm-gutters':{backgroundColor:'#26282b',color:'#9a9a9a'},'.cm-cursor':{borderLeftColor:'#fff'}},{dark:true})
const BASE=EditorView.theme({'&':{maxHeight:'65vh',fontSize:'15px'},'.cm-scroller':{overflow:'auto'},'&.cm-focused':{outline:'2px solid var(--destaque)'}})
export function wrap(view,before,after=before,placeholder='texto'){
 if(!view)return
 const r=view.state.selection.main,sel=view.state.sliceDoc(r.from,r.to)||placeholder
 view.dispatch({changes:{from:r.from,to:r.to,insert:before+sel+after},selection:{anchor:r.from+before.length,head:r.from+before.length+sel.length}})
 view.focus()
}
export function linePrefix(view,prefix){
 if(!view)return
 const line=view.state.doc.lineAt(view.state.selection.main.from)
 view.dispatch({changes:{from:line.from,insert:prefix}});view.focus()
}
export function insert(view,text){
 if(!view)return
 const r=view.state.selection.main
 view.dispatch({changes:{from:r.from,to:r.to,insert:text},selection:{anchor:r.from+text.length}});view.focus()
}
export const commands={undo:v=>v&&undo(v),redo:v=>v&&redo(v),search:v=>v&&openSearchPanel(v)}
// O editor acompanha a aparência da plataforma.
function useEscuro(){
 const raiz=document.documentElement,le=()=>raiz.dataset.modo!=='claro',[v,set]=useState(le)
 useEffect(()=>{const o=new MutationObserver(()=>set(le()));o.observe(raiz,{attributeFilter:['data-modo']});return ()=>o.disconnect()},[])
 return v
}
/** Instância única do CodeMirror: trocar de modo só a oculta, preservando cursor, histórico e rascunho. */
export function CodeEditor({value,onChange,readOnly=false,viewRef,onScroll,suggestions=[],label='Markdown',hidden=false,lang='markdown',words=[]}){
 const dark=useEscuro(),host=useRef(),view=useRef(),ro=useRef(new Compartment()),theme=useRef(new Compartment()),cb=useRef(onChange),sc=useRef(onScroll),sug=useRef(suggestions),wd=useRef(words),scroll=useRef(0)
 cb.current=onChange;sc.current=onScroll;sug.current=suggestions;wd.current=words
 useEffect(()=>{
  const complete=ctx=>{
   if(lang!=='markdown'){const w=ctx.matchBefore(/\w+/);if(!w&&!ctx.explicit)return null
    const base=lang==='sql'?'SELECT FROM WHERE GROUP BY ORDER HAVING LIMIT OFFSET JOIN LEFT INNER ON AND OR NOT NULL IS IN LIKE BETWEEN CASE WHEN THEN ELSE END AS DISTINCT count sum avg min max coalesce'.split(' '):[]
    return {from:w?w.from:ctx.pos,options:[...wd.current.map(x=>({label:x,type:'property',boost:2})),...base.map(x=>({label:x,type:'keyword'}))]}}
   const m=ctx.matchBefore(/\]\([\w./#-]*/);if(!m)return null
   return {from:m.from+2,options:sug.current.map(x=>({label:x,type:'text'}))}}
  const fmt=(b,a)=>v=>{wrap(v,b,a);return true}
  view.current=new EditorView({parent:host.current,state:EditorState.create({doc:value,extensions:[basicSetup,lang==='sql'?sql({dialect:StandardSQL}):lang==='yaml'?yaml():markdown(),BASE,
   keymap.of([indentWithTab,...(lang==='markdown'?[{key:'Mod-b',run:fmt('**','**')},{key:'Mod-i',run:fmt('*','*')},{key:'Mod-k',run:fmt('[','](arquivo.md)')}]:[])]),
   autocompletion({override:[complete]}),EditorView.lineWrapping,
   EditorView.contentAttributes.of({'aria-label':label}),ro.current.of(EditorState.readOnly.of(readOnly)),theme.current.of(dark?DARK:[]),
   EditorView.updateListener.of(u=>{if(u.docChanged)cb.current?.(u.state.doc.toString())}),
   EditorView.domEventHandlers({scroll:(e,v)=>{scroll.current=v.scrollDOM.scrollTop;sc.current?.(v)}})]})})
  if(viewRef)viewRef.current=view.current
  return ()=>view.current.destroy()
 },[])
 useEffect(()=>{const v=view.current;if(v&&value!==v.state.doc.toString())v.dispatch({changes:{from:0,to:v.state.doc.length,insert:value}})},[value])
 useEffect(()=>{view.current?.dispatch({effects:ro.current.reconfigure(EditorState.readOnly.of(readOnly))})},[readOnly])
 useEffect(()=>{view.current?.dispatch({effects:theme.current.reconfigure(dark?DARK:[])})},[dark])
 // Ao voltar a ficar visível, restaura a rolagem (display:none zera scrollTop).
 useEffect(()=>{if(!hidden&&view.current)requestAnimationFrame(()=>{view.current.scrollDOM.scrollTop=scroll.current;view.current.requestMeasure()})},[hidden])
 return <div ref={host} style={{display:hidden?'none':'block',minWidth:0}}/>
}
