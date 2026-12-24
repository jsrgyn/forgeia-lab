import React,{useState} from 'react'
const KINDS={'Texto e dados':['CSV','TSV','JSON','YAML','TXT','MD'],'PDF e imagens (OCR)':['PDF','PNG','JPEG','TIFF'],'XML, XSD e WSDL':['XML','WSDL'],
  'OpenAPI':['OpenAPI'],'Legados':['DOC','XLS']}
const read=file=>new Promise((ok,fail)=>{const r=new FileReader();r.onload=()=>ok(String(r.result).split(',')[1]);r.onerror=fail;r.readAsDataURL(file)})
const download=(name,b64,type)=>{const a=document.createElement('a');a.href=`data:${type};base64,${b64}`;a.download=name;a.click()}

export default function FileLibrary({data,send}){
  const [group,setGroup]=useState('Texto e dados')
  const [result,show]=useState()
  const [error,setError]=useState('')
  const [width,setWidth]=useState(390)
  const [edited,setEdited]=useState('')
  async function run(e){
    e.preventDefault();setError('');show(null)
    const f=new FormData(e.currentTarget),file=f.get('file'),kind=f.get('kind')
    if(!file?.size)return setError('Escolha um arquivo')
    if(file.size>200000)return setError('Arquivo acima de 200 KB')
    const args={name:file.name,data:await read(file)}
    let op='inspect'
    if(['PDF','PNG','JPEG','TIFF'].includes(kind)){op='ocr';args.rotate=Number(f.get('rotate')||0);args.languages=f.getAll('lang')}
    else if(['XML','WSDL'].includes(kind)){op='xml';const x=f.get('xsd');if(x?.size)args.xsd=await read(x)}
    else if(kind==='OpenAPI')op='openapi'
    else if(['DOC','XLS'].includes(kind)){op='legacy';args.kind=kind}
    else args.kind=kind
    const r=await send(op,args)
    if(r){show({...r,op});setEdited(r.markdown||'')}
  }
  async function landing(e){
    e.preventDefault()
    const f=Object.fromEntries(new FormData(e.currentTarget))
    const sections=[1,2,3].map(i=>({title:f['s'+i+'t'],text:f['s'+i]})).filter(x=>x.title&&x.text)
    const r=await send('landing',{name:f.name,title:f.title,subtitle:f.subtitle,description:f.description,cta:f.cta,contact:f.contact,
      briefing:f.briefing,sections,fg:f.fg,bg:f.bg,accent:f.accent})
    if(r)show({...r,op:'landing'})
  }
  return <section style={{overflowWrap:'anywhere'}}>
   <h2>Biblioteca de arquivos</h2>
   <p>Leitura, OCR, validação e conversão no serviço isolado sem rede. O original nunca é alterado: cada resultado é uma cópia com relatório. Limite de 200 KB.</p>
   <details><summary>Matriz de capacidades</summary><div style={{overflowX:'auto'}}><table><thead><tr><th>Formato</th><th>Ler</th><th>Editar</th><th>Criar</th><th>Converter</th><th>Exportar</th></tr></thead>
    <tbody>{Object.entries(data.capabilities).map(([k,v])=><tr key={k}><td>{k}</td>{['ler','editar','criar','converter','exportar'].map(c=><td key={c}>{v[c]}</td>)}</tr>)}</tbody></table></div></details>
   <div role="tablist">{[...Object.keys(KINDS),'Landing page'].map(g=><button key={g} role="tab" aria-selected={g===group} onClick={()=>{setGroup(g);show(null)}}>{g}</button>)}</div>
   {group!=='Landing page'&&<form onSubmit={run} className="decision">
    <label>Tipo<select name="kind">{KINDS[group].map(k=><option key={k}>{k}</option>)}</select></label>
    <label>Arquivo<input type="file" name="file" required/></label>
    {group==='PDF e imagens (OCR)'&&<><label>Rotação<select name="rotate">{[0,90,180,270].map(x=><option key={x}>{x}</option>)}</select></label>
     <fieldset><legend>Idiomas</legend><label><input type="checkbox" name="lang" value="por" defaultChecked/>Português</label><label><input type="checkbox" name="lang" value="eng" defaultChecked/>Inglês</label></fieldset></>}
    {group==='XML, XSD e WSDL'&&<label>XSD para validar (opcional)<input type="file" name="xsd"/></label>}
    <button>Processar cópia</button></form>}
   {error&&<p role="alert">{error}</p>}
   {result?.op==='inspect'&&<article><h3>{result.format} · {result.encoding} · {result.rows??result.lines} linhas</h3>
    {result.columns&&<p>Delimitador “{result.delimiter}” · cabeçalho {result.header?'sim':'não'} · colunas {result.columns.join(', ')}</p>}
    {result.types&&Object.entries(result.types).map(([k,v])=><p key={k}>{k} · {v.join(', ')}</p>)}
    {result.warnings.map(w=><p key={w} role="note">{w}</p>)}
    {result.export&&<button onClick={()=>download('copia-protegida.csv',result.export,'text/csv')}>Baixar CSV protegido</button>}</article>}
   {result?.op==='ocr'&&<article><h3>{result.engine} · {result.status}</h3>
    <div style={{display:'grid',gridTemplateColumns:'repeat(auto-fit,minmax(16rem,1fr))',gap:'1rem'}}>
     <div>{result.pages.map(p=><p key={p.page}>Página {p.page} · {p.origin} · confiança {p.confidence??'texto nativo'}{p.review?' · revisar':''}</p>)}</div>
     <label>Texto para revisão humana<textarea rows="10" value={edited} onChange={e=>setEdited(e.target.value)}/></label></div>
    <button onClick={()=>send('approve-ocr',{id:result.id,markdown:edited})}>Aprovar como outra pessoa</button>
    <p>Leitura incerta nunca vira regra aprovada sem revisão.</p></article>}
   {result?.op==='xml'&&<article><h3>{result.valid?'Válido':'Inválido'}{result.root?' · raiz '+result.root:''}</h3>
    {result.errors?.map((e,i)=><p key={i} role="alert">Linha {e.line}, coluna {e.column}: {e.message}</p>)}
    {result.wsdl&&<><p>Operações: {result.wsdl.operations.map(o=>o.name).join(', ')} · {result.wsdl.calls}</p><pre style={{whiteSpace:'pre-wrap'}}>{result.documentation}</pre></>}
    {result.pretty&&<details><summary>XML formatado</summary><pre style={{whiteSpace:'pre-wrap'}}>{result.pretty}</pre></details>}</article>}
   {result?.op==='openapi'&&<article><h3>{result.title} · {result.valid?'válido':'inválido'} · {result.calls}</h3>
    {result.errors.map(e=><p key={e} role="alert">{e}</p>)}
    <form onSubmit={e=>{e.preventDefault();const f=new FormData(e.currentTarget);send('tools',{id:result.id,operations:f.getAll('op'),hosts:[f.get('host')],credential:f.get('credential')})}}>
     {result.operations.map(o=><label key={o.id}><input type="checkbox" name="op" value={o.id}/>{o.method} {o.path} · {o.mutation?'mutação, exige aprovação':'consulta'}</label>)}
     <label>Destino permitido (domínio de teste)<input name="host" required placeholder="servico.invalid"/></label>
     <label>Referência da credencial no cofre<input name="credential" required placeholder="cofre/servico"/></label>
     <button>Criar ferramentas em rascunho</button></form>
    <details><summary>Documentação gerada</summary><pre style={{whiteSpace:'pre-wrap'}}>{result.documentation}</pre></details></article>}
   {result?.op==='legacy'&&<article><h3>Cópia {result.format} · original preservado {result.original.slice(0,12)}</h3>
    {result.warnings.map(w=><p key={w} role="note">{w}</p>)}
    <button onClick={()=>download('copia.'+result.format.toLowerCase(),result.content,'application/octet-stream')}>Baixar cópia</button></article>}
   {group==='Landing page'&&<form onSubmit={landing} className="decision">
    <label>Identificador<input name="name" required pattern="[a-z0-9\-]{3,40}" defaultValue="horta-ficticia"/></label>
    <label>Briefing<textarea name="briefing" defaultValue="Apresentar a horta fictícia e o prazo de revisão das mudas."/></label>
    <label>Título<input name="title" required defaultValue="Horta Fictícia"/></label>
    <label>Subtítulo<input name="subtitle" defaultValue="Mudas revisadas a cada quarenta dias"/></label>
    <label>Descrição (metadados)<input name="description" defaultValue="Página de demonstração sem dados reais"/></label>
    <label>Chamada<input name="cta" defaultValue="Fale conosco"/></label><label>Contato fictício<input name="contact" defaultValue="Atendimento fictício"/></label>
    {[1,2,3].map(i=><fieldset key={i}><legend>Seção {i}</legend><label>Título<input name={'s'+i+'t'} defaultValue={i===1?'Como funciona':''}/></label>
     <label>Texto<textarea name={'s'+i} defaultValue={i===1?'Plantio e revisão periódica.':''}/></label></fieldset>)}
    <label>Texto<input type="color" name="fg" defaultValue="#1b1f24"/></label><label>Fundo<input type="color" name="bg" defaultValue="#ffffff"/></label>
    <label>Destaque<input type="color" name="accent" defaultValue="#0b5cad"/></label>
    <button>Gerar nova versão</button><p>Formulário, rastreamento e publicação ficam desligados.</p></form>}
   {result?.op==='landing'&&<article><h3>Versão {result.version} · contraste {result.checks.contrast_text}:1 · {result.checks.scripts} scripts · {result.checks.external} recursos externos</h3>
    <div role="group" aria-label="Largura da prévia">{[390,800,1280].map(w=><button key={w} aria-pressed={w===width} onClick={()=>setWidth(w)}>{w} px</button>)}</div>
    <div style={{overflowX:'auto'}}><iframe title="Prévia isolada da landing page" sandbox="" srcDoc={result.html} style={{width:width,maxWidth:'none',height:480,border:'1px solid'}}/></div>
    <button onClick={async()=>{const z=await send('export-landing',{id:result.id});if(z)download(z.name,z.content,'application/zip')}}>Exportar ZIP</button></article>}
   <details><summary>Cópias e relatórios recentes</summary>{data.items.slice().reverse().map(x=><p key={x.id+x.at}>{x.kind} · {x.name} · {x.state||x.target||x.source||''}</p>)}</details>
  </section>
}
