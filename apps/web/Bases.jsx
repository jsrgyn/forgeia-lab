// Bases de conhecimento: o que contêm, o conteúdo de todas elas, quem usa e o teste do que o agente veria.
import React,{useEffect,useState} from 'react'
import {Etiqueta} from './componentes/selo.jsx'
import {Botao} from './componentes/base.jsx'
import {chama} from './chamada.js'
import {ir,comRegistro} from './rotas.js'
import {rotaDe} from './telas.js'
import {allowed} from './permissao.js'
import {dataHora} from './Colecao.jsx'
import {Acoes} from './Acoes.jsx'
import {Preview} from './Markdown.jsx'
import {Dados,Detalhes,Estado} from './Pecas.jsx'
import {avisar,Dialog} from './Dialogo.jsx'
import Lista,{Quadro} from './Lista.jsx'
import Formulario from './Formulario.jsx'
import Ficha,{Historico,useRegistro,doHistorico} from './Ficha.jsx'
import Elo from './Elo.jsx'
import Autoria from './Autoria.jsx'
import {Antes,Vindo,voltar} from './Dependencias.jsx'
import {AREA as LIGA,Decide,Ligar,Quem,alvo} from './Ligacoes.jsx'

const AREA='Conhecimento · RAG'
const FATO={wizard:'Base criada',ingest:'Documento incluído',incluir:'Documento incluído',remove:'Documento retirado',reindex:'Índice refeito',rollback:'Índice anterior restaurado',disable:'Base desativada',mudar:'Dados alterados',ajustar:'Busca ajustada',dimension:'Busca ajustada',search:'Consulta',rate:'Resposta avaliada',provider:'Busca ligada ou desligada',responsavel:'Responsável trocado',publish:'Texto publicado'}
export const LIMITE='A busca compara palavras e termos próximos na escrita. Ela não reconhece sinônimos: quem pergunta por “prazo” não acha um texto que só diz “tempo de entrega”.'
const TECNICO={size:['Tamanho do trecho','Em caracteres. Trecho maior traz mais contexto e menos precisão.'],overlap:['Sobreposição','Quanto um trecho repete do anterior, para não cortar uma ideia ao meio.'],dimension:['Dimensão','Tamanho da representação do texto. Maior separa melhor e demora mais.'],
  limit:['Trechos por pergunta','Quantos trechos a busca devolve, no máximo.'],minimum:['Relevância mínima','De 0 a 1. Trecho com nota menor é descartado.'],context:['Texto por pergunta','Em caracteres. Soma máxima dos trechos devolvidos.'],retention:['Validade do documento','Em dias. Depois disso ele sai da busca até ser atualizado.']}
const MODOS={Textual:'pelas palavras',Vetorial:'pela proximidade dos termos','Híbrida':'pelos dois'}
const tecnicos=o=>[...Object.entries(TECNICO).map(([nome,[rotulo,ajuda]])=>{const p=o.parametros[nome],nota=`${ajuda} Padrão ${String(p.padrao).replace('.',',')}.${p.refaz?' Mudar refaz o índice.':''}`
    return nome==='dimension'?{nome,rotulo,ajuda:nota,obrigatorio:true,opcoes:['128','256','512']}:{nome,rotulo,ajuda:nota,tipo:'numero',decimal:nome==='minimum',de:p.de,ate:p.ate,obrigatorio:true}}),
  {nome:'mode',rotulo:'Como buscar',obrigatorio:true,opcoes:o.modos.map(id=>({id,nome:id,sobre:MODOS[id]})),ajuda:'Padrão Híbrida.'},{nome:'rerank',rotulo:'Priorizar a frase exata',tipo:'sim',ajuda:'Padrão ligado. O trecho com a frase igual à da pergunta vem primeiro.'}]
const paraForm=p=>({...p,dimension:String(p.dimension)}),paraApi=v=>({...Object.fromEntries(Object.keys(TECNICO).map(k=>[k,Number(v[k])])),mode:v.mode,rerank:!!v.rerank})
const dados=(o,novo)=>[{campos:[{nome:'name',rotulo:'Nome',obrigatorio:true,min:2,max:75},{nome:'description',rotulo:'O que esta base contém',tipo:'longo',linhas:2,max:200,ajuda:'Ajuda quem escolhe a base a saber o que vai achar nela.'},
  ...(novo?[{nome:'owner',rotulo:'Responsável',obrigatorio:true,opcoes:o.pessoas.map(p=>({...p,sobre:p.funcao})),ajuda:'Quem mantém o conteúdo e decide quem usa.'}]:[]),
  {nome:'sensitivity',rotulo:'Sensibilidade',obrigatorio:true,opcoes:o.sensibilidades,ajuda:'Documento restrito ou confidencial só entra em base restrita.'}]}]
const usar=session=>(op,args)=>chama(session,AREA,op,args)

/* ---------- Bases ---------- */
export default function Bases({session,registro}){
  const api=usar(session),novo=registro==='novo'
  const [pode,setPode]=useState(null),[o,setO]=useState(null),[vez,recarrega]=useState(0),[edita,editar]=useState(''),[janela,abre]=useState(null)
  const r=useRegistro(id=>api('ver',{id}),novo?'':registro),d=r.dado,grava=pode?allowed(pode,'wizard'):false,cuida=grava&&d?.cuida
  useEffect(()=>{api('opcoes').then(setO).catch(()=>{})},[vez]);useEffect(()=>{editar('');abre(null)},[registro])
  // Enquanto o índice é refeito, a ficha se atualiza sozinha.
  useEffect(()=>{if(d?.andamento!=='Na fila')return;const t=setInterval(()=>{if(!document.hidden)r.reler().then(x=>{if(x.andamento!=='Na fila')recarrega(n=>n+1)}).catch(()=>{})},2500);return ()=>clearInterval(t)},[d?.andamento,registro])
  const feito=async t=>{if(t)avisar(t);editar('');recarrega(n=>n+1);if(registro&&!novo)await r.reler()},fecha=()=>{voltar(session)||ir(comRegistro())}
  const manda=(op,args={})=>api(op,{alias:registro,versao:d.versao,...args})
  const lista=<Lista nome={['base','bases']} ler={p=>api('lista',p).then(x=>{setPode(x.permissao);return x})} aberto={registro} vez={vez} busca="Buscar por nome ou conteúdo" padrao={{ordem:'nome'}} topo={()=>pode&&!pode.gravar&&<p>Seu perfil só consulta este módulo.</p>}
    colunas={[{chave:'nome',nome:'Nome',ordem:true,abaixo:x=>x.descricao},{chave:'responsavel_nome',nome:'Responsável',ordem:'responsavel'},{chave:'sensibilidade',nome:'Sensibilidade'},{chave:'documentos',nome:'Documentos',ordem:true},{chave:'usos',nome:'Ligações em vigor'},{chave:'situacao',nome:'Situação',ordem:true}]}
    filtros={[{chave:'situacao',nome:'Situação',todos:'Todas'},{chave:'sensibilidade',nome:'Sensibilidade',todos:'Todas'},{chave:'responsavel',nome:'Responsável'}]} vazio={{titulo:'Nenhuma base ainda',texto:'A base reúne documentos para os agentes consultarem. Crie a primeira, ponha um documento e ligue a um agente.'}}/>
  let painel=null
  if(novo)painel=<article className="registro" aria-label="Nova base"><Vindo session={session}/><Antes session={session} cadastro="base" titulo="Nova base" fechar={fecha}>{({valores})=>!o?<Estado tipo="carregando"/>:<Formulario titulo="Nova base" botao="Criar base" fechar={fecha} rascunho={valores} inicial={{name:'',description:'',owner:o.eu,sensitivity:'Interna',...paraForm(Object.fromEntries(Object.entries(o.parametros).map(([k,p])=>[k,p.padrao])))}}
      grupos={[...dados(o,true),{titulo:'Avançado',avancado:true,ajuda:LIMITE,campos:tecnicos(o)}]} salvar={(v,_,chave)=>api('wizard',{agent:'',chave,name:v.name,description:v.description||'',owner:v.owner,sensitivity:v.sensitivity,...paraApi(v)})}
      depois={(x,v)=>{avisar('Base criada. Agora inclua o primeiro documento.');recarrega(n=>n+1);return voltar(session,'base',{id:x.alias,nome:v.name})||ir(comRegistro(x.alias),{forcar:true})}}/>}</Antes></article>
  else if(registro){
    const abas=d&&!edita?{contem:{nome:'O que contém',mostra:()=><><Dados itens={[['O que contém',d.descricao],['Sensibilidade',d.sensibilidade],['Documentos',d.documentos.length],['Trechos no índice',d.trechos],['Índice feito em',d.indexada&&dataHora(d.indexada)],['Criada em',d.criada&&dataHora(d.criada)]]}/><Autoria session={session} tipo="Bases" id={registro} mudou={()=>feito('')}/></>},
      conteudo:{nome:'Conteúdo',mostra:()=><>{d.documentos.length?<ul className="ligados soltos">{d.documentos.map(x=><Documento key={x.id} x={x} cuida={cuida} tirar={()=>abre({op:'remove',args:{title:x.titulo},titulo:`Tirar ${x.nome} desta base?`,botao:'Tirar da base',texto:'Os agentes deixam de achar este documento. O original não é apagado.',ok:'Documento retirado da base.',perigo:true})}/>)}</ul>:<p>Nenhum documento. Sem documento, a base não responde nada.</p>}
          {cuida&&<div className="acoes"><Botao type="button" className="principal" onClick={()=>editar('publicado')}>Incluir documento publicado</Botao><Botao type="button" onClick={()=>editar('arquivo')}>Incluir arquivo ou texto</Botao></div>}<Propostas {...{session,d,grava,feito}}/></>},
      usa:{nome:'Quem usa',mostra:()=><Quem session={session} base={registro} liga={cuida} feito={()=>{recarrega(n=>n+1);return r.reler()}}/>},
      testar:{nome:'Testar',mostra:()=><Buscar {...{session,d,o}}/>},
      avancado:{nome:'Avançado',mostra:()=><><p className="nota-limite" role="note">{LIMITE}</p><Dados itens={[...Object.entries(TECNICO).map(([k,[n]])=>[n,String(d.parametros[k]).replace('.',',')]),['Como buscar',`${d.parametros.mode}: ${MODOS[d.parametros.mode]}`],['Priorizar a frase exata',d.parametros.rerank?'Sim':'Não']]}/>
          {cuida&&<div className="acoes"><Botao type="button" onClick={()=>editar('busca')}>Ajustar a busca</Botao>{d.anterior&&<Botao type="button" onClick={()=>abre({op:'rollback',titulo:'Voltar ao índice anterior?',botao:'Voltar ao índice anterior',texto:'As buscas voltam a usar o índice de antes da última mudança.',ok:'Índice anterior em uso.'})}>Voltar ao índice anterior</Botao>}{session.trial&&<Botao type="button" onClick={()=>abre({op:'provider',titulo:d.disponivel?'Simular busca fora do ar?':'Religar a busca?',botao:d.disponivel?'Simular':'Religar',texto:d.disponivel?'Só existe na simulação. As regras da fábrica continuam valendo sem a busca.':'A busca volta a responder.',ok:'Pronto.'})}>{d.disponivel?'Simular busca fora do ar':'Religar a busca'}</Botao>}</div>}
          <Detalhes itens={{'Endereço curto':d.id,'Identificador':d.tecnico.identificador,'Coleção':d.colecao,'Motor da busca':`${d.tecnico.provedor} · ${d.tecnico.modelo}`,'Privacidade':d.tecnico.privacidade,'Tamanho em bytes':String(d.tecnico.tamanho)}}/></>},
      historico:{nome:'Histórico',mostra:()=><Historico key={d.versao+d.andamento} ler={p=>api('historico',{...p,registro})} frase={x=>FATO[x.action]}/>}}:{}
    painel=<Ficha {...r} resumido={d&&{responsaveis:[['Responsável',d.responsavel_nome]],ultimas:doHistorico(p=>api('historico',{...p,registro}),x=>FATO[x.action])}} titulo={d?.nome} resumo={d&&`Responsável: ${d.responsavel_nome}`} situacao={d?.situacao} abas={abas}
      acoes={cuida&&!edita?[{nome:'Indexar de novo',principal:d.situacao==='Precisa indexar'||d.situacao==='Falha ao indexar',some:!d.documentos.length||d.andamento==='Na fila',fazer:()=>manda('reindex').then(()=>feito('Indexação começou.')).catch(e=>avisar(e.message))},{nome:'Mudar dados',fazer:()=>editar('dados')},{nome:'Desativar',some:!d.ativa,fazer:()=>abre({op:'disable',titulo:`Desativar ${d.nome}?`,botao:'Desativar',texto:'Os agentes deixam de consultar esta base na próxima atividade. Os documentos continuam guardados.',ok:'Base desativada.',perigo:true})}]:[]}>
      {d?.andamento==='Na fila'&&<p role="status">Indexando. A busca usa o índice novo assim que ele terminar.</p>}{d?.situacao==='Falha ao indexar'&&<p role="alert">A indexação falhou: {d.erro||'sem detalhe'}. Confira o documento e indexe de novo.</p>}
      {edita==='dados'&&o&&<Formulario key={d.versao} titulo={'Mudar dados de '+d.nome} botao="Salvar alterações" fechar={()=>editar('')} grupos={dados(o)} inicial={{name:d.nome,description:d.descricao,sensitivity:d.sensibilidade}} versao={d.versao} salvar={(v,versao)=>api('mudar',{alias:registro,versao,...v,description:v.description||''})} reler={async()=>{const x=await api('ver',{id:registro});return {versao:x.versao,valores:{name:x.nome,description:x.descricao,sensitivity:x.sensibilidade}}}} depois={()=>feito('Alterações salvas.')}/>}
      {edita==='busca'&&o&&<Formulario key={d.versao} titulo="Ajustar a busca" botao="Salvar ajustes" fechar={()=>editar('')} grupos={[{ajuda:'Os campos que dizem “Mudar refaz o índice” põem a base para indexar de novo ao salvar. Até terminar, a busca pode parar.',campos:tecnicos(o)}]} inicial={paraForm(d.parametros)} versao={d.versao} salvar={(v,versao)=>api('ajustar',{alias:registro,versao,...paraApi(v)})} reler={async()=>{const x=await api('ver',{id:registro});return {versao:x.versao,valores:paraForm(x.parametros)}}} depois={x=>feito(x.refaz?.length?'Ajustes salvos. O índice está sendo refeito por causa de: '+x.refaz.join(', ')+'.':'Ajustes salvos.')}/>}
      {edita==='publicado'&&o&&<Formulario titulo="Incluir documento publicado" botao="Incluir e indexar" fechar={()=>editar('')} inicial={{documento:''}} versao={d.versao} grupos={[{campos:[{nome:'documento',rotulo:'Documento',obrigatorio:true,opcoes:o.publicados.filter(x=>!d.documentos.some(y=>y.documento&&y.documento===x.id)).map(x=>({id:x.id,nome:x.nome,sobre:x.classe})),semOpcao:'Nenhum documento publicado fora desta base.',ajuda:'Só aparece texto que outra pessoa já aprovou.',extra:()=><Elo para={rotaDe('Biblioteca editorial')}>Escrever ou publicar um documento</Elo>}]}]} salvar={(v,versao)=>api('incluir',{alias:registro,versao,documento:v.documento})} depois={()=>feito('Documento incluído. Indexando.')}/>}
      {edita==='arquivo'&&o&&<Formulario titulo="Incluir arquivo ou texto" botao="Incluir e indexar" fechar={()=>editar('')} inicial={{title:'',category:'Manuais',format:'md',license:'Própria',file:null,body:'',rights:false}} versao={d.versao} grupos={[{ajuda:'O mesmo título cria outra versão. Para texto que precisa de aprovação, use Documentos e inclua o publicado.',campos:[{nome:'title',rotulo:'Título',obrigatorio:true,min:2,max:75},{nome:'category',rotulo:'Categoria',obrigatorio:true,opcoes:o.categorias},{nome:'format',rotulo:'Formato',obrigatorio:true,opcoes:o.formatos},{nome:'license',rotulo:'Licença',obrigatorio:true,opcoes:['Própria','CC0']},
          {nome:'file',rotulo:'Arquivo',tipo:'arquivo',max:200000,ajuda:'Até 200 KB.'},{nome:'body',rotulo:'Ou cole o texto',tipo:'longo',linhas:6,max:200000,confere:(v,t)=>v&&t.file?'Use o arquivo ou o texto, não os dois':''},{nome:'rights',rotulo:'Tenho autorização para usar este material',tipo:'sim',largo:true}]}]}
        salvar={async(v,versao)=>{const erro=f=>{const e=Error('Verifique os campos');e.fields=f;throw e};if(!v.file&&!v.body?.trim())erro({body:'Escolha um arquivo ou cole o texto'});if(!v.rights)erro({rights:'Confirme a autorização'});const {file,...a}=v;if(file)a.body=['pdf','docx'].includes(a.format)?file.conteudo:new TextDecoder().decode(Uint8Array.from(atob(file.conteudo),x=>x.charCodeAt(0)));return api('ingest',{alias:registro,versao,...a})}} depois={()=>feito('Documento incluído. Indexando.')}/>}</Ficha>
  }
  return <><Acoes>{grava&&<Botao type="button" className="principal" onClick={()=>ir(comRegistro('novo'))}>Nova base</Botao>}</Acoes><Quadro lista={lista} registro={painel}/>
    {janela&&<Dialog title={janela.titulo} confirm={janela.botao} danger={janela.perigo} close={()=>abre(null)} run={async()=>{await manda(janela.op,janela.args);await feito(janela.ok)}}><p>{janela.texto}</p></Dialog>}</>
}
const Documento=({x,cuida,tirar,base})=><li data-documento={x.nome}><strong>{x.documento?<Elo para={rotaDe('Biblioteca editorial',x.documento)}>{x.nome}</Elo>:x.nome}</strong><Etiqueta situacao={x.indexacao}>{x.indexacao}</Etiqueta>
  <small>{base?x.base_nome+' · ':''}{x.origem} · versão {x.versao} · {x.categoria}</small><small>{x.aprovacao}{x.autor?' · escrito por '+x.autor:''}{x.validade?' · vale até '+dataHora(x.validade).split(',')[0]:''}</small>{cuida&&<div className="acoes"><Botao type="button" onClick={tirar}>Tirar da base</Botao></div>}</li>

// Texto novo sugerido por quem usa a base. Quem escreveu não publica.
function Propostas({session,d,grava,feito}){
  const [novo,abre]=useState(false),[pub,publica]=useState(null),liga=(op,a)=>chama(session,LIGA,op,{alias:d.id,versao:d.versao,...a})
  return <section><h3>Textos propostos</h3>{d.propostas.length?<ul className="ligados soltos">{d.propostas.map(x=><li key={x.id}><strong>{x.titulo}</strong><Etiqueta>{x.publicada?'Publicado':'Espera revisão'}</Etiqueta><small>{x.tipo} · escrito por {x.autor}</small><Preview value={x.texto} label={'Texto · '+x.titulo} indice={false}/>{x.decide&&grava&&<div className="acoes"><Botao type="button" className="principal" onClick={()=>publica(x)}>Aprovar e publicar</Botao></div>}</li>)}</ul>:<p>Nenhum.</p>}
    {novo?<Formulario titulo="Propor um texto" botao="Enviar para revisão" fechar={()=>abre(false)} inicial={{kind:'Documento',title:'',text:''}} grupos={[{campos:[{nome:'kind',rotulo:'Tipo',obrigatorio:true,opcoes:[{id:'Documento',nome:'Documento'},{id:'Correção',nome:'Correção'},{id:'Regra',nome:'Regra'},{id:'DNA',nome:'Regra da fábrica'},{id:'Skill',nome:'Habilidade'}]},{nome:'title',rotulo:'Título',obrigatorio:true,max:75},{nome:'text',rotulo:'Texto',tipo:'markdown',compacta:true,rascunho:'base:'+d.id,obrigatorio:true,max:2000}]}]} salvar={v=>liga('propose',v)} depois={()=>{abre(false);return feito('Texto enviado para revisão.')}}/>:grava&&<Botao type="button" onClick={()=>abre(true)}>Propor um texto</Botao>}
    {pub&&<Dialog title={`Publicar ${pub.titulo}?`} confirm="Aprovar e publicar" close={()=>publica(null)} run={async()=>{await liga('publish',{id:pub.id});await feito('Texto publicado. Indexando.')}}><p>Você confirma que leu o texto. Ele entra na base e passa a ser encontrado pelos agentes ligados.</p></Dialog>}</section>
}
export function Trechos({r}){
  return <>{r.hits.length?<ol className="trechos">{r.hits.map(h=><li key={h.source+h.part}><strong>{h.source.replace(/^md:/,'')}</strong><small>versão {h.version} · {h.section||'sem seção'} · nota {String(h.score).replace('.',',')}</small><p className="quebras">{h.text}</p></li>)}</ol>:<p>Nenhum trecho encontrado. Tente com as palavras que o documento usa.</p>}</>
}
// Busca só nesta base, por quem cuida do conteúdo.
function Buscar({session,d,o}){
  const api=usar(session),[r,show]=useState(null)
  if(!d.ativa)return <p>A base precisa ter documento e índice pronto para responder.</p>
  return <><Formulario botao="Buscar trechos" inicial={{question:'',agent:'',mode:d.parametros.mode,category:'',section:'',related:false}} grupos={[{campos:[{nome:'question',rotulo:'Pergunta',obrigatorio:true,max:300,ajuda:LIMITE}]},{titulo:'Filtrar a busca',avancado:true,campos:[{nome:'agent',rotulo:'Conferir o acesso de um agente',opcoes:d.agentes},{nome:'mode',rotulo:'Como buscar',obrigatorio:true,opcoes:Object.keys(MODOS).map(id=>({id,nome:id,sobre:MODOS[id]}))},{nome:'category',rotulo:'Categoria',opcoes:o?.categorias||[],vazio:'Todas'},{nome:'section',rotulo:'Seção',max:75},{nome:'related',rotulo:'Incluir trechos da mesma seção',tipo:'sim'}]}]}
      salvar={v=>api('search',{alias:d.id,versao:d.versao,question:v.question,agent:v.agent||'',mode:v.mode,category:v.category||'',section:v.section||'',related:!!v.related,collection:d.colecao})} depois={show}/>
    {r&&<section aria-label="Trechos encontrados"><h3>{r.hits.length} trecho(s)</h3>{r.gap&&<p>{r.gap}</p>}<Trechos r={r}/><div className="acoes"><span>Ajudou?</span>{[['Sim',true],['Não',false]].map(([t,useful])=><Botao key={t} type="button" onClick={()=>api('rate',{alias:d.id,versao:d.versao,agent:'',useful}).then(()=>avisar('Resposta registrada.')).catch(e=>avisar(e.message))}>{t}</Botao>)}</div></section>}</>
}

/* ---------- Conteúdo de todas as bases ---------- */
export function Conteudo({session}){
  const api=usar(session)
  return <Quadro lista={<Lista nome={['documento','documentos']} ler={p=>api('conteudo',p)} busca="Buscar por documento, base ou autor" padrao={{ordem:'nome'}} rota={id=>rotaDe('Conhecimento · RAG',id.split('/')[0])+'?ver=conteudo'}
    colunas={[{chave:'nome',nome:'Documento',ordem:true},{chave:'base_nome',nome:'Base',ordem:'base'},{chave:'origem',nome:'Origem',ordem:true},{chave:'versao',nome:'Versão'},{chave:'aprovacao',nome:'Aprovação'},{chave:'indexacao',nome:'Indexação',ordem:true},{chave:'validade',nome:'Vale até',ordem:true,mostra:x=>x.validade&&dataHora(x.validade).split(',')[0]}]}
    filtros={[{chave:'base',nome:'Base',todos:'Todas'},{chave:'origem',nome:'Origem',todos:'Todas'},{chave:'indexacao',nome:'Indexação',todos:'Todas'}]} vazio={{titulo:'Nenhum documento nas bases',texto:'Abra uma base e inclua um documento publicado, um arquivo ou um texto.'}}/>}/>
}

/* ---------- Quem usa ---------- */
export function QuemUsa({session,registro}){
  const api=(op,args)=>chama(session,LIGA,op,args),[pode,setPode]=useState(null),[vez,recarrega]=useState(0),novo=registro==='novo',r=useRegistro(id=>api('ver',{id}),novo?'':registro),d=r.dado,grava=pode?allowed(pode,'bind'):false
  const feito=async()=>{recarrega(n=>n+1);if(registro&&!novo)await r.reler()},fecha=()=>ir(comRegistro())
  const lista=<Lista nome={['ligação','ligações']} ler={p=>api('lista',p).then(x=>{setPode(x.permissao);return x})} aberto={registro} vez={vez} busca="Buscar por quem usa, base ou motivo" padrao={{ordem:'situacao'}} topo={()=>pode&&!pode.gravar&&<p>Seu perfil só consulta este módulo.</p>}
    colunas={[{chave:'nome',nome:'Quem usa',ordem:true,abaixo:x=>x.tipo},{chave:'base_nome',nome:'Base',ordem:'base'},{chave:'uso',nome:'Permissão'},{chave:'motivo',nome:'Motivo'},{chave:'autor_nome',nome:'Pedida por'},{chave:'situacao',nome:'Situação',ordem:true}]}
    filtros={[{chave:'situacao',nome:'Situação',todos:'Todas'},{chave:'tipo',nome:'Tipo'},{chave:'base',nome:'Base',todos:'Todas'},{chave:'agente',nome:'Agente'}]} vazio={{titulo:'Ninguém usa uma base ainda',texto:'Ligue uma base a um agente, a um setor ou a um processo. Outra pessoa aprova antes de valer.'}}/>
  const painel=novo?<article className="registro" aria-label="Nova ligação"><Ligar session={session} fechar={fecha} feito={()=>{recarrega(n=>n+1);return ir(comRegistro(),{forcar:true})}}/></article>:registro?<Ficha {...r} titulo={d&&`${d.base_nome} para ${d.nome}`} resumo={d&&`Pedida por ${d.autor_nome}`} situacao={d?.situacao} abas={d?{dados:{nome:'Dados',mostra:()=><><Dados itens={[['Quem usa',alvo(d)],['Base',<Elo para={rotaDe(AREA,d.base)}>{d.base_nome}</Elo>],['Permissão',d.uso],['Motivo',d.motivo],['Quando busca',d.modo+(d.termo?`: ${d.termo}`:'')],['Vale só para',d.restricao],['Documentos que entram sempre',d.fixas.map(x=>d.documentos[x]||x).join(', ')],['Documentos que entram se ajudarem',d.opcionais.map(x=>d.documentos[x]||x).join(', ')],['Aprovada por',d.aprovou],['Encerrada por',d.encerrou]]}/>
      <Decide key={d.versao} session={session} id={registro} feito={feito}/><Detalhes titulo="Avançado" itens={{'Texto por atividade, em bytes':String(d.limite),'Como busca':d.estrategia,'Prioridade':String(d.prioridade),'Cita a fonte':d.citar?'Sim':'Não','Aceita propostas':d.sugerir?'Sim':'Não'}}/></>}}:{}}/>:null
  return <><Acoes>{grava&&<Botao type="button" className="principal" onClick={()=>ir(comRegistro('novo'))}>Nova ligação</Botao>}</Acoes><Quadro lista={lista} registro={painel}/></>
}

/* ---------- Testar ---------- */
export function Testar({session}){
  const [o,set]=useState(null),[erro,fail]=useState(''),[r,show]=useState(null)
  useEffect(()=>{chama(session,LIGA,'opcoes').then(set).catch(e=>fail(e.message))},[])
  if(!o)return <Estado tipo={erro?'erro':'carregando'} texto={erro}/>
  const partes=r?.partes||[]
  return <div className="padrao testar"><Formulario botao="Ver o que o agente receberia" inicial={{agent:'',question:'',processo:''}} grupos={[{ajuda:LIMITE,campos:[{nome:'agent',rotulo:'Agente',obrigatorio:true,opcoes:o.alvos.Agente,semOpcao:'Nenhum agente ativo.'},{nome:'question',rotulo:'Pergunta ou tarefa',obrigatorio:true,tipo:'longo',linhas:3,max:1000},{nome:'processo',rotulo:'Dentro de um processo',opcoes:o.alvos.Processo,semOpcao:'Nenhum processo.',ajuda:'Opcional. Traz também as bases ligadas ao processo.'}]}]}
      salvar={v=>chama(session,LIGA,'mostrar',{agent:v.agent,question:v.question,processo:v.processo||''})} depois={show}/>
    {r&&<section aria-label="O que o agente receberia"><h2>O que o agente receberia</h2><p>As regras da fábrica entram sempre, mesmo sem nenhum trecho. {partes.length} trecho(s) das bases · {r.tamanho} bytes.</p>{r.avisos.map(a=><p key={a} role="note">{a}</p>)}
      <ol className="trechos">{partes.map((p,i)=><li key={i}><strong>{p.fonte}</strong><small>{p.base} · versão {p.versao}{p.obrigatoria?' · entra sempre':''}</small><p className="quebras">{p.texto}</p></li>)}</ol></section>}</div>
}
