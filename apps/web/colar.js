// Limpeza do que vem de fora (Word, Google Docs, página da web). Monta um documento novo só com o que o Markdown sabe
// guardar: nada do original é reaproveitado, então script, estilo, moldura e endereço perigoso não têm por onde passar.
const FORA=new Set('script style iframe frame object embed applet meta link title head base svg math template noscript audio video canvas button select option textarea dialog map area xml'.split(' '))
const CORPO=new Set('p div section article main header footer aside nav figure figcaption address center dl dt dd h1 h2 h3 h4 h5 h6 ul ol li blockquote pre table hr details summary body fieldset form'.split(' '))
export function enderecoSeguro(h){
 const t=[...String(h||'')].filter(c=>c.charCodeAt(0)>32&&!/[\u007f-\u00a0\u200b-\u200d\u2028\u2029\ufeff]/.test(c)).join('')
 return /^(https?:\/\/|mailto:)[^\s<>"]+$/i.test(t)?t:''
}
const some=e=>/display\s*:\s*none|visibility\s*:\s*hidden|mso-hide\s*:\s*all/i.test(e.getAttribute('style')||'')||e.hasAttribute('hidden')
const temBloco=e=>[...e.children].some(x=>CORPO.has(x.localName)||temBloco(x))
/* guarda(src,alt) recebe a imagem embutida e devolve o caminho do anexo, ou vazio quando o campo não aceita imagem. */
export function limparHtml(html,guarda){
 const origem=new DOMParser().parseFromString(html,'text/html'),novo=document.implementation.createHTMLDocument(''),fim=novo.body,tirados={imagens:0,ativos:0}
 tirados.ativos=origem.querySelectorAll('script,iframe,object,embed,form').length
 const cria=(t,pai)=>pai.appendChild(novo.createElement(t))
 // Trecho dentro de uma linha: negrito, itálico, riscado, código e ligação.
 function linha(n,pai,semNegrito){
  if(n.nodeType===3){const t=n.data.replace(/[\s\u00a0]+/g,' ');if(t)pai.append(t);return}
  if(n.nodeType!==1||FORA.has(n.localName)||some(n))return
  const t=n.localName,e=(n.getAttribute('style')||'').toLowerCase()
  if(t==='br'){cria('br',pai);return}
  if(t==='input')return
  if(t==='img')return imagem(n,pai)
  if(t==='code'||t==='tt'||t==='kbd'||t==='samp'){if(n.textContent.trim())cria('code',pai).textContent=n.textContent;return}
  const peso=e.match(/font-weight\s*:\s*(\w+)/)?.[1],forte=peso?peso==='bold'||peso==='bolder'||+peso>=600:t==='b'||t==='strong'
  let onde=pai
  if(n.textContent.trim()){
   if(forte&&!semNegrito&&!pai.closest?.('strong'))onde=cria('strong',onde)
   if((/font-style\s*:\s*italic/.test(e)||(t==='i'||t==='em')&&!/font-style\s*:\s*normal/.test(e))&&!pai.closest?.('em'))onde=cria('em',onde)
   if(/text-decoration[^;]*line-through/.test(e)||['s','strike','del'].includes(t))onde=cria('del',onde)
   if(t==='a'){const h=enderecoSeguro(n.getAttribute('href'));if(h){onde=cria('a',onde);onde.setAttribute('href',h)}}
  }
  for(const x of n.childNodes){linha(x,onde,semNegrito);if(x.nodeType===1&&CORPO.has(x.localName)&&x.nextSibling&&x.textContent.trim())onde.append(' ')}
 }
 function imagem(n,pai){
  const src=n.getAttribute('src')||'',alt=(n.getAttribute('alt')||'').replace(/[\[\]\n]/g,' ').trim().slice(0,120),onde=/^data:image\/(png|jpeg|webp|gif);base64,/i.test(src)&&guarda?.(src,alt)
  if(onde){const i=cria('span',pai);i.setAttribute('data-imagem',onde);i.setAttribute('data-alt',alt)}
  else if(alt||/^(https?:)?\/\/|^data:/i.test(src)){tirados.imagens++;pai.append(`[imagem retirada${alt?': '+alt:''}]`)}
 }
 function tabela(n,pai){
  const linhas=[...n.querySelectorAll('tr')].filter(r=>r.closest('table')===n),grade=[]
  linhas.forEach((r,i)=>{let j=0;grade[i]??=[];for(const c of r.children){if(!['td','th'].includes(c.localName))continue;while(grade[i][j]!==undefined)j++
   for(let a=0;a<Math.min(50,+c.getAttribute('rowspan')||1)&&i+a<linhas.length;a++)for(let b=0;b<Math.min(30,+c.getAttribute('colspan')||1);b++){(grade[i+a]??=[])[j+b]=a||b?null:c}}})
  const largura=Math.max(0,...grade.map(l=>l.length));if(!largura)return
  if(largura===1&&grade.length===1)return grade[0][0]&&corpo(grade[0][0],pai)
  const t=cria('tbody',cria('table',pai))
  grade.forEach((l,i)=>{const r=cria('tr',t);if(!i)r.setAttribute('data-is-header','true');for(let j=0;j<largura;j++){const c=cria(i?'td':'th',r),de=l[j];if(de)for(const x of de.childNodes){linha(x,c,!i);if(x.nodeType===1&&CORPO.has(x.localName)&&x.nextSibling)c.append(' ')}apara(c)}})
 }
 const apara=e=>{while(e.firstChild?.nodeType===3&&!(e.firstChild.data=e.firstChild.data.trimStart()))e.firstChild.remove();while(e.lastChild&&(e.lastChild.localName==='br'||e.lastChild.nodeType===3&&!(e.lastChild.data=e.lastChild.data.trimEnd())))e.lastChild.remove();return e}
 function item(n,lista){
  const li=cria('li',lista),caixa=[...n.children].find(x=>x.localName==='input'&&x.type==='checkbox')||[...n.children].flatMap(x=>[...x.children]).find(x=>x.localName==='input'&&x.type==='checkbox')
  const marcado=caixa?caixa.hasAttribute('checked'):n.getAttribute('role')==='checkbox'?n.getAttribute('aria-checked')==='true':null
  if(marcado!==null){li.setAttribute('data-item-type','task');li.setAttribute('data-checked',String(marcado))}
  corpo(n,li);if(!li.firstChild)cria('p',li)
 }
 // Lista do Word: parágrafos soltos com o nível escondido no estilo.
 function doWord(n){
  const m=(n.getAttribute('style')||'').match(/mso-list\s*:\s*[^;]*level(\d+)/i);if(!m)return null
  const marca=[...n.querySelectorAll('*')].find(x=>/mso-list\s*:\s*ignore/i.test(x.getAttribute('style')||'')),t=marca?.textContent.trim()||'';marca?.remove()
  return {nivel:+m[1],tipo:/^\(?(\d+|[a-z]{1,4})[.)]$/i.test(t)?'ol':'ul'}
 }
 function corpo(n,pai){
  let p=null,pilha=[];const solta=()=>{if(p){apara(p);if(!p.firstChild)p.remove()}p=null}
  for(const x of [...n.childNodes]){
   if(x.nodeType===3){if(!p&&!x.data.trim())continue;pilha=[];p??=cria('p',pai);linha(x,p);continue}
   if(x.nodeType!==1||FORA.has(x.localName)||some(x))continue
   const t=x.localName
   if(!CORPO.has(t)&&!temBloco(x)){if(t==='br'&&!p)continue;p??=cria('p',pai);linha(x,p);continue}
   solta()
   const w=doWord(x)
   if(w){while(pilha.length&&pilha.at(-1).nivel>w.nivel)pilha.pop();if(pilha.at(-1)?.nivel!==w.nivel||pilha.at(-1).tipo!==w.tipo){if(pilha.at(-1)?.nivel===w.nivel)pilha.pop();const dono=pilha.at(-1)?.el.lastChild||pai;pilha.push({...w,el:cria(w.tipo,dono)})}
    const li=cria('li',pilha.at(-1).el),q=cria('p',li);linha(x,q);apara(q);continue}
   pilha=[]
   const h=/^h[1-6]$/.test(t)?t:/\bMsoTitle\b/.test(x.className)?'h1':/\bMsoSubtitle\b/.test(x.className)?'h2':''
   if(h){if(x.textContent.trim()){const e=cria(h,pai);linha(x,e,true);for(const b of e.querySelectorAll('br'))b.replaceWith(' ');apara(e)}}
   else if(t==='ul'||t==='ol'){
    const l=pai.localName==='li'||pai===fim||pai.localName==='blockquote'?cria(t,pai):pai
    if(t==='ol'&&+x.getAttribute('start')>1)l.setAttribute('start',x.getAttribute('start'))
    for(const y of x.children){if(y.localName==='li')item(y,l);else if(/^[uo]l$/.test(y.localName)){const dono=l.lastElementChild||cria('li',l);const s=novo.createElement('div');s.append(y.cloneNode(true));corpo(s,dono)}}
    if(!l.firstChild)l.remove()
   }
   else if(t==='table')tabela(x,pai)
   else if(t==='hr')cria('hr',pai)
   else if(t==='pre'){const e=cria('pre',pai),lang=(x.className+' '+(x.firstElementChild?.className||'')).match(/lang(?:uage)?-([\w+-]{1,20})/)?.[1]||x.dataset.language;if(lang)e.setAttribute('data-language',lang);cria('code',e).textContent=x.textContent.replace(/\n$/,'')}
   else if(t==='blockquote'){const e=cria('blockquote',pai);corpo(x,e);if(!e.firstChild)e.remove()}
   else if(t==='p'&&!temBloco(x)){const e=cria('p',pai);linha(x,e);apara(e);if(!e.firstChild)e.remove()}
   else corpo(x,pai)
  }
  solta()
 }
 corpo(origem.body,fim)
 return {html:fim.innerHTML,...tirados}
}
/** Trecho copiado do próprio editor: mantém os atributos dele e perde só imagem de fora e o que executa. */
export function limparInterno(html){
 const d=new DOMParser().parseFromString(html,'text/html')
 d.querySelectorAll([...FORA].filter(x=>x!=='head').join(',')+',img').forEach(e=>e.remove())
 for(const e of d.querySelectorAll('*'))for(const a of [...e.attributes])if(/^on/i.test(a.name)||a.name==='style'||a.name==='href'&&!enderecoSeguro(a.value)&&!/^(#|[a-z0-9-]+\.md|anexos\/)/i.test(a.value))e.removeAttribute(a.name)
 return d.body.innerHTML
}
/** Reduz a imagem até caber no limite do anexo. Tudo no navegador, sem envio. */
export async function reduzir(origem,limite){
 const blob=typeof origem==='string'?await fetchDados(origem):origem
 if(blob.type==='image/png'&&blob.size<=limite)return base64(blob)
 const img=await createImageBitmap(blob);let w=Math.min(1200,img.width)
 for(let i=0;i<12;i++){
  const c=document.createElement('canvas');c.width=Math.max(1,Math.round(w));c.height=Math.max(1,Math.round(img.height*w/img.width));c.getContext('2d').drawImage(img,0,0,c.width,c.height)
  const b=await new Promise(r=>c.toBlob(r,'image/png'));if(b&&b.size<=limite)return base64(b);w*=b?Math.min(.8,Math.sqrt(limite/b.size)):.5
 }
 throw Error('A imagem é grande demais, mesmo reduzida.')
}
const base64=async b=>{const v=new Uint8Array(await b.arrayBuffer());let s='';for(let i=0;i<v.length;i+=8192)s+=String.fromCharCode(...v.subarray(i,i+8192));return btoa(s)}
// O endereço data: é lido aqui mesmo, sem pedido de rede.
async function fetchDados(u){const [,tipo,dado]=u.match(/^data:([\w/+.-]+);base64,(.*)$/s)||[];if(!dado)throw Error('Imagem inválida.');return new Blob([Uint8Array.from(atob(dado.replace(/\s/g,'')),c=>c.charCodeAt(0))],{type:tipo})}
