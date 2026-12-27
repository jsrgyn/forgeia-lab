import React,{useContext,useState} from 'react'
import Autoria from './Autoria.jsx'
import {CodeEditor,Preview} from './Markdown84.jsx'
import {Field,Form,Marcas} from './campos.jsx'
import {Dados,Tabela} from './Pecas.jsx'
import {Ato,Colecao,Consulta,EscolhaDe,Item,MarcasDe,Operacao,Paginas,Tela,baixar,dataHora,usePagina} from './Colecao.jsx'
// As instruções do perfil usam o mesmo editor da biblioteca editorial.
function MdField({name,label,defaultValue}){
  const [value,setValue]=useState(defaultValue||''),[show,setShow]=useState(false)
  return <fieldset><legend>{label}</legend><input type="hidden" name={name} value={value}/><button type="button" aria-pressed={show} onClick={()=>setShow(!show)}>{show?'Editar Markdown':'Prévia'}</button>
    <CodeEditor hidden={show} value={value} onChange={setValue} label={label}/>{show&&<Preview value={value} label={'Prévia · '+label}/>}</fieldset>
}
const TABS=['Perfis','Fichas','Matriz','Avaliação e escolha','Níveis','Catálogo','Coleções','Importar e exportar']
const LISTAS=[['responsibilities','Responsabilidades'],['required','Conhecimentos obrigatórios'],['technical','Competências técnicas'],['priorities','Prioridades'],['skills','Habilidades'],['tools','Ferramentas recomendadas'],['rag','Bases de conhecimento'],['documents','Documentos'],['quality','Critérios de qualidade'],['criteria','Critérios de avaliação']]
const NOMES={name:'Nome',function:'Função',area:'Área',description:'Descrição',objective:'Objetivo',communication:'Estilo de comunicação',methodology:'Metodologia',autonomy:'Nível de autonomia',limits:'Limites',instructions:'Instruções',behaviors:'Comportamentos',...Object.fromEntries(LISTAS)}
const list=v=>String(v||'').split('\n').map(x=>x.trim()).filter(Boolean),ALIAS='[a-z][a-z0-9\\-]{2,39}'
function Editor({data,send,item,people}){
  const v=k=>item?.[k]??'',texto=(k,label,mais={})=><Field name={k} label={label} value={v(k)} optional {...mais}/>
  const prepara=(f,d)=>({...Object.fromEntries(['function','area','description','objective','communication','methodology','autonomy','limits','instructions'].map(k=>[k,''])),...f,...Object.fromEntries(LISTAS.map(([k])=>[k,list(f[k])])),behaviors:d.getAll('behaviors'),parents:d.getAll('parents'),competences:item?.competences||[]})
  return <Form op={item?'edit':'create'} send={send} title={item?'Salvar nova versão':'Criar rascunho'} extra={item?{id:item.id,version:item.version}:{}} prepara={prepara}>
   {texto('name','Nome',{optional:false})}{texto('alias','Alias',{optional:false,pattern:ALIAS,ajuda:'Letras minúsculas, números e hífen.'})}<Field name="type" label="Tipo" options={['Personalidade','Especialização']} value={v('type')||'Especialização'} ajuda="Personalidade é o jeito de trabalhar. Especialização é o que o agente sabe."/><Field name="owner" label="Responsável humano" options={people} value={v('owner')||people[0]}/>
   {texto('function','Profissão ou função',{list:'profissoes'})}<datalist id="profissoes">{data.professions.map(x=><option key={x} value={x}/>)}</datalist>{texto('area','Área')}{texto('description','Descrição')}{texto('objective','Objetivo')}{texto('communication','Estilo de comunicação')}{texto('methodology','Metodologia')}
   <Field name="autonomy" label="Nível de autonomia" options={data.levels.map(x=>x.name)} value={v('autonomy')} optional vazio="Herdar"/>{texto('limits','Limites')}
   <MarcasDe name="parents" label="Herda de" de="profiles" filtro={p=>p.id!==item?.id&&p.state!=='Arquivado'} marcadas={item?.parent_names||[]} ajuda="O que ficar vazio aqui vem dos perfis marcados."/><Marcas name="behaviors" label="Comportamentos" options={data.behaviors} value={item?.behaviors}/>
   <details><summary>Conhecimentos, ferramentas e critérios</summary>{LISTAS.map(([k,t])=><Field key={k} name={k} label={t} type="longo" value={(item?.[k]||[]).join('\n')} optional ajuda="Um por linha."/>)}</details>
   <MdField name="instructions" label="Instruções em Markdown" defaultValue={v('instructions')}/></Form>
}
function Profile({p,data,send,people}){
  const t=useContext(Tela),e=p.effective||{},x={id:p.id},vivo=p.state!=='Arquivado'
  return <Item id={p.id} nome={'Perfil '+p.name} titulo={`${p.name} · ${p.type} · ${p.state} · v${p.version}`} selo={p.state} linhas={[`${p.function||'sem função'} · responsável ${p.owner}`,(e.chain||[]).length>1&&'Herda de '+e.chain.join(' → '),p.description]} rotulo="Abrir perfil" acoes={p.state==='Rascunho'||p.state==='Inativo'?<Ato op="activate" args={x} principal>Ativar</Ato>:null} detalhe={()=><><Autoria session={t.session} tipo="Personas" id={p.id}/>
   {e.conflicts?.length>0&&<p role="alert">Conflito em {e.conflicts.map(k=>NOMES[k]||k).join(', ')}. Escreva o valor neste perfil antes de ativar.</p>}
   <div className="acoes">{p.state==='Ativo'&&<Ato op="inactivate" args={x} confirma="Os agentes deixam de usar este perfil.">Inativar</Ato>}{vivo&&<Ato op="archive" args={x} perigo confirma="O perfil sai das listas. O histórico continua guardado.">Arquivar</Ato>}</div>
   <Consulta titulo="O que vale e de onde vem"><Tabela titulo="Valores do perfil" colunas={['Campo','Valor','Origem']} linhas={Object.entries(e.origins||{}).filter(([k])=>k!=='instructions').map(([k,o])=>[NOMES[k]||k,Array.isArray(e[k])?e[k].join(', '):String(e[k]).slice(0,300),o])}/><p>Comportamentos: {(e.behaviors||[]).join(', ')||'nenhum'} · bases de conhecimento: {(e.rag||[]).join(', ')||'nenhuma'}</p>{e.instructions&&<Preview value={e.instructions} label={'Instruções de '+p.name}/>}</Consulta>
   {vivo&&<Operacao titulo="Editar perfil" op="edit" sobre="Salvar cria uma versão nova."><Editor {...{data,send,people}} item={p}/></Operacao>}
   <Operacao titulo="Clonar" op="clone"><Form op="clone" send={send} title="Clonar" extra={x} limpa><Field name="name" label="Nome do clone"/><Field name="alias" label="Alias do clone" pattern={ALIAS}/></Form></Operacao></>}/>
}
function Matriz(){
  const l=usePagina({de:'matrix',tamanho:25,facetas:['category','status']}),{p}=l
  return <><div className="consulta" role="search"><div className="campo procurar"><label htmlFor="matriz-busca">Filtrar por agente, tecnologia, competência ou categoria</label><input id="matriz-busca" type="search" maxLength={80} value={p.busca} onChange={e=>l.muda({busca:e.target.value})}/></div></div>
   <Tabela titulo="Competências por agente" colunas={['Agente','Categoria','Competência','Tecnologia','Declarado','Avaliado','Amostras','Sucesso','Retrabalho','Estado']} linhas={l.itens.map(m=>[m.name,m.category,m.competence,`${m.vendor} ${m.version}`,m.level||'—',m.evaluated??'—',m.samples,m.success,m.rework,m.status])}/><Paginas {...l} nome={['competência','competências']}/>
   <p>A nota só aparece depois de uma avaliação com gabarito. O nível declarado é o que o cadastro diz, não uma certificação.</p></>
}
function Avaliacao({data,send,trial}){
  const [r,show]=useState(),ficha=c=>({id:c.agent,name:c.name}),exercicio=<Field name="exercise" label="Exercício" options={Object.entries(data.exercises).map(([id,x])=>({id,name:x.title}))}/>
  return <><p>Meça o que um agente sabe com um exercício de resposta conhecida, ou deixe o sistema escolher quem é o mais indicado.</p>
   {trial&&<Operacao titulo="Avaliar um agente" op="evaluate" aberta><Form op="evaluate" send={send} title="Avaliar em base descartável" depois={show}>{exercicio}<EscolhaDe name="agent" label="Agente avaliado" de="cards" opcao={ficha}/></Form></Operacao>}
   <Operacao titulo="Escolher quem faz" op="route" aberta><Form op="route" send={send} title="Escolher especialista" depois={show}>{exercicio}<Field name="alias" label="Banco de dados exigido" placeholder="pg-dba" optional ajuda="Só entra quem tem acesso a este banco."/><EscolhaDe name="manual" label="Escolher eu mesmo" de="cards" opcao={ficha} optional vazio="Escolha automática"/></Form></Operacao>
   {r?.checks&&<section className="resultado" role="status"><h3>Nota {r.score}/100 · {r.validation}</h3><ul>{r.checks.map(c=><li key={c.check}>{c.ok?'Certo':'Errado'} · {c.check} · {c.kind}</li>)}</ul><Consulta titulo="Resposta do agente"><pre tabIndex={0}>{r.answer}</pre></Consulta><p>Modelo {r.model} · {r.ms} ms</p></section>}
   {r?.candidates&&<section className="resultado" role="status"><h3>Escolhido: {r.candidates.find(x=>x.agent===r.chosen)?.name||'nenhum'}{r.manual?' (escolha sua)':''} · revisão {r.review}</h3><p>O que pesa, em ordem: {r.criteria.join(' → ')}</p><ul>{r.candidates.map(x=><li key={x.agent}>{x.name} · {x.eligible?'pode fazer':'fora: '+x.reasons.join(', ')} · nota {x.demonstrated??'sem medida'} · declarado {x.declared?'sim':'não'} · fila {x.queue}</li>)}</ul></section>}</>
}
export default function Profiles({data,send,trial,selectedAgent}){
  const [tab,setTab]=useState('Perfis')
  const people=[...new Set([...(data.people||[]),...data.profiles.map(p=>p.owner)])]
  return <section>
   <h2>Personalidades e especializações</h2>
   <p>Um perfil diz como o agente trabalha e o que ele sabe. Perfil não dá acesso: quem dá é Personas e kits e Bancos de dados.</p>
   <div role="group" aria-label="O que você quer ver" className="conteudo-acoes">{TABS.map(t=><button type="button" key={t} aria-pressed={t===tab} onClick={()=>setTab(t)}>{t}</button>)}</div>
   {!data.profiles.length&&<p>Nenhum perfil cadastrado. <Ato op="seed" principal>Criar dados iniciais</Ato></p>}
   {tab==='Perfis'&&<><Operacao titulo="Novo perfil" op="create" principal><Editor {...{data,send,people}}/></Operacao>
    <Colecao de="profiles" aberto={selectedAgent} nome={['perfil','perfis']} filtros={{state:'Situação',type:'Tipo',area:'Área'}} vazio={['Nenhum perfil','Crie o primeiro ou use os dados iniciais.']}>{p=><Profile key={p.id} {...{p,data,send,people}}/>}</Colecao></>}
   {tab==='Fichas'&&<Colecao de="cards" chave="agent" nome={['ficha','fichas']} vazio={['Nenhuma ficha','A ficha aparece quando um agente recebe um perfil.']}>{c=><Item key={c.agent} nome={'Ficha '+c.name} titulo={c.name} linhas={[`Personalidade ${c.principal} · Especializações ${c.specializations.join(', ')||'nenhuma'}`,c.summary,typeof c.permissions==='string'?c.permissions:'']} detalhe={()=><>
     <h5>Competências</h5><Tabela titulo={'Competências de '+c.name} colunas={['Competência','Tecnologia','Declarado','Avaliado']} linhas={c.matrix.map(m=>[m.competence,`${m.vendor} ${m.version}`,m.level||'—',m.evaluated??'sem nota'])}/>
     <h5>Avaliações</h5>{c.evaluations.length?<ul>{c.evaluations.map(e=><li key={e.id}>{dataHora(e.at)} · {e.exercise} · {e.score}/100 · {e.validation}</li>)}</ul>:<p>Ainda não foi avaliado.</p>}
     <h5>Versões do perfil</h5><ul>{c.history.map(h=><li key={h.version+'-'+h.at}>v{h.version} · {dataHora(h.at)} · {h.actor}</li>)}</ul></>}/>}</Colecao>}
   {tab==='Matriz'&&<Matriz/>}{tab==='Avaliação e escolha'&&<Avaliacao {...{data,send,trial}}/>}
   {tab==='Níveis'&&<><p>O nível diz quanta autonomia o agente tem e quando uma pessoa precisa conferir. Ele nunca dá acesso.</p><Operacao titulo="Novo nível" op="level" principal><Form op="level" send={send} title="Criar nível" prepara={f=>({name:f.name,complexity:+f.complexity,minimum:+f.minimum})} limpa><Field name="name" label="Nome do nível"/><Field name="complexity" label="Dificuldade que aceita" type="number" min="1" max="5" value="3" ajuda="De 1 a 5."/><Field name="minimum" label="Nota mínima na avaliação" type="number" min="0" max="100" value="70"/></Form></Operacao>
    <Tabela titulo="Níveis" colunas={['Nível','Dificuldade','Supervisão','Revisão','Autonomia','Aprovação humana','Nota mínima']} linhas={data.levels.map(l=>[l.name,l.complexity,l.supervision,l.review,l.autonomy,l.human,l.minimum])}/></>}
   {tab==='Catálogo'&&<><p>Tecnologias que os perfis conhecem. Conhecer não quer dizer que a plataforma se conecta a elas: só PostgreSQL 17 e SQLite 3.46 rodam aqui.</p>
    <Tabela titulo="Tecnologias" colunas={['Tecnologia','Versões','Fonte oficial']} linhas={Object.entries(data.vendors).map(([v,l])=>[v,l.map(x=>data.tested[v+' '+x]?`${x} (testado: ${data.tested[v+' '+x]})`:x).join(', '),data.lifecycle[v]||'—'])}/><Consulta titulo="Competências"><Dados itens={Object.entries(data.competences).map(([k,v])=>[k,v.join(', ')])}/></Consulta></>}
   {tab==='Coleções'&&<Colecao de="collections" nome={['coleção','coleções']} vazio={['Nenhuma coleção','As coleções chegam com os dados iniciais.']}>{x=><Item key={x.id} titulo={x.name} selo={x.state} linhas={[x.sources.length+' fontes']}/>}</Colecao>}
   {tab==='Importar e exportar'&&<><p>O arquivo leva os perfis, sem senhas nem acessos.</p><Ato op="export" fazer={async()=>{const r=await send('export',{});if(r)baixar(JSON.stringify(r,null,1),'perfis.json',false,'application/json')}}>Exportar todos os perfis</Ato>
    <Operacao titulo="Importar perfis" op="import" aberta><Form op="import" send={send} title="Importar como rascunho" limpa prepara={async(f,d)=>{const x=d.get('file'),t=x?.size?await x.text():f.json;if(!t)throw Error('Escolha um arquivo ou cole o texto.');return {file:undefined,json:undefined,...JSON.parse(t)}}}><Field name="file" label="Arquivo de perfis" type="file" accept=".json" optional/><Field name="json" label="Ou cole o texto do arquivo" type="longo" optional/></Form></Operacao></>}
  </section>
}
