// Mede a leitura de todas as telas em sete larguras, nos dois temas, com o texto da base e com texto longo.
// Falha com palavra partida, coluna com menos de 12 letras por linha havendo espaço, rolagem lateral, texto sobreposto e botão cortado.
// CAPTURAS=pasta guarda uma imagem de cada tela em cada largura.
// Uso: . ./engine.sh; node tests/leitura148.mjs [--defeito] [parte/total] [filtro]     (--defeito planta o CSS original e exige que o teste o acuse)
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {pathToFileURL} from 'node:url'
import {sobra,start,vai} from './ui.mjs'
export const LARGURAS=[[200,240],[390,850],[850,390],[800,1100],[1280,850],[1920,1080],[3840,2160]]
// Texto longo de mentira, com palavras compridas da língua, posto por cima do que a tela mostra e desfeito em seguida.
export const alonga=page=>page.evaluate(()=>{
 // Nome de coluna é texto fixo do código, já escrito para caber; o que cresce é o conteúdo.
 const S='.tabela thead,SCRIPT,STYLE,OPTION,TEXTAREA,INPUT,SVG,PRE,CODE,KBD,[contenteditable],.codigo,[aria-hidden=true],.escritorio',curto='BUTTON,LABEL,SUMMARY,TH,DT,.selo,[role=tab],.menu,.barra,.partes,.natureza',w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT),l=globalThis.alongados=[]
 while(w.nextNode()){const n=w.currentNode,p=n.parentElement;if(!p||p.closest(S)||n.data.trim().length<3||!/[a-zà-ú]{3}/i.test(n.data))continue;l.push([n,n.data])}
 for(const [n,t] of l)n.data=t.trimEnd()+(n.parentElement.closest(curto)?' com complemento':' com responsabilidades compartilhadas entre desenvolvimento, atendimento e acompanhamento internacional')+/\s*$/.exec(t)[0] // O espaço final fica: sem ele, dois pedaços da mesma frase virariam uma palavra só.
})
export const volta=page=>page.evaluate(()=>{for(const [n,t] of globalThis.alongados||[])n.data=t;globalThis.alongados=[]})
export const mede=page=>page.evaluate(async()=>{
 await new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(ok)))
 const ruins=[],raiz=document.querySelector('dialog[open]')||document.body,onde=e=>{const c=[...e.classList].slice(0,2).join('.');return e.tagName.toLowerCase()+(c?'.'+c:'')+' « '+e.textContent.trim().slice(0,50)+' »'}
 // Só conta o pedaço que aparece: cada retângulo é cortado pelas áreas que escondem o que passa delas.
 const cortes=new Map(),corte=e=>{if(!e||e===document.documentElement)return [0,0,1e6,1e6];if(cortes.has(e))return cortes.get(e);let c=getComputedStyle(e).position==='fixed'?[0,0,innerWidth,innerHeight]:corte(e.parentElement);const s=getComputedStyle(e);if(s.overflowX!=='visible'&&e!==document.body){const b=e.getBoundingClientRect();c=[Math.max(c[0],b.left),Math.max(c[1],s.overflowY==='visible'?-1e6:e.id==='rolagem'?-1e6:b.top),Math.min(c[2],b.right),Math.min(c[3],e.id==='rolagem'?1e6:b.bottom)]}cortes.set(e,c);return c}
 const visto=(e,x)=>{const c=corte(e),l=Math.max(x.left,c[0]),t=Math.max(x.top,c[1]),r=Math.min(x.right,c[2]),b=Math.min(x.bottom,c[3]);return r-l>2&&b-t>2?{left:l,top:t,right:r,bottom:b,width:r-l,height:b-t}:null}
 const FORA='script,style,option,textarea,svg,[aria-hidden=true],[inert],.so-leitor,.pular,.escritorio',LIVRE='pre,code,kbd,.codigo,[contenteditable]',vale=new Map(),r=document.createRange()
 const ve=e=>{if(vale.has(e))return vale.get(e);let v=true;if(e.matches(FORA)||e.parentElement?.matches('details:not([open])')&&e.tagName!=='SUMMARY')v=false;else{const s=getComputedStyle(e);if(s.visibility==='hidden'||s.display==='none'||s.clipPath!=='none'||s.opacity==='0')v=false}if(v&&e.parentElement&&e!==document.body)v=ve(e.parentElement);vale.set(e,v);return v}
 // O que está dentro de uma área com rolagem própria (tabela técnica, código) não conta como cortado nem sobreposto.
 const rola=e=>{for(let p=e.parentElement;p&&p!==raiz&&p.id!=='rolagem';p=p.parentElement){const s=getComputedStyle(p);if(/auto|scroll/.test(s.overflowX)&&p.scrollWidth>p.clientWidth+1)return true}return false}
 const linhas=q=>{const t=[];for(const x of q)if(x.width>.5&&!t.some(y=>Math.abs(y-x.top)<x.height*.6))t.push(x.top);return t.length}
 const w=document.createTreeWalker(raiz,NodeFilter.SHOW_TEXT),blocos=new Map(),folhas=[]
 while(w.nextNode()){
  const n=w.currentNode,p=n.parentElement;if(!p||!n.data.trim()||!ve(p))continue
  r.selectNodeContents(n);const cru=[...r.getClientRects()].filter(x=>x.width>.5&&x.height>.5),q=cru.map(x=>visto(p,x)).filter(Boolean);if(!q.length)continue
  folhas.push([p,q,cru])
  if(linhas(q)>1&&!p.closest(LIVRE))for(const m of n.data.matchAll(/[\p{L}\p{N}]{2,24}/gu)){
   // Pedaço de identificador ou endereço: só a palavra inteira, entre espaços, decide se era palavra de ler.
   r.setStart(n,m.index);r.setEnd(n,m.index+m[0].length);if(linhas([...r.getClientRects()])>1){ruins.push(`palavra partida “${m[0]}” em ${onde(p)}`);break}}
  let b=p;while(getComputedStyle(b).display.startsWith('inline')&&b.parentElement)b=b.parentElement
  if(!blocos.has(b))blocos.set(b,[]);blocos.get(b).push(...q)
 }
 const area=document.getElementById('rolagem')||document.body,L=area.clientWidth
 // No celular em pé, o cabeçalho não pode tomar o lugar do conteúdo. A faixa de escolher perfil só existe na simulação e fica fora da conta.
 const alto=innerHeight-(document.querySelector('.exemplo')?.offsetHeight||0)
 if(area.id&&!document.querySelector('dialog[open]')&&innerWidth>=300&&innerWidth<=640&&innerHeight>=600&&area.clientHeight<alto*.4)ruins.push(`só ${Math.round(area.clientHeight/alto*100)}% da altura para o conteúdo`)
 if(L>=300)for(const [b,q] of blocos){const t=b.innerText.trim(),n=linhas(q);if(n<3||t.length<30||b.closest(LIVRE)||!area.contains(b))continue;const por=t.length/n;if(por<12)ruins.push(`só ${por.toFixed(0)} letras por linha em ${onde(b)}`)}
 for(const b of raiz.querySelectorAll('button,a.botao,[role=tab],summary')){if(!ve(b)||rola(b))continue;const c=b.getBoundingClientRect();if(c.width<1||c.height<1)continue
  const t=folhas.filter(([p])=>b.contains(p)&&!p.closest('.so-leitor')).flatMap(([,,x])=>x);if(t.some(x=>x.right>c.right+2||x.left<c.left-2||x.bottom>c.bottom+3||x.top<c.top-3))ruins.push('botão cortado: '+onde(b));else if(area.contains(b)&&c.right>area.getBoundingClientRect().left+L+1)ruins.push('botão fora da tela: '+onde(b))}
 if(document.querySelector('.casca')&&document.documentElement.scrollHeight>innerHeight+1)ruins.push('página rola para o vazio')
 // Sobreposição: cruza os retângulos de texto por faixa de altura.
 const tudo=folhas.flatMap(([p,q])=>rola(p)||p.closest('.barra-fixa,.registro-topo,.escritorio,.gaveta')||p.closest('[data-solto]')?[]:q.map(x=>[p,x])).sort((a,b)=>a[1].top-b[1].top)
 fora:for(let i=0;i<tudo.length;i++)for(let j=i+1;j<tudo.length&&tudo[j][1].top<tudo[i][1].bottom;j++){const [p,a]=tudo[i],[q,b]=tudo[j];if(p===q||p.contains(q)||q.contains(p)||area.contains(p)!==area.contains(q))continue
  const x=Math.min(a.right,b.right)-Math.max(a.left,b.left),y=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);if(x>3&&y>Math.min(a.height,b.height)*.4){ruins.push(`texto sobreposto: ${onde(p)} e ${onde(q)}`);break fora}}
 return [...new Set(ruins)].slice(0,6)
})
export async function confere(page,{larguras=LARGURAS,nota,longo=true,foto}){
 for(const [width,height] of larguras){await page.setViewportSize({width,height})
  for(const [texto,modo] of longo?[['curto','claro'],['curto','escuro'],['longo','claro'],['longo','escuro']]:[['curto','claro']]){
   await page.evaluate(m=>{document.documentElement.dataset.modo=m},modo);if(texto==='longo')await alonga(page)
   try{const s=await sobra(page);if(s>0)nota(width,`${texto}: rolagem de ${s}px`);for(const r of await mede(page))if(texto==='curto'||!r.includes('da altura'))nota(width,`${texto}: ${r}`);if(foto&&texto==='curto'&&modo==='claro')await foto(width,height)}finally{if(texto==='longo')await volta(page)}}}
}
if(import.meta.url===pathToFileURL(process.argv[1]).href){
 const args=process.argv.slice(2),defeito=args[0]==='--defeito'&&!!args.shift(),[k,de]=/^\d+\/\d+$/.test(args[0]||'')?args.shift().split('/').map(Number):[1,1],filtro=new RegExp(args[0]||'')
 const registro=JSON.parse(readFileSync('apps/web/telas.json','utf8')),todas=registro.telas.flatMap(t=>t.partes.map((p,i)=>({t,n:p.modulo||p.pagina,url:`/${t.categoria}/${t.chave}`+(i?'?aba='+p.chave:'')}))),lista=todas.filter((x,i)=>i%de===k-1&&filtro.test(x.n))
 const {browser,page,open}=await start(),ruins=new Map(),negadas=[];let feitas=0,fichas=0
 try{
  // A 200 px o portal mostra só as pendências; aqui interessa a tela completa, que quem usa zoom alto também abre.
  await page.addInitScript(()=>sessionStorage.setItem('forgeia.inteira','sim'));await open('Ana','Bancos de dados')
  if(defeito)await page.addStyleTag({content:'body,body *{overflow-wrap:anywhere!important}.tabela :is(td,th),.dados dd,.campo label{min-width:0!important}'})
  const passa=async l=>{for(const {t,n,url} of l){
   const nota=(w,m)=>{const c=n+' · '+m;ruins.has(c)?ruins.get(c).add(w):ruins.set(c,new Set([w]))}
   try{await page.setViewportSize({width:1280,height:850});await vai(page,url);await page.getByRole('heading',{level:1,name:t.nome,exact:true}).waitFor()
    await page.waitForFunction(()=>{const r=document.querySelector('#rolagem'),m=r.querySelector(':scope > .modulo');return !r.querySelector('[role=status]:not(:empty)')?.textContent.includes('Carregando')&&(!m||m.dataset.pronto==='true')&&!r.querySelector('[aria-busy=true]')})
    if(await page.getByRole('heading',{name:'Você não tem acesso a esta tela'}).count()){negadas.push(n);continue}
    await confere(page,{nota,foto:process.env.CAPTURAS&&((w,h)=>page.screenshot({path:`${process.env.CAPTURAS}/${n.replace(/[^\p{L}\p{N}]+/gu,'-')}-${w}x${h}.jpg`,type:'jpeg',quality:55}))});feitas++
    // O registro aberto e cada aba dele, nas mesmas larguras.
    await page.setViewportSize({width:1280,height:850});const um=page.locator('.lista-padrao [data-id] a').first()
    if(await um.count()&&(await um.getAttribute('href')).startsWith(url.split('?')[0]+'/')){await um.click();await page.locator('.registro h2').first().waitFor();const abas=page.locator('.registro [role=tab]')
     for(let i=0,k=Math.max(1,await abas.count());i<k;i++){await page.setViewportSize({width:1280,height:850});if(await abas.count())await abas.nth(i).click();await page.waitForTimeout(250);await confere(page,{nota:(w,m)=>nota(w,`registro aberto, aba ${i+1} · ${m}`),longo:false});fichas++}}}catch(e){await volta(page).catch(()=>{});nota(0,'FALHA '+e.message.split('\n')[0].slice(0,200))}}}
  await passa(lista)
  for(const quem of ['Davi','Rui','Lia']){const l=negadas.splice(0);if(!l.length)break;await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption(quem);await page.waitForTimeout(800);await passa(lista.filter(x=>l.includes(x.n)))}
  assert.deepEqual(negadas,[])
 }finally{await browser.close()}
 for(const [m,w] of ruins)console.log(`  ${[...w].join(',')} · ${m}`)
 if(defeito){assert.ok([...ruins.keys()].some(x=>x.includes('palavra partida')),'o defeito original não foi acusado');console.log(`leitura148 OK · o defeito plantado foi acusado ${ruins.size} vezes`)}
 else{assert.equal(ruins.size,0,ruins.size+' defeitos');console.log(`leitura148 OK · ${feitas} telas e ${fichas} abas de registro, ${LARGURAS.length} larguras, dois temas, texto curto e longo`)}
}
