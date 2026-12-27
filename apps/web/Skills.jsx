// Habilidades: instruções reutilizáveis em Markdown, com exemplo, teste e versão. Elas orientam; quem executa são as ferramentas.
import React,{useEffect,useState} from 'react'
import {chama} from './chamada.js'
import {ir,comRegistro} from './rotas.js'
import {rotaDe} from './telas.js'
import {allowed} from './permissao.js'
import {Acoes} from './Acoes.jsx'
import {Dados,Detalhes,Estado} from './Pecas.jsx'
import {avisar,Dialog} from './Dialogo.jsx'
import Lista,{Quadro} from './Lista.jsx'
import Formulario from './Formulario.jsx'
import Ficha,{Historico,useRegistro} from './Ficha.jsx'
import Elo from './Elo.jsx'
import Autoria from './Autoria.jsx'
import {Antes,Vindo,voltar} from './Dependencias.jsx'
import {Preview} from './Markdown84.jsx'

const FATO={draft:'Rascunho criado',edit:'Rascunho alterado',import:'Trazida de um arquivo',review:'Aprovada',activate:'Ativada',disable:'Inativada',restore:'Nova versão a partir desta',block:'Bloqueada',start:'Trabalho iniciado',responsavel:'Responsável trocado'}
const FAZ={review:['Aprovar','Você confirma que leu as instruções, os exemplos e o teste.','Habilidade aprovada. Falta ativar.'],activate:['Ativar','Os agentes passam a seguir esta versão.','Habilidade ativa.'],disable:['Inativar','Os próximos trabalhos deixam de usar esta habilidade.','Habilidade inativa.'],restore:['Criar nova versão','Nasce um rascunho igual a esta versão, para você mudar.','Rascunho da nova versão criado.'],block:['Bloquear','Ninguém usa mais esta versão, nem trabalhos em andamento. Não dá para desbloquear.','Habilidade bloqueada.']}
const NOMES={name:'Nome',purpose:'Finalidade',instructions:'Instruções',examples:'Exemplos',tests:'Como testar',scope:'Vale para',target:'Qual',tools:'Ferramenta',dependency:'Depende de',variables:'Trocas automáticas',sources:'Fontes',contracts:'O que entra e o que sai'}
const CAMPOS=Object.keys(NOMES),paraForm=x=>({...Object.fromEntries(CAMPOS.map(k=>[k,x[k]??''])),variables:(x.variables||'').split(',').filter(Boolean)}),paraApi=v=>({...Object.fromEntries(CAMPOS.filter(k=>v[k]).map(k=>[k,v[k]])),variables:(v.variables||[]).join(',')})
const VAZIA={scope:'Fábrica',variables:'demanda,projeto',sources:'Regras da fábrica e documentos ligados ao agente',contracts:'Entra o pedido. Sai o texto pronto para revisão.'}
const alvos=(o,s)=>['Organização','Fábrica'].includes(s)?[o.fabrica]:o.alvos[s]
function grupos(o,id,novo){
  return [{campos:[{nome:'name',rotulo:'Nome',obrigatorio:true,max:80},{nome:'purpose',rotulo:'Finalidade',obrigatorio:true,max:500,largo:true,ajuda:'Para que serve. Duas habilidades com a mesma finalidade não ficam ativas no mesmo lugar.'},
      {nome:'instructions',rotulo:'Instruções',tipo:'longo',linhas:10,obrigatorio:true,max:8000,ajuda:'Em Markdown: o que o agente deve fazer, passo a passo.'},{nome:'examples',rotulo:'Exemplos',tipo:'longo',obrigatorio:true,max:4000,ajuda:'Em Markdown: um pedido e a resposta esperada.'},{nome:'tests',rotulo:'Como testar',tipo:'longo',linhas:3,obrigatorio:true,max:2000,ajuda:'Como saber se deu certo.'}]},
    {titulo:'Onde vale',campos:[{nome:'scope',rotulo:'Vale para',obrigatorio:true,opcoes:o.alcances,puxa:s=>({target:['Organização','Fábrica'].includes(s)?o.fabrica:''})},{nome:'target',rotulo:'Qual',obrigatorio:true,max:120,opcoes:v=>alvos(o,v.scope),semOpcao:'Nada cadastrado para escolher.'},{nome:'tools',rotulo:'Ferramenta que ela pede',opcoes:o.ferramentas,semOpcao:'Nenhuma ferramenta publicada. Ela é opcional.',ajuda:'A habilidade não dá acesso: o agente precisa ter a ferramenta.'},
      ...(novo?[{nome:'responsavel',rotulo:'Responsável',opcoes:o.pessoas.map(p=>({...p,sobre:p.funcao})),vazio:'Eu mesmo'}]:[])]},
    {titulo:'Avançado',avancado:true,campos:[{nome:'dependency',rotulo:'Depende da habilidade',opcoes:o.habilidades.filter(h=>h.id!==id).map(h=>({id:h.id,nome:h.nome,sobre:h.situacao})),semOpcao:'Nenhuma outra.'},{nome:'variables',rotulo:'Trocas automáticas',tipo:'varios',obrigatorio:true,opcoes:[{id:'demanda',nome:'{demanda}',sobre:'Código da demanda'},{id:'projeto',nome:'{projeto}',sobre:'Nome da fábrica'}],ajuda:'Escreva {demanda} ou {projeto} no texto e o valor do trabalho entra no lugar.'},{nome:'sources',rotulo:'Fontes',obrigatorio:true,max:500,largo:true},{nome:'contracts',rotulo:'O que entra e o que sai',obrigatorio:true,max:500,largo:true}]}]
}
const Previa=({v})=>v.instructions?.trim()?<details className="previa"><summary>Ver como fica</summary><Preview value={v.instructions} label="Prévia das instruções"/></details>:null
export default function Skills({session,registro}){
  const api=(op,args)=>chama(session,'Skills',op,args),novo=registro==='novo',solto=['novo','importar','combinar'].includes(registro)
  const [pode,setPode]=useState(null),[o,setO]=useState(null),[vez,recarrega]=useState(0),[edita,editar]=useState(false),[janela,abre]=useState('')
  const r=useRegistro(id=>api('ver',{id}),solto?'':registro),d=r.dado,grava=pode?allowed(pode,'draft'):false
  useEffect(()=>{api('opcoes').then(setO).catch(()=>{})},[vez]);useEffect(()=>{editar(false);abre('')},[registro])
  const fecha=()=>{voltar(session)||ir(comRegistro())},entra=x=>{recarrega(n=>n+1);return ir(comRegistro(x.id),{forcar:true})}
  const lista=<Lista nome={['habilidade','habilidades']} ler={p=>api('lista',p).then(x=>{setPode(x.permissao);return x})} aberto={registro} vez={vez} busca="Buscar por nome ou finalidade" padrao={{ordem:'nome'}} topo={()=>pode&&!pode.gravar&&<p>Seu perfil só consulta este módulo.</p>}
    colunas={[{chave:'nome',nome:'Nome',ordem:true,abaixo:x=>x.finalidade},{chave:'alcance',nome:'Vale para',ordem:true,mostra:x=>x.alcance+(x.alcance==='Fábrica'?'':' · '+x.alvo)},{chave:'versao',nome:'Versão',mostra:x=>'v'+x.versao+(x.espera?` · ${x.espera}`:'')},{chave:'responsavel_nome',nome:'Responsável',ordem:'responsavel'},{chave:'situacao',nome:'Situação',ordem:true}]}
    filtros={[{chave:'situacao',nome:'Situação',todos:'Todas'},{chave:'alcance',nome:'Vale para'}]} vazio={{titulo:'Nenhuma habilidade',texto:'Uma habilidade ensina uma tarefa ao agente. Escreva uma vez e use em vários.'}}/>
  let painel=null
  if(novo)painel=<article className="registro" aria-label="Nova habilidade"><Vindo session={session}/><Antes session={session} cadastro="ferramenta" titulo="Nova habilidade" fechar={fecha}>{({valores})=>!o?<Estado tipo="carregando"/>:<Formulario titulo="Nova habilidade" botao="Salvar rascunho" fechar={fecha} grupos={grupos(o,'',true)} inicial={{...paraForm({...VAZIA,target:o.fabrica}),responsavel:''}} rascunho={valores} salvar={(v,_,chave)=>api('draft',{...paraApi(v),responsavel:v.responsavel||'',chave})} depois={x=>{avisar('Rascunho salvo. Outra pessoa precisa aprovar.');return entra(x)}}>{v=><Previa v={v}/>}</Formulario>}</Antes></article>
  else if(registro==='importar')painel=<article className="registro" aria-label="Trazer habilidade"><Formulario titulo="Trazer de outro ambiente" botao="Trazer como rascunho" fechar={fecha} inicial={{arquivo:null}} grupos={[{campos:[{nome:'arquivo',rotulo:'Arquivo da habilidade',tipo:'arquivo',texto:true,aceita:'.json,application/json',max:60000,obrigatorio:true,ajuda:'O arquivo baixado em Baixar, na ficha da habilidade.'}]}]} salvar={(v,_,chave)=>api('import',{json:v.arquivo.conteudo,chave})} depois={x=>{avisar('Habilidade trazida como rascunho.');return entra(x)}}/></article>
  else if(registro==='combinar')painel=<article className="registro" aria-label="Combinar habilidades">{!o?<Estado tipo="carregando"/>:<Combinar {...{api,o,fecha,grava}} fixou={()=>recarrega(n=>n+1)}/>}</article>
  else if(registro){
    const feito=async t=>{avisar(t);recarrega(n=>n+1);await r.reler()},passo=(op,mais={})=>({nome:FAZ[op][0],fazer:()=>abre(op),...mais}),s=d?.situacao
    painel=<Ficha {...r} titulo={d&&d.name} resumo={d&&`Versão ${d.numero} · ${d.purpose}`} situacao={s} acoes={d&&!edita?[...(s==='Rascunho'?[passo('review',{principal:true,motivo:d.meu?'quem escreveu não aprova. Peça a uma pessoa de Engenharia.':''})]:[]),...(grava?[{nome:'Editar',some:s!=='Rascunho'||!d.meu,fazer:()=>editar(true)},passo('activate',{principal:true,some:s!=='Aprovada'}),passo('restore',{some:!['Ativa','Inativa'].includes(s)}),passo('disable',{some:s!=='Ativa'}),passo('block',{some:s==='Bloqueada'})]:[]),{nome:'Baixar',fazer:()=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(Object.fromEntries(CAMPOS.filter(k=>d[k]).map(k=>[k,d[k]])),null,2)],{type:'application/json'}));a.download='habilidade.json';a.click();URL.revokeObjectURL(a.href)}}]:[]}
      abas={d&&!edita?{instrucoes:{nome:'Instruções',mostra:()=><>{d.conflitos.length>0&&<section role="note" className="atencao"><h3>Já existe outra ativa com esta finalidade</h3><p>{d.conflitos.join(', ')}. Inative a outra antes de ativar esta.</p></section>}<Preview value={d.instructions} label="Instruções"/><h3>Exemplos</h3><Preview value={d.examples} label="Exemplos"/></>},
        dados:{nome:'Dados',mostra:()=><><Dados itens={[['Vale para',d.scope+' · '+d.target],['Ferramenta que ela pede',d.tools&&<Elo para={rotaDe('Biblioteca',d.tools)}>{d.ferramenta_nome}</Elo>],['Depende de',d.dependency&&<Elo para={comRegistro(d.dependency)}>{d.depende_nome}</Elo>],['Aprovada por',d.revisor],['Fontes',d.sources],['O que entra e o que sai',d.contracts],['Trocas automáticas',d.variables.split(',').map(x=>`{${x}}`).join(', ')]]}/><Autoria session={session} tipo="Skills" id={registro} mudou={()=>feito('Responsável trocado.')}/><Detalhes itens={{Identificador:d.id}}/></>},
        testar:{nome:'Testar',mostra:()=><Testar {...{api,d}}/>},versoes:{nome:'Versões',mostra:()=><Versoes {...{api,d}}/>},historico:{nome:'Histórico',mostra:()=><Historico key={d.versao} ler={p=>api('historico',{...p,registro})} frase={x=>FATO[x.action]}/>}}:{}}>
      {edita&&o&&<Formulario key={d.versao} titulo={'Editar '+d.name} botao="Salvar rascunho" fechar={()=>editar(false)} grupos={grupos(o,d.id)} inicial={paraForm(d)} versao={d.versao} salvar={(v,versao)=>api('edit',{id:registro,versao,...paraApi(v)})} reler={async()=>{const x=await api('ver',{id:registro});return {versao:x.versao,valores:paraForm(x)}}} depois={async()=>{editar(false);await feito('Rascunho salvo.')}}>{v=><Previa v={v}/>}</Formulario>}</Ficha>
  }
  const [nome,texto,ok]=FAZ[janela]||[]
  return <><Acoes>{pode&&<button type="button" onClick={()=>ir(comRegistro('combinar'))}>Combinar</button>}{grava&&<><button type="button" onClick={()=>ir(comRegistro('importar'))}>Trazer de arquivo</button><button type="button" className="principal" onClick={()=>ir(comRegistro('novo'))}>Nova habilidade</button></>}</Acoes><Quadro lista={lista} registro={painel}/>
    {nome&&d&&<Dialog title={`${nome}: ${d.name}?`} confirm={nome} danger={['block','disable'].includes(janela)} close={()=>abre('')} run={async()=>{const x=await api(janela,{id:registro,versao:d.versao});avisar(ok);recarrega(n=>n+1);if(janela==='restore')await ir(comRegistro(x.id),{forcar:true});else await r.reler()}}><p>{texto}</p></Dialog>}</>
}
function Testar({api,d}){
  const [r,show]=useState(null),[erro,fail]=useState('')
  return <><p>Mostra o texto que o agente recebe, com uma demanda de exemplo. Nada é executado.</p><button type="button" className="principal" onClick={()=>api('experiment',{id:d.id,versao:d.versao}).then(x=>{show(x);fail('')}).catch(e=>fail(e.message))}>Experimentar</button>{erro&&<p role="alert">{erro}</p>}
    {r&&<section aria-label="Resultado do teste"><h3>O agente recebe</h3><Preview value={r['sugestão']} label="O que o agente recebe"/><h3>Confira se deu certo</h3><Preview value={r.teste} label="Como testar"/></section>}</>
}
function Versoes({api,d}){
  const [r,show]=useState(null),[erro,fail]=useState('')
  const compara=x=>api('preview',{id:d.id,versao:d.versao,other:x.id}).then(v=>{show({x,v});fail('')}).catch(e=>fail(e.message))
  return <><ul className="ligados">{d.versoes.map(x=><li key={x.id}><strong>{x.id===d.id?`v${x.numero}, esta`:<Elo para={comRegistro(x.id)}>v{x.numero}</Elo>}</strong><small>{x.situacao} · escrita por {x.autor}</small>{x.id!==d.id&&<button type="button" onClick={()=>compara(x)}>Comparar com esta</button>}</li>)}</ul>{erro&&<p role="alert">{erro}</p>}
    {r&&<section aria-label="Comparação"><h3>Da v{r.x.numero} para esta</h3>{Object.keys(r.v['diferenças']).length?Object.entries(r.v['diferenças']).map(([k,[a,b]])=><div key={k}><h4>{NOMES[k]}</h4><div className="versoes"><div><strong>Na v{r.x.numero}</strong><p className="quebras">{a||'—'}</p></div><div data-mudou><strong>Nesta</strong><p className="quebras">{b||'—'}</p></div></div></div>):<p>O conteúdo é igual.</p>}</section>}</>
}
function Combinar({api,o,fecha,fixou,grava}){
  const [r,show]=useState(null),[ultimo,guarda]=useState({}),[erro,fail]=useState(''),usa=o.alcances.slice(1)
  const chama=(op,args,titulo)=>api(op,args).then(v=>{show({titulo,v});fail('')}).catch(e=>fail(e.message))
  return <><Formulario titulo="Combinar habilidades" botao="Ver a combinação" fechar={fecha} inicial={{Fábrica:o.fabrica}} grupos={[{ajuda:`Quando duas servem à mesma finalidade, vale a mais específica. Da mais geral para a mais específica: ${o.alcances.join(', ')}.`,campos:usa.map(k=>({nome:k,rotulo:k,opcoes:alvos(o,k),max:120,vazio:'Não informar'}))}]} salvar={v=>{const a=Object.fromEntries(Object.entries(v).filter(([,x])=>x));guarda(a);return api('compose',a)}} depois={v=>show({titulo:'O que o agente receberia',v})}/>
    {erro&&<p role="alert">{erro}</p>}{r&&<section aria-label={r.titulo}><h3>{r.titulo}</h3>{r.v.final.length?<ul className="ligados">{r.v.final.map(x=><li key={x.id}><Elo para={comRegistro(x.id)}>{x.name}</Elo><small>v{x.version} · {x.scope} {x.target} · {x.purpose}</small></li>)}</ul>:<p>Nenhuma habilidade ativa para esta combinação.</p>}{r.v.origens.filter(x=>x.substitui).map(x=><p key={x.nome+x.origem} className="ajuda">{x.nome} ({x.origem}) entra no lugar de {x.substitui}.</p>)}
      {r.v.activity&&<p>As versões ficaram fixas no trabalho {r.v.activity.slice(0,8)}.</p>}{grava&&!r.v.activity&&r.v.final.length>0&&<button type="button" onClick={()=>chama('start',{...ultimo,chave:crypto.randomUUID()},'Trabalho iniciado').then(fixou)}>Iniciar trabalho com estas versões</button>}</section>}
    {o.fixados.length>0&&<details><summary>Trabalhos com versões fixas ({o.fixados.length})</summary><ul className="ligados">{o.fixados.map(x=><li key={x}><span>Trabalho {x.slice(0,8)}</span><button type="button" onClick={()=>chama('resume',{id:x},'Trabalho retomado')}>Retomar</button></li>)}</ul></details>}</>
}
