// Coleção de documentos reais do repositório, mais um texto com toda a sintaxe: cada um abre no modo Visual, recebe uma linha e volta para o Markdown.
// Confere que o sentido não mudou, que só o trecho mexido foi reescrito e lista as diferenças de formatação. Uso: node tests/corpo135.mjs [quantos] [a partir de]
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
import {readFileSync} from 'node:fs'
import {start} from './ui.mjs'
const quantos=+process.argv[2]||Infinity,FIM='Linha escrita pelo teste.'
const nomes=execFileSync('git',['ls-files','*.md'],{encoding:'utf8'}).trim().split('\n').slice(+process.argv[3]||0).slice(0,quantos)
const TUDO=['---','tipo: Manual','responsavel: Ana','---','# Título 1','','Título 2','--------','','### Título com `código` e *ênfase*','','Texto com **negrito**, __negrito__, *itálico*, _itálico_, ***os dois***, ~~riscado~~, `código`, nome_de_campo e 2 * 3 * 4.','Segunda linha do mesmo parágrafo.  ','Quebra forçada com dois espaços\\','e com barra.','','* lista com asterisco','* segundo','    * dentro','        1. mais dentro','','+ outra lista','','3. começa em três','4. quatro','','   parágrafo dentro do item','','- [x] feita','- [ ] pendente','  - [ ] dentro da pendente','','> Citação','> em duas linhas','>','> > outra dentro','> - lista na citação','','```sql','SELECT 1; -- \\_ não muda','```','','~~~','bloco com til','~~~','','    código recuado','','```mermaid','graph LR','A[Início] --> B[Fim]','```','','| Esquerda | Centro | Direita | Livre |','|:--|:-:|--:|---|','| a | **b** | `c` | d \\| e |','| [x](https://exemplo.invalid/a_b) | | <br> | fim |','','[Link](https://exemplo.invalid/a?b=1&c=2), [com título](https://exemplo.invalid "Título"), [por referência][ref], <https://exemplo.invalid/auto>, https://exemplo.invalid/solto e ana@example.invalid.','','![imagem](anexos/p.png) ![por referência][fig]','','Nota[^1] e outra[^longa].','','[^1]: Texto da nota.','[^longa]: Nota com **negrito**.','','<details><summary>Etiqueta</summary>','','Dentro da etiqueta','','</details>','','<!-- comentário -->','','Texto com <kbd>Ctrl</kbd> e &copy; e 5 < 6 & 7.','','***','','\\# não é título, \\* não é lista','','[ref]: https://exemplo.invalid/ref "Referência"','[fig]: anexos/p.png',''].join('\n')
const casos=[['(toda a sintaxe)',TUDO],...nomes.map(n=>[n,readFileSync(n,'utf8')])]
const ui=await start(),{page}=ui,pares=[],iguais=[],avisados=[]
await page.addInitScript(()=>localStorage.setItem('forgeia.editor.modo','Visual'))
await ui.open('Ana','Biblioteca editorial')
const botao=n=>page.getByRole('button',{name:n,exact:true}),chave=await page.evaluate(()=>1).then(()=>'rascunho:novo')
const guardado=()=>page.evaluate(k=>{const c=Object.keys(localStorage).find(x=>x.startsWith('forgeia84:')&&x.endsWith(k));return c?JSON.parse(localStorage.getItem(c)).doc.markdown:null},chave)
await page.locator('.escrita-texto').waitFor()
for(const [nome,md] of casos){
 await page.locator('.escrita input[type=file]').setInputFiles({name:'x.md',mimeType:'text/markdown',buffer:Buffer.from(md)})
 const base=md.replace(/^\ufeff/,'').replace(/\r\n?/g,'\n')
 // Só abrir não muda nada: o rascunho guardado continua idêntico ao arquivo.
 for(let i=0;;i++){if(await guardado()===base)break;if(i>99){const g=await guardado()||'';let k=0;while(k<g.length&&g[k]===base[k])k++;assert.fail(nome+': abrir mudou o texto em '+k+': '+JSON.stringify([base.slice(k-40,k+80),g.slice(k-40,k+80)])+' '+await page.locator('.escrita-aviso').allInnerTexts())}await page.waitForTimeout(50)}
 iguais.push(nome);if(await page.locator('.escrita [role=note]').count())avisados.push(nome)
 // Uma linha nova no fim, escrita no Visual.
 await page.locator('.escrita-texto').evaluate(e=>{e.focus();const s=getSelection();s.selectAllChildren(e);s.collapseToEnd()});await page.keyboard.press('ControlOrMeta+End');await page.keyboard.press('ArrowDown')
 await page.locator('.escrita-texto').evaluate((e,t)=>{const d=new DataTransfer();d.setData('text/plain','\n\n'+t);e.dispatchEvent(new ClipboardEvent('paste',{clipboardData:d,bubbles:true,cancelable:true}))},FIM)
 let novo;for(let i=0;;i++){novo=await guardado();if(novo?.includes(FIM))break;assert.ok(i<100,nome+': a linha não entrou');await page.waitForTimeout(50)}
 pares.push([nome,base,novo])
}
await ui.browser.close()
// A comparação usa a mesma leitura da plataforma, dentro da imagem do portal.
const imagem=execFileSync('docker',['inspect',process.env.PORTAL||'forgeia33-simulation-web-1','--format','{{.Image}}'],{encoding:'utf8'}).trim()
const COMPARA=`import {sentido} from '/srv/arvore.js';process.stdin.setEncoding('utf8');let t='';for await(const c of process.stdin)t+=c;const r=[];for(const [nome,a,b] of JSON.parse(t)){const limpo=b.replace(${JSON.stringify(FIM)},'').trimEnd(),x=sentido(a.trimEnd()),y=sentido(limpo);let i=0;while(x[i]===y[i]&&i<x.length)i++;const A=a.trimEnd().split('\\n'),B=limpo.split('\\n'),s=new Set(B);r.push({nome,ok:x===y,onde:x===y?'':x.slice(i-60,i+80)+' => '+y.slice(i-60,i+80),linhas:A.filter(l=>!s.has(l)).slice(0,3)})}console.log(JSON.stringify(r))`
const r=JSON.parse(execFileSync('docker',['run','--rm','-i','--network','none','-w','/srv',imagem,'node','--input-type=module','-e',COMPARA],{input:JSON.stringify(pares),encoding:'utf8',maxBuffer:1<<28}))
const mudou=r.filter(x=>!x.ok),forma=r.filter(x=>x.ok&&x.linhas.length)
for(const x of mudou)console.log('SENTIDO',x.nome,x.onde)
for(const x of forma)console.log('forma',x.nome,JSON.stringify(x.linhas))
console.log(`${r.length} textos: ${iguais.length} iguais byte a byte depois de abrir; ${r.length-mudou.length} com o mesmo sentido depois de editar; ${forma.length} com linha reescrita em outra forma; ${avisados.length} com aviso (${avisados.join(', ')})`)
assert.equal(mudou.length,0);assert.deepEqual(ui.external||[],[])
console.log('corpo135 OK')
