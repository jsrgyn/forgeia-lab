// Apoio comum às telas 85+: navegador local, só origem 4232, erros de página coletados, larguras padrão.
import {chromium} from '../.local/browser/node_modules/playwright/index.mjs'
import assert from 'node:assert/strict'
export const origin='http://127.0.0.1:4232'
// Vai a uma tela pela busca do topo. O nome é o do módulo na API ou o da página; o rótulo no menu pode mudar.
// Os roteiros dos módulos usam o formulário direto: cada operação recolhida é aberta uma vez, assim que aparece.
export async function abrir(page,nome){
 await page.waitForFunction(()=>document.querySelector('#rolagem')&&!document.querySelector('.exemplo select')?.disabled)
 const campo=page.getByRole('combobox',{name:'Buscar telas'}),item=page.locator(`[role=option][data-nome="${nome}"]`)
 await campo.fill(nome);await item.click();await item.waitFor({state:'detached'})
 await page.waitForFunction(n=>{const m=document.querySelector('#rolagem > .modulo');return !m||m.dataset.modulo===n&&m.dataset.pronto==='true'},nome)
 await page.evaluate(()=>{const ve=()=>document.querySelectorAll('.modulo details:is(.operacao,.bloco):not([data-foi])').forEach(d=>{d.dataset.foi=1;d.open=true});ve();globalThis.abreOperacoes??=new MutationObserver(ve);abreOperacoes.observe(document.body,{childList:true,subtree:true})})
}
// Troca de tela por dentro, como um clique. Recarregar tudo a cada tela gastaria o limite de pedidos por minuto.
export const vai=(page,url)=>page.evaluate(u=>{history.pushState({n:9},'',u);dispatchEvent(new PopStateEvent('popstate',{state:{n:9}}))},url)
// Mede a página e a área de conteúdo, que tem rolagem própria: nenhuma das duas pode andar para o lado.
// Espera dois quadros: a troca entre menu e gaveta acontece logo depois de mudar a largura.
export const sobra=page=>page.evaluate(async()=>{await new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(ok)));const r=document.getElementById('rolagem');return Math.max(document.documentElement.scrollWidth-innerWidth,r?r.scrollWidth-r.clientWidth:0)})
// Os roteiros antigos confirmam tudo, como faziam com a janela do navegador. O diálogo da plataforma é marcado como confirmação.
export const aceita=page=>page.addInitScript(()=>{localStorage.setItem('forgeia.formulario.inteiro','sim');const ve=()=>{const b=document.querySelector('dialog[data-confirma][open] form .principal:not(:disabled)');if(b&&!b.dataset.foi){b.dataset.foi=1;b.click()}};addEventListener('DOMContentLoaded',()=>new MutationObserver(ve).observe(document.body,{childList:true,subtree:true,attributes:true}))})
// Espera a gravação que acabou de ser pedida. O aviso "Registro salvo" da anterior continua na tela até a nova começar, então só ele não prova nada.
export function gravou(page){
 let feitas=0,vistas=0;const LE=['list','lista','ver','opcoes','historico','theme','modules','colecao']
 page.on('response',r=>{const q=r.request();if(q.method()!=='POST')return;let j;try{j=q.postDataJSON()}catch{};if(j?.area&&j.op&&!LE.includes(j.op))feitas++})
 return async()=>{for(const t=Date.now();feitas<=vistas;await page.waitForTimeout(20))assert.ok(Date.now()-t<8000,'nenhuma gravação nova');vistas=feitas;await page.locator('fieldset[disabled]').waitFor({state:'detached'})}
}
// Abre a operação pelo título sem alternar: o roteiro também abre as recolhidas sozinho, e um clique fecharia de novo.
export const abre=(onde,nome)=>onde.locator('summary').getByText(nome,{exact:true}).first().evaluate(e=>{e.closest('details').open=true})
// Escolhe num campo curto (lista) ou longo (busca no servidor). `nome` é texto ou expressão; devolve o nome escolhido.
export const escolhe=async(form,rotulo,nome,busca='')=>{
 const c=form.getByLabel(rotulo,{exact:true}).first()
 if(await c.getAttribute('role')!=='combobox'){const l=await c.locator('option').allTextContents(),n=l.filter(o=>typeof nome==='string'?o===nome:nome.test(o)).pop();if(n)await c.selectOption({label:n});return n}
 await c.fill(busca||(typeof nome==='string'?nome:''));const o=form.getByRole('option',{name:nome,...(typeof nome==='string'?{exact:true}:{})}).first();await o.waitFor();const n=await o.textContent();await o.click();return n
}
// Conferência de acessibilidade com o que já existe no laboratório: nome dos controles, ids, referências, títulos, tamanho do alvo e contraste.
export const acessivel=page=>page.evaluate(()=>{
 const ruins=[],ve=e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>1&&r.height>1&&s.visibility!=='hidden'&&!e.closest('[aria-hidden=true],[inert]')&&!(s.clipPath!=='none')},onde=e=>e.outerHTML.slice(0,110)
 const raiz=document.querySelector('dialog[open]')||document.body,todos=[...raiz.querySelectorAll('*')].filter(ve)
 const nome=e=>(e.getAttribute('aria-labelledby')?.split(' ').map(i=>document.getElementById(i)?.textContent).join(' ')||e.getAttribute('aria-label')||[...(e.labels||[])].map(l=>l.textContent).join(' ')||(/^(A|BUTTON|SUMMARY)$/.test(e.tagName)||e.getAttribute('role')?e.textContent:'')||e.title||'').trim()
 const ids=[...document.querySelectorAll('[id]')].map(e=>e.id);ids.filter((x,i)=>ids.indexOf(x)!==i).forEach(x=>ruins.push('id repetido '+x))
 for(const e of todos){
  if(e.matches('a[href],button,input:not([type=hidden]),select,textarea,summary,[role=button],[role=tab],[role=combobox]')){if(!nome(e))ruins.push('sem nome '+onde(e));const r=e.getBoundingClientRect(),linha=e.matches('a,.ligacao')||e.closest('label');if(!linha&&(r.width<24||r.height<24))ruins.push('alvo pequeno '+onde(e))}
  for(const a of ['aria-controls','aria-labelledby','aria-describedby','aria-activedescendant'])for(const i of (e.getAttribute(a)||'').split(' ').filter(Boolean))if(!document.getElementById(i)&&!(a==='aria-controls'&&e.getAttribute('aria-expanded')==='false'||e.getAttribute('role')==='tab'))ruins.push(a+' sem destino '+onde(e))
  if(e.tagName==='IMG'&&!e.hasAttribute('alt'))ruins.push('imagem sem texto '+onde(e))
 }
 const h1=[...document.querySelectorAll('h1')].filter(e=>ve(e)&&!e.closest('[contenteditable=true],.md84'));if(!document.querySelector('dialog[open]')&&h1.length!==1)ruins.push('títulos principais: '+h1.length)
 const cor=document.createElement('canvas').getContext('2d',{willReadFrequently:true}),rgba=c=>{cor.clearRect(0,0,1,1);cor.fillStyle=c;cor.fillRect(0,0,1,1);const d=cor.getImageData(0,0,1,1).data;return [d[0],d[1],d[2],d[3]/255]},sobre=(a,b)=>[0,1,2].map(i=>a[i]*a[3]+b[i]*(1-a[3])).concat(1)
 const lum=c=>{const [r,g,b]=c.map(v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4});return .2126*r+.7152*g+.0722*b},fundo=e=>{const p=[];for(let x=e;x;x=x.parentElement){const c=rgba(getComputedStyle(x).backgroundColor);if(c[3]){p.push(c);if(c[3]===1)break}}return p.reverse().reduce((b,c)=>sobre(c,b),[255,255,255,1])}
 for(const e of todos){if(![...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())||e.closest(':disabled,svg,option'))continue
  const s=getComputedStyle(e),f=fundo(e),t=sobre(rgba(s.color),f),[a,b]=[lum(t),lum(f)].sort((x,y)=>y-x),c=(a+.05)/(b+.05),grande=parseFloat(s.fontSize)>=24||parseFloat(s.fontSize)>=18.66&&+s.fontWeight>=700
  if(c<(grande?3:4.5)-.01)ruins.push(`contraste ${c.toFixed(2)} `+onde(e))}
 return [...new Set(ruins)].slice(0,12)
})
// Os roteiros que preenchem o texto de uma vez usam o modo Markdown; o modo Visual tem roteiro próprio, a tela135.
export const emMarkdown=page=>page.addInitScript(()=>{localStorage.setItem('forgeia.editor.modo','Markdown');localStorage.setItem('forgeia.formulario.inteiro','sim')})
export async function start(){
 // PONTE=porta usa outra ponte aberta com ponte.serve, quando o portal da 4232 é de uma versão antiga.
 const browser=await chromium.launch({executablePath:'.local/chrome06/chrome-mac/headless_shell',args:process.env.PONTE?[`--host-resolver-rules=MAP 127.0.0.1:4232 127.0.0.1:${process.env.PONTE}`]:[]})
 const ctx=await browser.newContext({acceptDownloads:true,viewport:{width:1280,height:850}})
 // Os roteiros dos módulos (aqui, em aceita e em emMarkdown) preenchem a página inteira, opção que a pessoa também tem. Os passos têm roteiro próprio, a tela149.
 await ctx.addInitScript(()=>localStorage.setItem('forgeia.formulario.inteiro','sim'))
 const page=await ctx.newPage(),errors=[],external=[]
 page.setDefaultTimeout(10000)
 page.on('pageerror',e=>errors.push(e.message))
 page.on('dialog',d=>d.accept());await aceita(page);await emMarkdown(page)
 await page.route('**/*',r=>{const u=new URL(r.request().url());if(u.origin===origin||['blob:','data:'].includes(u.protocol))return r.continue();external.push(u.origin);return r.abort()})
 // O portal aceita 30 acessos de sessão por minuto; a tela espera a janela em vez de falhar.
 let limited=false
 page.on('response',r=>{if(r.status()===429)limited=true})
 async function open(person,area){
  for(let i=0;;i++){
   limited=false
   try{return await enter(person,area)}catch(e){if(!limited||i>7)throw e;console.log('limite de login: aguardando');await page.waitForTimeout(8000)}
  }
 }
 async function enter(person,area){
  await page.goto(origin)
  await page.getByLabel(/SIMULAÇÃO · PERFIL LOCAL/).selectOption(person)
  await abrir(page,area)
  await page.locator('.modulo h2').filter({hasText:/./}).first().waitFor()
 }
 async function sizes(tag){
  for(const [width,height] of [[390,850],[850,390],[800,850],[1920,1080],[1280,850]]){
   await page.setViewportSize({width,height})
   await page.screenshot({path:`.local/tmp/${tag}-${width}x${height}.png`})
   const extra=await sobra(page)
   assert.ok(extra<=0,`rolagem horizontal de ${extra}px em ${width}`)
  }
 }
 // Abre a seção e o formulário pelo título, preenche por rótulo e espera a tela liberar.
 async function box(title){const s=page.locator('section.evo > details').filter({has:page.locator(':scope > summary',{hasText:title})}).first();if(!await s.evaluate(e=>e.open))await s.locator(':scope > summary').click();return s}
 async function use(...a){try{return await usa(...a)}catch(e){console.log('alertas',await page.getByRole('alert').allTextContents());await page.screenshot({path:'.local/tmp/ui-erro.png',fullPage:true}).catch(()=>{});throw e}}
 async function usa(where,name,fields=[],{wait=true}={}){
  const s=typeof where==='string'?await box(where):where,f=s.getByRole('form',{name,exact:true}).first()
  if(!await f.isVisible())await abre(s,name)
  for(const [l,v] of fields){const e=f.getByLabel(new RegExp('^\\s*'+l)).first();if(await e.getAttribute('role')==='combobox'){const n=typeof v==='string'?v:v.label;if(n)await e.fill(n);else await e.click();await (n?f.getByRole('option',{name:n}).first():f.locator('[role=option]').nth(v.index-1)).click();continue};const t=await e.evaluate(n=>n.tagName+(n.type||''));if(t.startsWith('SELECT'))await e.selectOption(v);else if(t.endsWith('checkbox'))await e.setChecked(v);else if(t.endsWith('file'))await e.setInputFiles(v);else await e.fill(String(v))}
  await f.locator('button').last().click();if(wait)await page.locator('fieldset[disabled]').waitFor({state:'detached'})
 }
 // Lista com mais de uma página: o registro é achado pela busca da própria seção.
 async function procura(title,texto){const s=await box(title),c=s.getByLabel(/^Buscar em/).first();if(await c.count()){await c.fill(texto);await page.waitForTimeout(500);await s.locator('.colecao[aria-busy=true]').waitFor({state:'detached'})}return s}
 async function done(name){assert.deepEqual(errors,[]);assert.deepEqual(external,[]);console.log(name+' OK')}
 return {browser,ctx,page,errors,external,open,sizes,box,use,procura,done,assert}
}
// Ação do cabeçalho da tela: a principal fica à vista e as demais, no menu ao lado.
export async function acaoDaTela(page,nome){
 const b=page.locator('#acoes-tela').getByRole('button',{name:nome,exact:true}),m=page.getByRole('button',{name:'Mais ações da tela'});await b.or(m).first().waitFor()
 if(await b.count())return b.click();await m.click();await page.getByRole('menuitem',{name:nome,exact:true}).click()
}
