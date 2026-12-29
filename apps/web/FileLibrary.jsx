import React,{useState} from 'react'
import {AreaTexto,Botao} from './componentes/base.jsx'
import {Field,Form,Marca,Marcas} from './campos.jsx'
import {Campo,Tabela} from './Pecas.jsx'
import {Ato,Bloco,Colecao,Consulta,Item,baixar,dataHora} from './Colecao.jsx'
const KINDS={'Texto e dados':['CSV','TSV','JSON','YAML','TXT','MD'],'PDF e imagens':['PDF','PNG','JPEG','TIFF'],'XML e WSDL':['XML','WSDL'],'OpenAPI':['OpenAPI'],'Arquivos antigos':['DOC','XLS']}
const SOBRE={'Texto e dados':'Confere o arquivo e entrega uma cópia segura para abrir em planilha.','PDF e imagens':'Lê o texto do documento ou da foto. Confira a leitura antes de usar.','XML e WSDL':'Diz se o arquivo está correto e explica o que ele traz.',OpenAPI:'Lê a descrição de um serviço e cria ferramentas em rascunho.','Arquivos antigos':'Converte DOC e XLS em uma cópia de formato atual.','Página de divulgação':'Monta uma página simples, sem publicar nada.'}
const read=file=>new Promise((ok,fail)=>{const r=new FileReader();r.onload=()=>ok(String(r.result).split(',')[1]);r.onerror=fail;r.readAsDataURL(file)})
async function pedido(f,d){
  const file=d.get('file'),kind=f.kind;if(!file?.size)throw Error('Escolha um arquivo.')
  if(file.size>200000)throw Error('O arquivo passa do limite de 200 KB.')
  const a={name:file.name,data:await read(file)}
  if(['PDF','PNG','JPEG','TIFF'].includes(kind))return {op:'ocr',...a,rotate:+(f.rotate||0),languages:d.getAll('lang'),straighten:!!f.straighten,searchable:!!f.searchable}
  if(['XML','WSDL'].includes(kind)){const x=d.get('xsd');return {op:'xml',...a,...(x?.size?{xsd:await read(x)}:{})}}
  return kind==='OpenAPI'?{op:'openapi',...a}:{op:['DOC','XLS'].includes(kind)?'legacy':'inspect',...a,kind}
}
function Leitura({r,send,fechar}){
  const [width,setWidth]=useState(390),avisos=(r.warnings||[]).map(w=><p key={w} role="note">{w}</p>)
  return <article className="resultado" aria-label="Resultado">
   {r.op==='inspect'&&<><h3>{r.format} · {r.encoding} · {r.rows??r.lines} linhas</h3>{r.columns&&<p>Separador “{r.delimiter}” · {r.header?'com':'sem'} cabeçalho · colunas {r.columns.join(', ')}</p>}{r.types&&<Tabela titulo="Tipos encontrados" colunas={['Coluna','Tipos']} linhas={Object.entries(r.types).map(([k,v])=>[k,v.join(', ')])}/>}{avisos}
    {r.export&&<Botao type="button" onClick={()=>baixar(r.export,'copia-protegida.csv',true,'text/csv')}>Baixar CSV protegido</Botao>}</>}
   {r.op==='ocr'&&<><h3>{r.engine} · {r.status}</h3><ul>{r.pages.map(p=><li key={p.page}>Página {p.page} · {p.origin} · certeza {p.confidence??'texto do próprio arquivo'}{p.angle?` · inclinação corrigida em ${String(Math.abs(p.angle)).replace('.',',')}°`:''}{p.review?' · confira':''}</li>)}</ul>{r.searchable?<><Botao type="button" onClick={()=>baixar(r.searchable,'pesquisavel.pdf')}>Baixar PDF pesquisável</Botao><p className="ajuda">O texto por baixo da imagem é o da leitura automática, sem as suas correções.</p></>:r.searchable===''&&<p role="note">O PDF pesquisável ficou acima de 2 MB. Envie menos páginas por vez.</p>}<Consulta titulo="Texto lido"><pre tabIndex={0}>{r.markdown}</pre></Consulta><p role="note">Quem processou não aprova. Outra pessoa confere e aprova em Cópias e relatórios recentes, com o botão Conferir leitura.</p></>}
   {r.op==='xml'&&<><h3>{r.valid?'Válido':'Inválido'}{r.root?' · raiz '+r.root:''}</h3>{r.errors?.map((e,i)=><p key={i} role="alert">Linha {e.line}, coluna {e.column}: {e.message}</p>)}{r.wsdl&&<><p>Operações: {r.wsdl.operations.map(o=>o.name).join(', ')} · {r.wsdl.calls}</p><Consulta titulo="Documentação"><pre tabIndex={0}>{r.documentation}</pre></Consulta></>}{r.pretty&&<Consulta titulo="XML organizado"><pre tabIndex={0}>{r.pretty}</pre></Consulta>}</>}
   {r.op==='openapi'&&<><h3>{r.title} · {r.valid?'válido':'inválido'} · {r.calls}</h3>{r.errors.map(e=><p key={e} role="alert">{e}</p>)}
    <Form op="tools" send={send} title="Criar ferramentas em rascunho" prepara={(f,d)=>({id:r.id,operations:d.getAll('op'),hosts:[f.host],credential:f.credential})}><Marcas name="op" label="Operações" options={r.operations.map(o=>({id:o.id,name:`${o.method} ${o.path} · ${o.mutation?'grava, exige aprovação':'só consulta'}`}))}/><Field name="host" label="Destino permitido (domínio de teste)" placeholder="servico.invalid"/><Field name="credential" label="Referência da credencial no cofre" placeholder="cofre/servico" ajuda="Só o nome. Nunca escreva a senha."/></Form>
    <Consulta titulo="Documentação gerada"><pre tabIndex={0}>{r.documentation}</pre></Consulta></>}
   {r.op==='legacy'&&<><h3>Cópia em {r.format}</h3><p>O original não foi alterado.</p>{avisos}<Botao type="button" onClick={()=>baixar(r.content,'copia.'+r.format.toLowerCase())}>Baixar cópia</Botao></>}
   {r.op==='landing'&&<><h3>Versão {r.version} · contraste {r.checks.contrast_text}:1 · {r.checks.scripts} scripts · {r.checks.external} recursos externos</h3><div role="group" aria-label="Largura da prévia" className="acoes">{[390,800,1280].map(w=><Botao type="button" key={w} aria-pressed={w===width} onClick={()=>setWidth(w)}>{w} px</Botao>)}</div>
    <div className="rolavel" tabIndex={0} role="region" aria-label="Prévia da página"><iframe title="Prévia isolada da landing page" sandbox="" srcDoc={r.html} style={{width,height:480}}/></div><Ato op="export-landing" args={{id:r.id}} depois={z=>baixar(z.content,z.name,true,'application/zip')}>Exportar ZIP</Ato></>}
   <Botao type="button" onClick={fechar}>Fechar resultado</Botao></article>
}
// Quem confere não é quem processou: o texto e o botão ficam no registro, à vista de todos.
function Conferir({x}){
  const [texto,muda]=useState(x.markdown||''),pronto=x.state==='Aprovado'
  return <><Campo rotulo="Texto para revisão humana" ajuda={pronto?'Leitura aprovada.':'Compare com o original e corrija o que a leitura errou.'}>{l=><AreaTexto {...l} rows="10" readOnly={pronto} value={texto} onChange={e=>muda(e.target.value)}/>}</Campo>{!pronto&&<Ato op="approve-ocr" args={{id:x.id,markdown:texto}} principal>Aprovar como outra pessoa</Ato>}</>
}
export default function FileLibrary({data,send}){
  const [group,setGroup]=useState('Texto e dados'),[r,show]=useState(),grupos=[...Object.keys(KINDS),'Página de divulgação']
  return <section>
   <h2>Biblioteca de arquivos</h2>
   <p>Lê, confere e converte arquivos de até 200 KB, sem acesso à internet. O original nunca muda: cada resultado é uma cópia.</p>
   <div role="group" aria-label="O que você quer fazer" className="conteudo-acoes">{grupos.map(g=><Botao type="button" key={g} aria-pressed={g===group} onClick={()=>{setGroup(g);show(null)}}>{g}</Botao>)}</div>
   <p>{SOBRE[group]}</p>
   {KINDS[group]?<Form key={group} send={send} title="Processar cópia" prepara={pedido} fazer={async({op,kind,...a})=>{show(null);const x=await send(op,kind?{...a,kind}:a);if(x)show({...x,op});return x}}>
    <Field name="kind" label="Tipo" options={KINDS[group]} value={KINDS[group][0]}/><Field name="file" label="Arquivo" type="file"/>
    {group==='PDF e imagens'&&<><Field name="rotate" label="Girar a imagem" options={['0','90','180','270'].map(id=>({id,name:id+' graus'}))} value="0"/><Marcas name="lang" label="Idiomas do texto" options={[{id:'por',name:'Português'},{id:'eng',name:'Inglês'}]} value={['por','eng']}/><Marca name="straighten" label="Corrigir a inclinação da página" value ajuda="Endireita foto ou digitalização torta em até 12 graus antes de ler."/><Marca name="searchable" label="Gerar PDF pesquisável" ajuda="A página continua igual e passa a permitir busca e cópia do texto."/></>}
    {group==='XML e WSDL'&&<Field name="xsd" label="Arquivo XSD para conferir" type="file" optional ajuda="O XSD diz como o XML deve ser."/>}</Form>
   :<Form op="landing" send={send} title="Gerar nova versão" prepara={f=>({name:f.name,title:f.title,...Object.fromEntries(['subtitle','description','cta','contact','briefing'].map(k=>[k,f[k]||''])),sections:[1,2,3].map(i=>({title:f['s'+i+'t'],text:f['s'+i]})).filter(x=>x.title&&x.text),fg:f.fg,bg:f.bg,accent:f.accent})} fazer={async a=>{const x=await send('landing',a);if(x)show({...x,op:'landing'});return x}}>
    <Field name="name" label="Identificador" pattern="[a-z0-9\-]{3,40}" placeholder="minha-pagina" ajuda="Letras minúsculas, números e hífen."/><Field name="title" label="Título"/><Field name="subtitle" label="Subtítulo" optional/><Field name="description" label="Descrição (metadados)" optional ajuda="O texto que aparece em um buscador."/><Field name="cta" label="Chamada" value="Fale conosco" optional/><Field name="contact" label="Contato" optional/><Field name="briefing" label="Para que serve a página" type="longo" optional/>
    {[1,2,3].map(i=><fieldset key={i}><legend>Seção {i}</legend><Field name={'s'+i+'t'} label="Título da seção" optional/><Field name={'s'+i} label="Texto da seção" type="longo" optional/></fieldset>)}
    <Field name="fg" label="Cor do texto" type="color" value="#1b1f24"/><Field name="bg" label="Cor do fundo" type="color" value="#ffffff"/><Field name="accent" label="Cor de destaque" type="color" value="#0b5cad"/></Form>}
   {r&&<Leitura key={r.id||r.version} r={r} send={send} fechar={()=>show(null)}/>}
   <Colecao de="items" nome={['cópia','cópias']} titulo="Cópias e relatórios recentes" ordem="recentes" filtros={{kind:'Tipo'}} chave="at" vazio={['Nenhuma cópia','Processe um arquivo para ver o relatório aqui.']}>{x=><Item key={x.id+x.at} titulo={x.name} selo={x.kind} linhas={[[x.state||x.target||x.source,x.actor,dataHora(x.at)].filter(Boolean).join(' · ')]} {...(x.kind==='ocr'&&{rotulo:x.state==='Aprovado'?'Ver leitura':'Conferir leitura',detalhe:()=><Conferir key={x.at} x={x}/>})}/>}</Colecao>
   <Bloco titulo="O que cada formato permite" aberto={false}><Tabela titulo="Formatos" colunas={['Formato','Ler','Editar','Criar','Converter','Exportar']} linhas={Object.entries(data.capabilities).map(([k,v])=>[k,...['ler','editar','criar','converter','exportar'].map(c=>v[c])])}/></Bloco>
  </section>
}
