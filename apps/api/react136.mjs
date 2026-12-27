// Verificação de projetos React e React Native. Executada pelo serviço tools67, sem rede.
// O projeto chega como dados: arquivos viram texto em pasta temporária e nada dele roda fora do Chromium.
import {chromium} from '/opt/webtest/node_modules/playwright-core/index.mjs'
import {parser} from '/opt/react/node_modules/@lezer/javascript/dist/index.js'
import {readFileSync,writeFileSync,mkdirSync,existsSync,symlinkSync,unlinkSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import {dirname,join,normalize} from 'node:path'
import {createHash} from 'node:crypto'
const spec=JSON.parse(readFileSync(0,'utf8')),movel=spec.tipo==='React Native',F=spec.arquivos,out={}
const codigo=Object.keys(F).filter(f=>/\.[jt]sx?$/.test(f)&&!/\.d\.ts$/.test(f)),ESB='/opt/react/esbuild'
const PASTA=movel?'/opt/movel/node_modules':'/opt/react/node_modules',versao=n=>JSON.parse(readFileSync(`${PASTA}/${n}/package.json`,'utf8')).version,NODE22=['--library-path','/opt/node22','/opt/node22/node'],MUSL='/opt/node22/ld-musl-aarch64.so.1'
out.versoes={...Object.fromEntries((movel?['react','react-native','jest','metro','typescript']:['react','react-dom','typescript']).map(n=>[n,versao(n)])),...(movel?{node22:execFileSync(MUSL,[...NODE22,'-v']).toString().trim().slice(1)}:{}),esbuild:execFileSync(ESB,['--version']).toString().trim(),node:process.versions.node}
// Espera a escrita terminar: sair logo depois do console cortaria uma resposta grande no meio.
const entrega=()=>new Promise(r=>process.stdout.write(JSON.stringify(out)+'\n',r)).then(()=>process.exit(0))
if(spec.op==='versoes'){await entrega()}

// ---------- Análise do código ----------
const P=parser.configure({dialect:'ts jsx'}),achados=[]
const LIVRES=movel?['react','react-native','@testing-library/react-native','@react-native/metro-config','@react-native/babel-preset']:['react','react-dom','react-dom/client']
const PACOTES=movel?{react:'19.3.1','react-native':'0.89.1','@react-native/babel-preset':'0.89.1','@react-native/metro-config':'0.89.1','@react-native/jest-preset':'0.89.1','@react-native/typescript-config':'0.89.1',jest:'30.5.2','@types/jest':'30.0.0','@testing-library/react-native':'14.1.1','test-renderer':'1.3.4','@types/react':'19.3.4',typescript:'7.1.2'}
 :{react:'19.2.4','react-dom':'19.2.4','@types/react':'19.3.4','@types/react-dom':'19.3.0',typescript:'7.1.2'}
const SEGREDO=/-----BEGIN [A-Z ]*PRIVATE KEY|\b(?:sk|pk|rk)_(?:live|test)_\w{8,}|\bsk-[\w-]{16,}|\bgh[pousr]_\w{16,}|\bxox[abprs]-[\w-]{10,}|\bAKIA[0-9A-Z]{12,}|\bAIza[\w-]{20,}|\beyJ[\w-]{10,}\.[\w-]{10,}\./
const NOMESEG=/^(?:.*[_-]?)?(?:senha|password|passwd|secret|segredo|api_?key|chave_?api|token|private_?key|client_?secret)$/i
const PERIGO=new Set(['IfStatement','ForStatement','WhileStatement','DoStatement','ConditionalExpression','SwitchStatement','TryStatement'])
const FUNCAO=new Set(['FunctionDeclaration','FunctionExpression','ArrowFunction','MethodDeclaration'])
const TOQUE=new Set(['Pressable','TouchableOpacity','TouchableHighlight','TouchableWithoutFeedback'])
function analisa(f){
 const s=F[f],tree=P.parse(s),t=n=>s.slice(n.from,n.to),linha=n=>s.slice(0,n.from).split('\n').length,teste=/\.test\.|\/apoio\//.test(f)
 const nota=(regra,n,texto,nivel='alta')=>achados.push({rule:regra,file:f,line:typeof n==='number'?n:linha(n),level:nivel,message:texto})
 const nomeFn=n=>{if(n.name==='FunctionDeclaration')return n.getChild('VariableDefinition')?t(n.getChild('VariableDefinition')):''
  let p=n.parent;while(p&&['ArgList','CallExpression','ParenthesizedExpression'].includes(p.name))p=p.parent
  if(p?.name==='VariableDeclaration'){const d=[...p.getChildren('VariableDefinition')].filter(d=>d.to<=n.from).pop();return d?t(d):''}return ''}
 const attr=(tag,nome)=>tag.getChildren('JSXAttribute').find(a=>t(a).split('=')[0].trim()===nome),espalha=tag=>tag.getChildren('JSXSpreadAttribute').length>0
 const nomeTag=tag=>{const n=tag.getChild('JSXBuiltin')||tag.getChild('JSXIdentifier')||tag.getChild('JSXMemberExpression');return n?t(n):''}
 tree.iterate({enter(ref){
  const n=ref.node
  if(n.name==='ImportDeclaration'||n.name==='ExportDeclaration'||n.name==='DynamicImport'||n.name==='CallExpression'&&/^(?:require|import)\s*\(/.test(t(n))){
   const m=t(n).match(/(?:from\s*|import\s*|require\s*\(\s*|import\s*\(\s*)['"]([^'"]+)['"]/)
   if(m){const x=m[1]
    if(x.startsWith('.')){if(normalize(join(dirname(f),x)).startsWith('..'))nota('importação fora do projeto',n,`${x} sai da pasta do projeto`)}
    else if(!movel&&/^(react-native|expo)/.test(x))nota('pacote de aplicativo em página web',n,`${x} é de React Native`)
    else if(movel&&/^react-dom/.test(x))nota('pacote de página web em aplicativo',n,`${x} não existe em React Native`)
    else if(!LIVRES.includes(x)&&!(movel&&/config\.js$/.test(f)))nota('pacote fora da lista travada',n,`${x} não foi autorizado neste executor`)
   }else if(n.name==='CallExpression')nota('importação dinâmica',n,'O caminho precisa ser um texto fixo')
  }
  if(n.name==='CallExpression'){
   const c=n.firstChild,nome=c?t(c):'',curto=nome.replace(/^React\./,'')
   if(/^use[A-Z]\w*$/.test(curto)&&curto!=='use'){
    let p=n.parent,antes=n,cond='',fn=null
    while(p){if(PERIGO.has(p.name)&&!(p.name==='IfStatement'&&antes.from===p.getChild('ParenthesizedExpression')?.from)&&p.name!=='TryStatement')cond=cond||p.name
     if(p.name==='BinaryExpression'&&/&&|\|\||\?\?/.test(s.slice(p.firstChild.to,p.lastChild.from))&&antes.from===p.lastChild.from)cond=cond||p.name
     if(FUNCAO.has(p.name)){fn=p;break}antes=p;p=p.parent}
    if(cond)nota('hook em condição ou laço',n,`${curto} precisa rodar sempre, na mesma ordem`)
    else if(!fn)nota('hook fora de componente',n,`${curto} só vale dentro de componente ou de outro hook`)
    else{const quem=nomeFn(fn);if(!/^(?:[A-Z]|use[A-Z])/.test(quem)&&!(fn.parent.name==='ExportDeclaration'))nota('hook fora de componente',n,`${curto} está em ${quem||'uma função interna'}`)
     const bloco=fn.getChild('Block');if(bloco)for(let k=bloco.firstChild;k&&k.from<n.from;k=k.nextSibling)if(k.to<=n.from&&(k.name==='ReturnStatement'||k.name==='IfStatement'&&/\breturn\b/.test(t(k)))){nota('hook depois de retorno',n,`${curto} deixa de rodar quando a função retorna antes`);break}}
   }
   if(/^(?:eval|window\.eval|globalThis\.eval)$/.test(nome))nota('execução dinâmica',n,'eval executa texto como código')
   if(/(?:^|\.)(?:findDOMNode)$|^ReactDOM\.render$|^ReactDOM\.hydrate$/.test(nome))nota('interface removida no React 19',n,`${nome} não existe mais`)
   if(/document\.write$/.test(nome))nota('conteúdo sem proteção',n,'document.write aceita HTML ativo')
   if(/\.map$/.test(nome)&&n.getChild('ArgList')){
    const cb=n.getChild('ArgList').getChild('ArrowFunction')||n.getChild('ArgList').getChild('FunctionExpression');let el=null
    if(cb){let c2=cb.lastChild;while(c2&&c2.name==='ParenthesizedExpression')c2=c2.firstChild?.nextSibling
     if(c2?.name==='JSXElement')el=c2
     else if(c2?.name==='Block'){const r=[...c2.getChildren('ReturnStatement')].pop();let v=r?.firstChild?.nextSibling;while(v&&v.name==='ParenthesizedExpression')v=v.firstChild?.nextSibling;if(v?.name==='JSXElement')el=v}}
    if(el){const tag=el.firstChild;if(!attr(tag,'key')&&!espalha(tag))nota('lista sem chave',tag,'Cada item da lista precisa de key estável')
     else if(attr(tag,'key')&&/key=\{\s*(?:i|index|indice)\s*\}/.test(t(attr(tag,'key'))))nota('chave pela posição',tag,'Use o identificador do item, não a posição','média')}
   }
  }
  if(n.name==='NewExpression'&&/^new\s+Function\b/.test(t(n)))nota('execução dinâmica',n,'new Function executa texto como código')
  if(n.name==='AssignmentExpression'){const e=t(n).split('=')[0].trim()
   if(/\.(?:inner|outer)HTML$/.test(e))nota('conteúdo sem proteção',n,'innerHTML aceita HTML ativo')
   if(/^[A-Z]\w*\.(?:propTypes|defaultProps)$/.test(e))nota('interface removida no React 19',n,'propTypes e defaultProps em função não têm mais efeito')}
  if(['JSXOpenTag','JSXSelfClosingTag'].includes(n.name)){
   const tag=nomeTag(n),nativa=/^[a-z]/.test(tag)&&!tag.includes('.')
   if(attr(n,'dangerouslySetInnerHTML'))nota('conteúdo sem proteção',n,'dangerouslySetInnerHTML aceita HTML ativo')
   if(/^['"]/.test((attr(n,'ref')?t(attr(n,'ref')).slice(4):'')))nota('interface removida no React 19',n,'ref em texto não existe mais')
   if(movel){
    if(nativa)nota('elemento da web no aplicativo',n,`<${tag}> não existe em React Native. Use View, Text ou outro componente nativo`)
    if(attr(n,'className'))nota('elemento da web no aplicativo',n,'className não existe em React Native. Use style')
    if(!espalha(n)){
     if(TOQUE.has(tag)&&!attr(n,'accessibilityRole')&&!attr(n,'role'))nota('acessibilidade',n,`${tag} sem accessibilityRole`)
     if(tag==='TextInput'&&!attr(n,'accessibilityLabel')&&!attr(n,'aria-label'))nota('acessibilidade',n,'TextInput sem accessibilityLabel')
     if(tag==='Image'&&!attr(n,'accessibilityLabel')&&!attr(n,'alt')&&!/accessible=\{false\}/.test(t(n)))nota('acessibilidade',n,'Image sem texto alternativo')}
   }else if(!espalha(n)){
    if(tag==='img'&&!attr(n,'alt'))nota('acessibilidade',n,'Imagem sem alt')
    if(['div','span','li','p','td','tr','section','article'].includes(tag)&&attr(n,'onClick'))nota('acessibilidade',n,`onClick em <${tag}> não funciona pelo teclado. Use button`)
    if(attr(n,'tabIndex')&&/[1-9]/.test(t(attr(n,'tabIndex')).split('=')[1]||'')&&!/-/.test(t(attr(n,'tabIndex'))))nota('acessibilidade',n,'tabIndex positivo muda a ordem natural')
    if(tag==='iframe'&&!attr(n,'title'))nota('acessibilidade',n,'iframe sem title')}
  }
  if(movel&&n.name==='JSXText'&&t(n).trim()){const pai=n.parent?.firstChild,nome=pai&&['JSXOpenTag'].includes(pai.name)?nomeTag(pai):'';if(['View','ScrollView','SafeAreaView','Pressable','KeyboardAvoidingView'].includes(nome)||!nome)nota('texto fora de Text',n,'Texto solto derruba a tela no aparelho')}
  if(movel&&n.name==='VariableName'&&['document','window','localStorage','sessionStorage','navigator'].includes(t(n)))nota('interface do navegador no aplicativo',n,`${t(n)} não existe em React Native`)
  if(n.name==='VariableDefinition'||n.name==='PropertyDefinition'){
   if(NOMESEG.test(t(n))){let v=n.nextSibling;while(v&&['TypeAnnotation','Equals',':','⚠'].includes(v.name))v=v.nextSibling;if(v?.name==='String'&&t(v).length>=8)nota('segredo no código',n,`${t(n)} com valor fixo. O pacote é público: guarde no servidor`)}}
  if(n.name==='String'&&/^['"`]\s*javascript:/i.test(t(n)))nota('conteúdo sem proteção',n,'Endereço javascript: executa código')
  if(n.name==='String'&&/^['"`]http:\/\/(?!localhost|127\.0\.0\.1)/.test(t(n))&&!teste)nota('conexão sem proteção',n,'Use https',movel?'alta':'média')
  if(n.name==='LineComment'&&/@ts-(?:ignore|nocheck)/.test(t(n))||n.name==='BlockComment'&&/@ts-(?:ignore|nocheck)/.test(t(n)))nota('verificação de tipos desligada',n,'Corrija o tipo em vez de calar o aviso')
  if(n.name==='TypeName'&&t(n)==='any'||n.name==='any')nota('tipo any',n,'Declare o tipo ou use unknown','média')
 }})
 s.split('\n').forEach((l,i)=>{if(SEGREDO.test(l))nota('segredo no código',i+1,'Valor com formato de credencial')})
}
const erros=[]
for(const f of codigo){
 try{execFileSync(ESB,['--loader='+f.split('.').pop(),'--jsx=automatic','--log-level=error','--tsconfig-raw={}'],{input:F[f],stdio:['pipe','ignore','pipe']})}
 catch(e){const m=String(e.stderr).match(/ERROR\]\s*(.*)\n[\s\S]*?<stdin>:(\d+)/);erros.push(`${f}:${m?m[2]:'?'} ${m?m[1]:'erro de sintaxe'}`);continue}
 analisa(f)
}
for(const f of Object.keys(F))if(!codigo.includes(f)&&SEGREDO.test(F[f]))achados.push({rule:'segredo no código',file:f,line:0,level:'alta',message:'Valor com formato de credencial'})
try{const p=JSON.parse(F['package.json']||'null');if(!p)throw 0
 for(const [n,v] of Object.entries({...p.dependencies,...p.devDependencies,...p.optionalDependencies,...p.peerDependencies}))if(PACOTES[n]!==v)achados.push({rule:'pacote fora da lista travada',file:'package.json',line:0,level:'alta',message:`${n} ${v}${PACOTES[n]?`: a versão travada é ${PACOTES[n]}`:' não está na lista'}`})
 for(const k of Object.keys(p.scripts||{}))if(/^(?:pre|post)?install$|^prepare$/.test(k))achados.push({rule:'comando de instalação',file:'package.json',line:0,level:'alta',message:`${k} rodaria sozinho ao instalar`})
}catch{achados.push({rule:'package.json',file:'package.json',line:0,level:'alta',message:'Arquivo ausente ou inválido'})}
const graves=achados.filter(a=>a.level==='alta')
out.sintaxe={status:erros.length?'falhou':'passou',log:erros.slice(0,10).join('\n')||`${codigo.length} arquivo(s) de código sem erro de sintaxe`}
out.qualidade={status:erros.length||graves.length?'falhou':'passou',issues:achados.slice(0,50),log:erros.length?'Não analisado por completo: corrija a sintaxe primeiro':graves.length?graves.slice(0,8).map(a=>`${a.file}:${a.line} ${a.rule}: ${a.message}`).join('\n'):`${achados.length} achado(s) sem gravidade alta`}
if(erros.length){out.tipos={status:'falhou',log:'Não conferido: corrija a sintaxe primeiro'};await entrega()}
const raiz=process.cwd()+'/projeto',saida=process.cwd()+'/saida'
for(const [f,v] of Object.entries(F)){mkdirSync(dirname(join(raiz,f)),{recursive:true});writeFileSync(join(raiz,f),v)}

// ---------- Tipos: as opções são as do executor; afrouxar o tsconfig do projeto não muda o resultado ----------
{
 const base={noEmit:true,strict:true,skipLibCheck:true,noUnusedLocals:true},cfg=join(raiz,'tsconfig.executor.json')
 writeFileSync(cfg,JSON.stringify({...(movel?{extends:PASTA+'/@react-native/typescript-config/tsconfig.json'}:{}),compilerOptions:movel?{...base,types:['jest']}:{...base,target:'ES2022',lib:['ES2022','DOM','DOM.Iterable'],module:'ESNext',moduleResolution:'Bundler',jsx:'react-jsx',noUncheckedIndexedAccess:true},include:['**/*'],exclude:['node_modules']}))
 symlinkSync(PASTA,join(raiz,'node_modules'))
 try{execFileSync(PASTA+'/@typescript/typescript-linux-arm64/lib/tsc',['-p',cfg,'--pretty','false'],{cwd:raiz,timeout:30000,maxBuffer:8e6,stdio:['ignore','pipe','pipe']});out.tipos={status:'passou',log:`TypeScript ${versao('typescript')}, modo estrito, sem erro`}}
 catch(e){const l=String(e.stdout||'').split('\n').filter(x=>/error TS/.test(x));out.tipos=l.length?{status:'falhou',log:l.slice(0,10).join('\n')+`\n${l.length} erro(s) de tipo`}:{status:'indisponível',log:'A conferência de tipos não terminou'}}
 unlinkSync(join(raiz,'node_modules'))
}

// ---------- React Native: testes e pacote de JavaScript das duas plataformas, no Node 22 restrito à pasta do projeto ----------
if(movel){
 const roda=(...a)=>{const r=join(raiz,'resultado-'+a.join('')+'.json')
  try{execFileSync(MUSL,[...NODE22,'--permission','--allow-addons','--disable-warning=SecurityWarning','--allow-fs-read=/opt/movel/','--allow-fs-read=/srv/movel136.cjs','--allow-fs-read='+raiz+'/','--allow-fs-write='+raiz+'/','--max-old-space-size=640','/srv/movel136.cjs',...a],{cwd:raiz,env:{HOME:raiz,TMPDIR:raiz,PATH:'/usr/bin:/bin',NODE_ENV:a[0]==='testes'?'test':'production'},timeout:70000,killSignal:'SIGKILL',maxBuffer:4e6,stdio:['ignore','ignore','pipe']});return JSON.parse(readFileSync(r,'utf8'))}
  catch(e){return {parou:e.code==='ETIMEDOUT'||e.signal,erro:limpo(e.stderr)||'O executor parou sem resultado'}}}
 const limpo=s=>String(s||'').replace(/\x1b\[[\d;]*m/g,'').split(raiz+'/').join('').split(PASTA+'/').join('')
 const testes=codigo.filter(f=>/\.test\.[jt]sx?$/.test(f)),t0=Date.now()
 if(!testes.length)out.testes={status:'sem teste',log:'O projeto não tem arquivo .test.tsx',cases:[],count:{passou:0,falhou:0,pulado:0}}
 else{
  const r=roda('testes'),casos=(r.casos||[]).map(c=>({...c,detail:limpo(c.detail).split('\n').filter(l=>!/^\s+at /.test(l)).join('\n').trim().slice(0,300)})),conta=k=>casos.filter(c=>c.status===k).length
  for(const f of testes)if(r.casos&&!/^src\//.test(f))casos.push({name:f,status:'falhou',detail:'Os testes precisam ficar em src'})
  out.testes=r.casos?{status:conta('falhou')?'falhou':conta('passou')?'passou':'sem teste',cases:casos.slice(0,60),count:{passou:conta('passou'),falhou:conta('falhou'),pulado:conta('pulado')},seconds:(Date.now()-t0)/1000,log:casos.map(c=>`${c.status} · ${c.name}${c.detail?': '+c.detail.split('\n')[0]:''}`).join('\n').slice(0,1800)+`\n${conta('passou')} passou, ${conta('falhou')} falhou`}
   :{status:r.parou?'indisponível':'falhou',log:r.parou?'Os testes não terminaram no tempo ou na memória do executor':r.erro.slice(0,1500),cases:[],count:{passou:0,falhou:0,pulado:0}}
 }
 out.pacote={};const linhas=[],h=createHash('sha256');let estado='passou'
 for(const p of ['android','ios']){const r=roda('pacote',p)
  if(r.bytes){const js=readFileSync(join(raiz,'saida',p+'.js'),'utf8');h.update(js+'\0');out.pacote[p+'.js']=js;linhas.push(`${p}: ${r.bytes} bytes de JavaScript`)}
  else{estado=r.parou&&estado==='passou'?'indisponível':r.parou?estado:'falhou';linhas.push(`${p}: `+(r.parou?'não terminou no tempo ou na memória do executor':r.erro.slice(0,700)))}}
 out.compilar={status:estado,log:linhas.join('\n'),...(estado==='passou'?{sha:h.digest('hex')}:{})};if(estado!=='passou')out.pacote={}
 await entrega()
}

// ---------- React: testes, pacote, tela e acessibilidade ----------
// O apoio dos testes é sempre o do executor: mudar o do projeto não muda o resultado.
if(F['src/apoio/teste.tsx']!==undefined)writeFileSync(join(raiz,'src/apoio/teste.tsx'),readFileSync('/srv/teste136.tsx'))
const junta=(entrada,modo)=>{try{execFileSync(ESB,[entrada,'--bundle','--outfile='+join(saida,modo,'app.js'),'--jsx=automatic','--format=iife','--target=es2022','--tsconfig-raw={}','--log-level=error','--legal-comments=none','--define:process.env.NODE_ENV="'+(modo==='pacote'?'production':'development')+'"',...(modo==='pacote'?['--minify']:['--jsx-dev'])],{cwd:raiz,env:{NODE_PATH:'/opt/react/node_modules',HOME:process.cwd()},stdio:['ignore','ignore','pipe']});return ''}
 catch(e){return String(e.stderr||e).split('\n').filter(l=>/ERROR|^\s+\S+:\d+/.test(l)).slice(0,6).join('\n')||'Falha ao montar o pacote'}}
const navegador=await chromium.launch({executablePath:'/usr/bin/chromium',args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-first-run','--disable-extensions']})
const le=(...p)=>existsSync(join(saida,...p))?readFileSync(join(saida,...p),'utf8'):''
async function pagina(modo,tamanho,html){
 const p=await navegador.newPage({viewport:tamanho,reducedMotion:'reduce',locale:'pt-BR'}),falhas=[];p.setDefaultTimeout(5000)
 p.on('pageerror',e=>falhas.push(String(e.message).split('\n')[0]));p.on('console',m=>m.type()==='error'&&falhas.push(m.text().slice(0,200)))
 await p.route('**/*',r=>{const u=new URL(r.request().url());if(u.origin!=='http://projeto.invalid'){falhas.push('Tentou acessar a rede: '+u.origin);return r.abort()}
  if(u.pathname==='/app.js')return r.fulfill({contentType:'text/javascript; charset=utf-8',body:le(modo,'app.js')})
  if(u.pathname==='/app.css')return r.fulfill({contentType:'text/css; charset=utf-8',body:le(modo,'app.css')})
  if(u.pathname==='/')return r.fulfill({contentType:'text/html; charset=utf-8',body:html})
  return r.fulfill({status:u.pathname==='/favicon.ico'?204:404,body:''})})
 await p.goto('http://projeto.invalid/',{waitUntil:'load'});return [p,falhas]
}
try{
 out.navegador=navegador.version()
 const testes=codigo.filter(f=>/\.test\.[jt]sx?$/.test(f)).sort(),t0=Date.now()
 if(!testes.length)out.testes={status:'sem teste',log:'O projeto não tem arquivo .test.tsx',cases:[],count:{passou:0,falhou:0,pulado:0}}
 else{
  let casos=[],nota=''
  for(const f of testes){
   const e=junta(f,'teste');if(e){casos.push({name:f,status:'falhou',detail:e});continue}
   const [p,falhas]=await pagina('teste',{width:390,height:844},'<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Testes</title><link rel="stylesheet" href="/app.css"><body><script src="/app.js"></script></body></html>')
   const r=await Promise.race([p.evaluate(()=>globalThis.__rodaTestes?.()),new Promise(k=>setTimeout(()=>k(null),20000).unref())]).catch(x=>(falhas.push(String(x.message).split('\n')[0]),null))
   if(!r?.length)casos.push({name:f,status:'falhou',detail:falhas[0]||'Nenhum teste registrado ou tempo esgotado'})
   else{casos.push(...r.map(c=>({name:c.name,status:c.status,detail:String(c.detail||'').slice(0,300)})));if(falhas.length&&r.every(c=>c.status==='passou'))casos.push({name:f+' sem erro no console',status:'falhou',detail:falhas[0]})}
   await p.close()
  }
  const conta=k=>casos.filter(c=>c.status===k).length
  out.testes={status:conta('falhou')?'falhou':conta('passou')?'passou':'sem teste',cases:casos.slice(0,60),count:{passou:conta('passou'),falhou:conta('falhou'),pulado:conta('pulado')},seconds:(Date.now()-t0)/1000,log:nota+casos.map(c=>`${c.status} · ${c.name}${c.detail?': '+c.detail:''}`).join('\n').slice(0,1800)+`\n${conta('passou')} passou, ${conta('falhou')} falhou`}
 }
 const entrada=['src/main.tsx','src/main.jsx'].find(f=>F[f]),e=entrada?junta(entrada,'pacote'):'Falta src/main.tsx'
 if(e)out.compilar={status:'falhou',log:e}
 else{
  const js=le('pacote','app.js'),css=le('pacote','app.css'),base=(F['index.html']||'').replace(/<script\b[^>]*><\/script>/g,''),html=base.includes('</head>')?base.replace('</head>',(css?'<link rel="stylesheet" href="/app.css">':'')+'<script defer src="/app.js"></script></head>'):''
  if(!html)out.compilar={status:'falhou',log:'Falta index.html com <head>'}
  else{
   out.compilar={status:'passou',log:`app.js ${js.length} bytes · app.css ${css.length} bytes`,sha:createHash('sha256').update(js+'\0'+css+'\0'+html).digest('hex')};out.pacote={'index.html':html,'app.js':js,...(css?{'app.css':css}:{})}
   const ruins=[],erros=[];out.capturas={}
   for(const [nome,tam] of [['celular',{width:390,height:844}],['computador',{width:1280,height:850}]]){
    const [p,falhas]=await pagina('pacote',tam,html);await p.waitForTimeout(400)
    ruins.push(...(await p.evaluate(confere)).map(x=>`${nome}: ${x}`));erros.push(...falhas)
    out.capturas[nome]=(await p.screenshot({fullPage:false})).toString('base64');await p.close()
   }
   out.acessibilidade={status:ruins.length?'falhou':'passou',log:[...new Set(ruins)].slice(0,12).join('\n')||'Nomes, rótulos, contraste, alvo de toque e largura conferidos em 390 e 1280 px'}
   out.captura={status:erros.length?'falhou':'passou',log:[...new Set(erros)].slice(0,6).join('\n')||'Telas de 390 e 1280 px, sem erro no console e sem acesso à rede'}
  }
 }
}finally{await navegador.close()}
// Conferência na tela pronta: o que só dá para ver depois de desenhar.
function confere(){
 const r=[],ve=e=>{const b=e.getBoundingClientRect(),s=getComputedStyle(e);return b.width>0&&b.height>0&&s.visibility!=='hidden'&&s.display!=='none'}
 const quem=e=>`<${e.tagName.toLowerCase()}> ${(e.textContent||e.getAttribute('name')||'').trim().slice(0,30)}`
 const nome=e=>(e.getAttribute('aria-label')||(e.getAttribute('aria-labelledby')||'').split(' ').map(i=>document.getElementById(i)?.textContent||'').join(' ').trim()||[...(e.labels||[])].map(l=>l.textContent).join(' ').trim()||(e.matches('input,select,textarea')?e.title:e.textContent.trim()||[...e.querySelectorAll('img')].map(i=>i.alt).join(' ').trim()||e.title)||'').trim()
 if(!document.documentElement.lang)r.push('Falta o idioma da página (lang)')
 if(!document.title.trim())r.push('Falta o título da página')
 if([...document.querySelectorAll('h1')].filter(ve).length!==1)r.push('A tela precisa de um título principal (h1)')
 if(!document.querySelector('main'))r.push('Falta a região principal (main)')
 if(document.documentElement.scrollWidth>innerWidth+1)r.push('A tela rola para o lado')
 const ids=[...document.querySelectorAll('[id]')].map(e=>e.id);for(const i of new Set(ids.filter((x,k)=>ids.indexOf(x)!==k)))r.push('Identificador repetido: '+i)
 for(const e of document.querySelectorAll('a[href],button,input:not([type=hidden]),select,textarea,[role=button]'))if(ve(e)){if(!nome(e))r.push('Controle sem nome: '+quem(e));const b=e.getBoundingClientRect();if(b.height<24||b.width<24)r.push('Alvo de toque menor que 24 px: '+quem(e))}
 for(const e of document.querySelectorAll('img'))if(!e.hasAttribute('alt'))r.push('Imagem sem alt')
 const cor=t=>{const m=t.match(/[\d.]+/g).map(Number);return [m[0],m[1],m[2],m[3]??1]},luz=c=>{const f=c.slice(0,3).map(v=>(v/=255)<=.03928?v/12.92:((v+.055)/1.055)**2.4);return .2126*f[0]+.7152*f[1]+.0722*f[2]}
 const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n
 while(n=w.nextNode()){const e=n.parentElement;if(!n.data.trim()||!ve(e)||e.closest(':disabled'))continue
  const s=getComputedStyle(e);if(!/^rgb/.test(s.color))continue
  let f=e,fundo=[255,255,255,1];while(f){const c=getComputedStyle(f).backgroundColor;if(/^rgb/.test(c)&&cor(c)[3]===1){fundo=cor(c);break}f=f.parentElement}
  const a=luz(cor(s.color)),b=luz(fundo),k=(Math.max(a,b)+.05)/(Math.min(a,b)+.05),px=parseFloat(s.fontSize),grande=px>=24||px>=18.66&&+s.fontWeight>=700
  if(k<(grande?3:4.5))r.push(`Contraste ${k.toFixed(1)} em “${n.data.trim().slice(0,30)}”`)}
 return [...new Set(r)]
}
await entrega()
