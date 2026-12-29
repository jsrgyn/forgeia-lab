// Motor único de Markdown: a mesma árvore serve à leitura, à prévia do editor e ao arquivo exportado.
// Só cria elementos React. Etiqueta HTML do texto aparece como texto, imagem só vem de anexo e nada busca a rede.
import React,{useId,useMemo} from 'react'
import {Botao,Caixa} from './componentes/base.jsx'
import {arvore,frontMatter} from './arvore.js'

export const anchor=t=>(t.toLowerCase().replace(/[^\p{L}\p{N}\s-]/gu,'').trim().replace(/\s+/g,'-').slice(0,60)||'secao')
export const textoDe=n=>n.type==='break'?' ':n.value??(n.alt!==undefined?n.alt||'':(n.children||[]).map(textoDe).join(''))
export const PNG=/^anexos\/([\w-]{1,40}\.png)$/i
const DOC=/^[a-z][a-z0-9-]{1,39}\.md(#[\p{L}\p{N}_-]+)?$/u
export const contar=t=>(frontMatter(t)[1].match(/[\p{L}\p{N}][\p{L}\p{N}'’-]*/gu)||[]).length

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
 return <svg xmlns="http://www.w3.org/2000/svg" role="img" aria-label={'Diagrama de fluxo: '+edges.map(([a,b])=>labels[a]+' para '+labels[b]).join('; ')} width={w} height={h} viewBox={`0 0 ${w} ${h}`} style={{maxWidth:'100%',height:'auto'}}>
  <defs><marker id={ponta} markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="currentColor"/></marker></defs>
  {edges.map(([a,b,lab],i)=>{const [x1,y1]=xy(a),[x2,y2]=xy(b),s=horizontal?[x1+W,y1+H/2]:[x1+W/2,y1+H],e=horizontal?[x2,y2+H/2]:[x2+W/2,y2]
   return <g key={i}><line x1={s[0]} y1={s[1]} x2={e[0]} y2={e[1]} stroke="currentColor" markerEnd={`url(#${ponta})`}/>{lab&&<text x={(s[0]+e[0])/2} y={(s[1]+e[1])/2-4} fontSize="11" fill="currentColor">{lab}</text>}</g>})}
  {keys.map(k=>{const [x,y]=xy(k);return <g key={k}><rect x={x} y={y} width={W} height={H} rx="6" fill="none" stroke="currentColor"/><text x={x+W/2} y={y+H/2+4} textAnchor="middle" fontSize="12" fill="currentColor">{labels[k].slice(0,22)}</text></g>})}
 </svg>
}
export const Codigo=({lang,texto,linha})=>lang==='mermaid'?<figure data-line={linha}><Mermaid src={texto}/></figure>
 :<pre data-line={linha} tabIndex={0} aria-label={'Código '+(lang||'texto')}><code data-lang={lang||'texto'}>{texto}</code></pre>

// Cada nó da árvore vira um elemento conhecido. O que não está aqui aparece como texto.
function desenha(raiz,{files,follow,arquivo}){
 const alvos={},notas={},ids={},titulos=[],citadas=[]
 const colhe=n=>{if(n.type==='definition')alvos[n.identifier]??=n;if(n.type==='footnoteDefinition')notas[n.identifier]??=n;(n.children||[]).forEach(colhe)};colhe(raiz)
 const vai=id=>e=>{e.preventDefault();document.getElementById(id)?.scrollIntoView()}
 const filhos=(n,solta)=>(n.children||[]).map((x,i)=>um(x,i,solta))
 function imagem(n,k,url){
  const nome=PNG.exec(url||'')?.[1],dado=nome&&files?.[nome]
  return dado?<img key={k} alt={n.alt||''} src={'data:image/png;base64,'+dado} style={{maxWidth:'100%'}}/>:<span key={k}>[imagem bloqueada: {n.alt}]</span>
 }
 function ligacao(n,k,href){
  const t=filhos(n)
  if(DOC.test(href))return arquivo?<a key={k} href={href.replace(/\.md(?=#|$)/,'.html').replace('#','#md-')}>{t}</a>:follow?<Botao type="button" className="link" key={k} onClick={()=>follow(href)}>{t}</Botao>:<span key={k}>{t}</span>
  if(href.startsWith('anexos/'))return follow&&!arquivo?<Botao type="button" className="link" key={k} onClick={()=>follow(href)}>{t}</Botao>:<span key={k}>{t} (anexo {href.slice(7)})</span>
  if(/^#[\p{L}\p{N}_-]+$/u.test(href)){const id='md-'+href.slice(1);return <a key={k} href={'#'+id} onClick={arquivo?undefined:vai(id)}>{t}</a>}
  return <span key={k} title="Link externo não seguido">{t}{textoDe(n)===href?' (externo)':` (${href}, externo)`}</span>
 }
 function um(n,k,solta){
  const l=n.position?.start.line-1
  switch(n.type){
   case 'text':return n.value
   case 'html':return solta===undefined?n.value:<p key={k} data-line={l} className="etiquetas">{n.value}</p>
   case 'paragraph':return solta===false?<React.Fragment key={k}>{filhos(n)}</React.Fragment>:<p key={k} data-line={l}>{filhos(n)}</p>
   case 'heading':{const t=textoDe(n),b=anchor(t),v=ids[b]=(ids[b]||0)+1,id=v>1?b+'-'+(v-1):b;titulos.push({n:n.depth,t,id});return React.createElement('h'+Math.min(6,n.depth+1),{key:k,id:'md-'+id,'data-line':l},...filhos(n))}
   case 'strong':return <strong key={k}>{filhos(n)}</strong>
   case 'emphasis':return <em key={k}>{filhos(n)}</em>
   case 'delete':return <del key={k}>{filhos(n)}</del>
   case 'inlineCode':return <code key={k}>{n.value}</code>
   case 'break':return <br key={k}/>
   case 'thematicBreak':return <hr key={k}/>
   case 'blockquote':return <blockquote key={k} data-line={l}>{filhos(n,true)}</blockquote>
   case 'code':return <Codigo key={k} lang={(n.lang||'').toLowerCase()} texto={n.value} linha={l}/>
   case 'list':{const larga=n.spread||n.children.some(x=>x.spread);return React.createElement(n.ordered?'ol':'ul',{key:k,'data-line':l,...(n.ordered&&n.start>1?{start:n.start}:{})},n.children.map((x,i)=><li key={i} data-tarefa={x.checked===null||x.checked===undefined?undefined:''}>{x.checked!==null&&x.checked!==undefined&&<><Caixa type="checkbox" disabled checked={x.checked} readOnly aria-label={(x.checked?'Concluída: ':'Pendente: ')+textoDe(x.children[0]||{value:''})}/> </>}{filhos(x,!!larga)}</li>))}
   case 'table':{const [topo,...resto]=n.children,al=i=>n.align?.[i]?{textAlign:n.align[i]}:undefined
    return <div key={k} className="rola" data-line={l} role="region" aria-label="Tabela" tabIndex={0}><table><thead><tr>{topo.children.map((c,i)=><th key={i} scope="col" style={al(i)}>{filhos(c)}</th>)}</tr></thead>
     <tbody>{resto.map((r,i)=><tr key={i}>{topo.children.map((_,j)=><td key={j} style={al(j)}>{r.children[j]&&filhos(r.children[j])}</td>)}</tr>)}</tbody></table></div>}
   case 'image':return imagem(n,k,n.url)
   case 'link':return ligacao(n,k,n.url)
   case 'imageReference':return imagem(n,k,alvos[n.identifier]?.url)
   case 'linkReference':return alvos[n.identifier]?ligacao(n,k,alvos[n.identifier].url):<React.Fragment key={k}>{filhos(n)}</React.Fragment>
   case 'footnoteReference':{if(!notas[n.identifier])return `[^${n.label}]`;let i=citadas.indexOf(n.identifier);if(i<0)i=citadas.push(n.identifier)-1;return <sup key={k}><a href={'#md-nota-'+(i+1)} aria-label={'Nota '+(i+1)} onClick={arquivo?undefined:vai('md-nota-'+(i+1))}>{i+1}</a></sup>}
   case 'definition':case 'footnoteDefinition':return null
   default:return n.children?<React.Fragment key={k}>{filhos(n)}</React.Fragment>:n.value||null
  }
 }
 const corpo=raiz.children.map((x,i)=>um(x,i,true)),rodape=[]
 for(let i=0;i<citadas.length;i++)rodape.push(<li key={i} id={'md-nota-'+(i+1)}>{filhos(notas[citadas[i]],false)}</li>)
 return {corpo,titulos,rodape,vai}
}
export function Preview({value,files,follow,label='Prévia Markdown',innerRef,style,indice=true,arquivo=false}){
 const {meta,corpo,titulos,rodape,vai}=useMemo(()=>{const [meta,md]=frontMatter(value);return {meta,...desenha(arvore(md),{files,follow,arquivo})}},[value,files,follow,arquivo])
 return <article aria-label={label} ref={innerRef} className="md84" style={style}>
  {Object.keys(meta).length>0&&<table aria-label="Front matter (dado, não executado)"><tbody>{Object.entries(meta).map(([k,v])=><tr key={k}><th scope="row">{k}</th><td>{v}</td></tr>)}</tbody></table>}
  {indice&&titulos.length>1&&<nav aria-label="Índice do documento"><ol>{titulos.map((h,i)=><li key={i} style={{marginLeft:(h.n-1)*10}}><a href={'#md-'+h.id} onClick={arquivo?undefined:vai('md-'+h.id)}>{h.t}</a></li>)}</ol></nav>}
  {corpo}{rodape.length>0&&<section aria-label="Notas"><ol>{rodape}</ol></section>}
 </article>
}
const ESTILO='body{font:16px/1.6 system-ui,sans-serif;max-width:860px;margin:auto;padding:16px;color:#111;overflow-wrap:anywhere}table{border-collapse:collapse}td,th{border:1px solid #999;padding:4px 8px}.rola{overflow-x:auto}pre{background:#f3f3f3;padding:8px;overflow:auto}blockquote{border-left:4px solid #999;margin:0;padding-left:12px}img,svg{max-width:100%;height:auto}'
/** Página avulsa com o mesmo desenho da prévia: sem script e proibida de buscar qualquer coisa. */
export async function paginaHtml({title,markdown,files}){
 const [{createRoot},{flushSync}]=await Promise.all([import('react-dom/client'),import('react-dom')]),caixa=document.createElement('div'),raiz=createRoot(caixa)
 flushSync(()=>raiz.render(<Preview arquivo value={markdown} files={files} label={title}/>))
 const corpo=caixa.innerHTML;raiz.unmount()
 const t=document.createElement('i');t.textContent=title
 return `<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'"><meta name="viewport" content="width=device-width"><title>${t.innerHTML}</title><style>${ESTILO}</style></head><body>${corpo}</body></html>`
}
