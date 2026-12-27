// Editor de código (CodeMirror), usado no modo Markdown e no estúdio de SQL. Quem desenha o Markdown é Markdown.jsx.
import React,{useEffect,useRef,useState} from 'react'
import {EditorView,basicSetup} from 'codemirror'
import {markdown} from '@codemirror/lang-markdown'
import {sql,StandardSQL} from '@codemirror/lang-sql'
import {yaml} from '@codemirror/lang-yaml'
import {EditorState,Compartment} from '@codemirror/state'
import {keymap} from '@codemirror/view'
import {indentWithTab,undo,redo} from '@codemirror/commands'
import {openSearchPanel} from '@codemirror/search'
import {autocompletion} from '@codemirror/autocomplete'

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
