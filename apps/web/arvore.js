// Leitura do Markdown em árvore: a mesma para a tela, o editor, o arquivo exportado e os testes.
import {unified} from 'unified'
import remarkParse from 'remark-parse'
import remarkGfm from 'remark-gfm'

const leitor=unified().use(remarkParse).use(remarkGfm)
/** O cabeçalho entre --- é dado do documento: só pares simples, nunca executado. */
export function partes(texto){
 const t=(texto||'').replace(/\r\n?/g,'\n'),m=t.match(/^---\n([\s\S]*?\n)?---[ \t]*(?:\n+|$)/)
 return m?{cabeca:m[0],corpo:t.slice(m[0].length)}:{cabeca:'',corpo:t}
}
export function frontMatter(texto){
 const {cabeca,corpo}=partes(texto),meta={}
 for(const l of cabeca.split('\n').slice(1)){const m=l.match(/^([\w -]{1,40}):\s*(.{0,200})$/);if(m)meta[m[1].trim()]=m[2].trim().replace(/^["']|["']$/g,'')}
 return [meta,corpo]
}
export const arvore=corpo=>leitor.parse(corpo)
// Árvore sem posição, para conferir se o Visual entendeu o texto inteiro.
export function sentido(md){
 const alvos={},colhe=n=>{if(n.type==='definition')alvos[n.identifier]??=n;(n.children||[]).forEach(colhe)}
 const limpa=n=>{
  let {position,children,spread,identifier,label,referenceType,...r}=n
  if(n.type==='linkReference'||n.type==='imageReference'){const a=alvos[identifier];if(a)r={...r,type:n.type.slice(0,-9),url:a.url,title:a.title}}
  if(n.type.startsWith('footnote'))r.identifier=identifier
  if(n.type==='text'||n.type==='html'&&/^<br\s*\/?>$/i.test(n.value))r=n.type==='text'?{type:'text',value:n.value}:{type:'text',value:' '}
  if(children){const c=[];for(const x of children.filter(x=>x.type!=='definition').map(limpa)){const u=c.at(-1);if(u?.type==='text'&&x.type==='text')u.value+=x.value;else c.push(x)}for(const x of c)if(x.type==='text')x.value=x.value.replace(/\s+/g,' ');r.children=c}
  // Uma linha com menos células que o cabeçalho já aparece completada com células vazias.
  if(n.type==='table')for(const l of r.children)while(l.children.length<n.align.length)l.children.push({type:'tableCell',children:[]})
  for(const k in r)if(r[k]==null)delete r[k]
  return r
 }
 const a=arvore(md);colhe(a);return JSON.stringify(limpa(a))
}
