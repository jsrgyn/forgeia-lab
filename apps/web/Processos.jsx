// Processos: o modelo, desenhado em etapas, e os trabalhos abertos a partir dele, com as decisões de cada etapa.
import React,{useEffect,useId,useState} from 'react'
import {Botao,Caixa,Selecao} from './componentes/base.jsx'
import {chama} from './chamada.js'
import {ir,comRegistro} from './rotas.js'
import {rotaDe} from './telas.js'
import {allowed} from './permissao.js'
import {local} from './metrics.mjs'
import {Acoes} from './Acoes.jsx'
import {Campo,Dados,Detalhes,Estado} from './Pecas.jsx'
import {avisar,Dialog} from './Dialogo.jsx'
import Lista,{Quadro} from './Lista.jsx'
import Formulario from './Formulario.jsx'
import Ficha,{Historico,useRegistro,doHistorico} from './Ficha.jsx'
import Elo from './Elo.jsx'
import {Afetados,Antes,Vindo,voltar} from './Dependencias.jsx'

const FATO={draft:'Rascunho salvo',simulate:'Conferido',publish:'Publicado',activate:'Ativado',archive:'Arquivado',start:'Trabalho iniciado',approve:'Etapa aprovada',distribute:'Etapa distribuída',return:'Devolvido ao início',reject:'Rejeitado',escalate:'Prazo escalonado',change:'Entrega alterada',cancel:'Cancelado'}
const PASSO={'Rascunho':['Conferir','simulate','Confere se todas as etapas têm pessoa, se a ordem fecha e se nenhuma aprovação foi pulada. Nada é publicado.'],'Simulado':['Publicar','publish','O desenho deixa de mudar. Para alterar, crie uma nova versão.'],'Publicado':['Ativar','activate','A fábrica passa a poder usar este processo.'],'Ativo':['Iniciar trabalho','start','Abre um trabalho que percorre as etapas deste processo.']}
const DECIDE={approve:['Aprovar','A etapa é concluída.'],distribute:['Distribuir','A etapa é concluída e o trabalho segue.'],return:['Devolver','Tudo volta ao começo e as aprovações deixam de valer.'],reject:['Rejeitar','O trabalho é encerrado.'],escalate:['Escalonar','Só depois do prazo. Registra que a etapa atrasou.'],change:['Alterar entrega','As aprovações desta entrega deixam de valer.'],cancel:['Cancelar trabalho','O trabalho é encerrado.']}
const nova=(n,antes)=>({id:'n'+n,kind:'Triagem',queue:'',owner:'',after:antes?[antes]:[],release:'Humano',risk:'Alto',substitute:'',quorum:1,deadline:24,calendar:'Corridos',priority:1,minimum:1,returns:1,event:'Entrada',skill:'',tool:'',documents:'DNA',policy:'',memory:'Textual'})
const CHAVES=Object.keys(nova(1))
// Para o servidor: nome vazio usa o tipo; número volta a ser número.
const manda=e=>Object.fromEntries(CHAVES.map(k=>[k,['quorum','deadline','priority','minimum','returns'].includes(k)?Number(e[k]):k==='queue'?e.queue.trim()||e.kind:e[k]]))

function Etapas({valor,mudar,o,erro}){
  const raiz=useId(),muda=(i,x)=>mudar(valor.map((e,k)=>k===i?{...e,...x}:e)),nome=e=>e.queue||e.kind
  const troca=(i,d)=>{const l=[...valor],[e]=l.splice(i,1);l.splice(i+d,0,e);mudar(l)}
  const tira=i=>{const fora=valor[i];mudar(valor.filter((_,k)=>k!==i).map(e=>e.after.includes(fora.id)?{...e,after:[...new Set([...e.after.filter(x=>x!==fora.id),...fora.after])]}:e))}
  const mais=()=>{let n=valor.length+1;while(valor.some(e=>e.id==='n'+n))n++;mudar([...valor,nova(n,valor.at(-1)?.id)]);setTimeout(()=>document.getElementById(raiz+'n'+n+'nome')?.focus())}
  const texto=(e,i,k,r,p={})=><Campo id={raiz+e.id+k} rotulo={r} ajuda={p.ajuda}>{l=><Caixa {...l} type="text" inputMode={p.numero?'numeric':undefined} maxLength={120} value={e[k]} onChange={x=>muda(i,{[k]:x.target.value})}/>}</Campo>
  const lista=(e,i,k,r,ops,p={})=><Campo id={raiz+e.id+k} rotulo={r} ajuda={p.ajuda} obrigatorio={p.obrigatorio}>{l=>ops.length||!p.vazio?<Selecao {...l} value={e[k]} onChange={x=>muda(i,{[k]:x.target.value,...p.puxa?.(x.target.value)})}>{p.nada&&<option value="">{p.nada}</option>}{ops.map(x=>typeof x==='string'?{id:x,nome:x}:x).map(x=><option key={x.id} value={x.id}>{x.nome}{x.funcao?' · '+x.funcao:''}</option>)}</Selecao>:<p {...l} className="sem-opcao">{p.vazio}</p>}</Campo>
  return <div className="etapas"><ol>{valor.map((e,i)=>{const f=o.funcoes[e.kind],gente=o.pessoas.filter(p=>!f||p.funcao===f);return <li key={e.id}><fieldset className="grupo"><legend>Etapa {i+1}{e.queue?' · '+e.queue:''}</legend><div className="campos">
        <Campo id={raiz+e.id+'nome'} rotulo="Nome da etapa">{l=><Caixa {...l} maxLength={60} value={e.queue} placeholder={e.kind} onChange={x=>muda(i,{queue:x.target.value,event:x.target.value||'Entrada'})}/>}</Campo>
        {lista(e,i,'kind','Tipo',o.tipos,{puxa:k=>({owner:o.funcoes[k]&&o.pessoas.find(p=>p.id===e.owner)?.funcao!==o.funcoes[k]?'':e.owner}),ajuda:f?'Quem decide precisa ter a função '+f+'.':'Qualquer pessoa da fábrica pode decidir.'})}
        {lista(e,i,'owner','Quem decide',gente,{nada:'Escolher depois',vazio:`Ninguém ativo com a função ${f}. Cadastre em Usuários ou troque o tipo da etapa.`})}
        <fieldset className="campo varios" data-largo="true"><legend>Começa depois de</legend>{i?<div className="marcas">{valor.filter(x=>x.id!==e.id).map(x=><label key={x.id}><Caixa type="checkbox" checked={e.after.includes(x.id)} onChange={y=>muda(i,{after:y.target.checked?[...e.after,x.id]:e.after.filter(k=>k!==x.id)})}/> <span>{nome(x)}</span></label>)}</div>:<p className="ajuda">É a primeira etapa.</p>}</fieldset></div>
      <details className="avancado"><summary>Prazo, substituto e vínculos</summary><div className="campos">{lista(e,i,'substitute','Substituto',gente.filter(p=>p.id!==e.owner),{nada:'Nenhum'})}{lista(e,i,'quorum','Pessoas que precisam aprovar',[{id:1,nome:'Uma'},{id:2,nome:'Duas: titular e substituto'}])}{texto(e,i,'deadline','Prazo em horas',{numero:true})}{lista(e,i,'calendar','Contar prazo em dias',['Corridos','Úteis'])}
          {lista(e,i,'risk','Risco',['Alto','Baixo'])}{lista(e,i,'release','Quem libera',['Humano','Líder','Orquestrador'],{ajuda:'Líder e orquestrador só em Triagem ou Distribuir de baixo risco.'})}{texto(e,i,'returns','Devoluções permitidas',{numero:true,ajuda:'De 0 a 3.'})}{texto(e,i,'priority','Prioridade',{numero:true,ajuda:'De 1 a 5.'})}{texto(e,i,'minimum','Prioridade mínima',{numero:true})}
          {texto(e,i,'documents','Documentos')}{lista(e,i,'skill','Habilidade',o.habilidades,{nada:'Nenhuma',vazio:'Nenhuma habilidade ativa. Ela é opcional.'})}{lista(e,i,'tool','Ferramenta',o.ferramentas,{nada:'Nenhuma',vazio:'Nenhuma ferramenta publicada. Ela é opcional.'})}{lista(e,i,'policy','Política de seleção de modelo',o.politicas,{nada:'Nenhuma',vazio:'Nenhuma política cadastrada. Ela é opcional.'})}{texto(e,i,'memory','Memória')}</div></details>
      <div className="acoes"><Botao type="button" disabled={!i} onClick={()=>troca(i,-1)}>Subir</Botao><Botao type="button" disabled={i===valor.length-1} onClick={()=>troca(i,1)}>Descer</Botao><Botao type="button" disabled={valor.length<2} onClick={()=>tira(i)}>Tirar etapa</Botao></div></fieldset></li>})}</ol>
    <Botao type="button" onClick={mais}>Incluir etapa</Botao>{erro&&<p className="erro">{erro}</p>}</div>
}
const grupos=o=>[{campos:[{nome:'nome',rotulo:'Nome do processo',obrigatorio:true,max:80,ajuda:'Como as pessoas reconhecem este caminho.'},{nome:'etapas',rotulo:'Etapas',desenha:p=><Etapas {...p} o={o}/>,mostra:v=>v.map(e=>e.queue||e.kind).join(', ')}]}]
export default function Processos({session,registro}){
  const api=(op,args)=>chama(session,'Designer',op,args),novo=registro==='novo'
  const [pode,setPode]=useState(null),[o,setO]=useState(null),[vez,recarrega]=useState(0),[janela,abre]=useState(null),[edita,editar]=useState('')
  const r=useRegistro(id=>api('ver',{id}),novo?'':registro),d=r.dado,grava=pode?allowed(pode,'draft'):false,modela=grava&&pode.acoes.includes('Gerenciar modelo'),modelo=d?.tipo==='Modelo'
  useEffect(()=>{api('opcoes').then(setO).catch(()=>{})},[vez]);useEffect(()=>{editar('');abre(null)},[registro])
  const feito=async t=>{avisar(t);recarrega(n=>n+1);if(registro&&!novo)await r.reler()},fecha=()=>{voltar(session)||ir(comRegistro())}
  const lista=<Lista nome={['processo','processos']} ler={p=>api('lista',p).then(x=>{setPode(x.permissao);return x})} aberto={registro} vez={vez} busca="Buscar por nome ou entrega" padrao={{tipo:'Modelo',ordem:'nome'}} topo={()=>pode&&!pode.gravar&&<p>Seu perfil só consulta este módulo.</p>}
    colunas={[{chave:'nome',nome:'Nome',ordem:true,abaixo:x=>x.entrega||`versão ${x.numero}`},{chave:'tipo',nome:'Tipo'},{chave:'etapas',nome:'Etapas',ordem:true},{chave:'situacao',nome:'Situação',ordem:true},{chave:'espera',nome:'Espera por'},{chave:'movimento',nome:'Última mudança',ordem:true,mostra:x=>x.movimento&&local(x.movimento)}]}
    filtros={[{chave:'tipo',nome:'Mostrar',todos:'Tudo'},{chave:'situacao',nome:'Situação',todos:'Todas'},{chave:'responsavel',nome:'Pessoa',todos:'Todas'}]} vazio={{titulo:'Nenhum processo ainda',texto:'O processo diz por quais etapas a demanda passa e quem decide cada uma. Comece pelo botão Novo processo ou por um modelo pronto.'}}/>
  // A conferência aponta o que falta; o rascunho fica salvo do mesmo jeito.
  const salva=id=>(v,versao,chave)=>api('draft',{...(id?{id,versao}:{chave}),name:v.nome,nodes:v.etapas.map(manda)})
  const deVolta=e=>({...Object.fromEntries(CHAVES.map(k=>[k,e[k]])),queue:e.queue==='Principal'?'':e.queue})
  let painel=null
  if(novo)painel=<article className="registro" aria-label="Novo processo"><Vindo session={session}/><Antes {...{session}} titulo="Novo processo" cadastro="processo" fechar={fecha}>{({valores})=>!o?<Estado tipo="carregando"/>:<Formulario titulo="Novo processo" botao="Salvar rascunho" fechar={fecha} grupos={grupos(o)} inicial={{nome:'',etapas:[nova(1)]}} rascunho={valores} salvar={salva()} depois={x=>{avisar('Rascunho salvo. Confira, publique e ative para usar.');recarrega(n=>n+1);return ir(comRegistro(x.id),{forcar:true})}}/>}</Antes></article>
  else if(registro){
    const passo=d&&PASSO[d.situacao],falta=d&&modelo&&d.etapas.filter(e=>!e.owner).map(e=>e.nome)
    painel=<Ficha {...r} resumido={d&&{ultimas:doHistorico(p=>api('historico',{...p,registro}),x=>FATO[x.action])}} titulo={d?.nome} resumo={d&&(modelo?`Modelo · versão ${d.numero}${d.abertos?` · ${d.abertos} trabalho(s) aberto(s)`:''}`:'Trabalho: '+d.entrega)} situacao={d?.situacao}
      acoes={!d||edita?[]:modelo?[{nome:passo?.[0],principal:true,some:!passo||!(d.situacao==='Ativo'?grava:modela),motivo:falta?.length&&d.situacao==='Rascunho'?'falta escolher quem decide em '+falta.join(', ')+'.':'',fazer:()=>abre({op:passo[1],titulo:passo[0]+': '+d.nome+'?',nome:passo[0],texto:passo[2]})},{nome:'Editar',some:!modela||!['Rascunho','Simulado'].includes(d.situacao),fazer:()=>editar('mesma')},{nome:'Nova versão',some:!modela||['Rascunho','Simulado'].includes(d.situacao),fazer:()=>editar('nova')},{nome:'Arquivar',some:!modela||d.situacao==='Arquivado',fazer:()=>abre({op:'archive',titulo:`Arquivar ${d.nome}?`,nome:'Arquivar',texto:'Ele sai das listas de uso. O histórico continua.',perigo:true})}]:
        d.meu&&grava?['change','cancel'].map(op=>({nome:DECIDE[op][0],fazer:()=>abre({op,trabalho:true,titulo:DECIDE[op][0]+'?',nome:DECIDE[op][0],texto:DECIDE[op][1]})})):[]}
      abas={d&&!edita?{...(modelo?{}:{agora:{nome:'Agora',mostra:()=><>{d.fila.length?<ul className="ligados">{d.fila.map(n=><li key={n.id}><strong>{n.nome}</strong><small>{n.tipo} · decide {n.responsavel}{n.substituto?' ou '+n.substituto:''} · prazo {local(n.prazo)}{n.quorum>1?` · ${n.votos} de ${n.quorum} aprovações`:''}</small>
              {n.minha&&grava?<div className="acoes">{[n.distribui?'distribute':'approve','return','reject','escalate'].map(op=><Botao key={op} type="button" className={['approve','distribute'].includes(op)?'principal':undefined} onClick={()=>abre({op,trabalho:true,node:n.id,titulo:`${DECIDE[op][0]}: ${n.nome}?`,nome:DECIDE[op][0],texto:DECIDE[op][1],perigo:op==='reject'})}>{DECIDE[op][0]}</Botao>)}</div>:null}</li>)}</ul>:<p>Nenhuma etapa espera decisão.</p>}<Dados itens={[['Entrega',d.entrega],['Entrega anterior',d.anterior],['Aberto por',d.autor],['Etapas concluídas',d.concluidas.join(', ')]]}/></>},
          decisoes:{nome:'Decisões',mostra:()=>d.passado.length?<ol className="historico">{[...d.passado].reverse().map((e,i)=><li key={i}><strong>{FATO[e.op]||e.op}{e.etapa?' · '+e.etapa:''}</strong><small>{e.quem}</small><span>{e.evidence}</span></li>)}</ol>:<p>Nenhuma decisão ainda.</p>}}),
        etapas:{nome:'Etapas',mostra:()=><><ol className="historico">{d.etapas.map(e=><li key={e.id}><strong>{e.nome}</strong><small>{e.kind} · decide {e.responsavel||'ninguém ainda'}{e.substituto?' ou '+e.substituto:''} · {e.deadline} horas</small><span>{e.depois_de.length?'Depois de '+e.depois_de.join(' e '):'Começa logo'}</span></li>)}</ol>{d.ondas.length>0&&<p className="ajuda">Ordem: {d.ondas.map(w=>w.join(' e ')).join(', depois ')}.</p>}<Detalhes itens={{'Impressão do desenho (SHA-256)':d.impressao,'Impressão da entrega (SHA-256)':d.digital,'Identificador':d.id}}/></>},
        historico:{nome:'Histórico',mostra:()=><Historico key={d.versao} ler={p=>api('historico',{...p,registro})} frase={x=>FATO[x.action]}/>}}:{}}>
      {edita&&d&&o&&<Formulario key={edita+d.versao} titulo={edita==='nova'?'Nova versão de '+d.nome:'Editar '+d.nome} botao="Salvar rascunho" fechar={()=>editar('')} grupos={grupos(o)} inicial={{nome:d.nome,etapas:d.etapas.map(deVolta)}} versao={edita==='nova'?undefined:d.versao} salvar={salva(edita==='nova'?'':registro)} reler={edita==='nova'?undefined:async()=>{const x=await api('ver',{id:registro});return {valores:{nome:x.nome,etapas:x.etapas.map(deVolta)},versao:x.versao}}}
        depois={async x=>{const n=edita;editar('');avisar('Rascunho salvo.');recarrega(k=>k+1);if(n==='nova')await ir(comRegistro(x.id),{forcar:true});else await r.reler()}}>{edita==='nova'&&<p className="ajuda">A versão atual continua valendo até você ativar esta.</p>}</Formulario>}</Ficha>
  }
  async function faz(v){
    const x=await api(janela.op,{id:registro,versao:d.versao,...(janela.op==='simulate'?{name:d.nome,nodes:d.etapas.map(e=>manda(deVolta(e)))}:{}),...(janela.op==='start'?{delivery:v.entrega}:{}),...(janela.trabalho?{fingerprint:d.digital,evidence:v.motivo,...(janela.node?{node:janela.node}:{})}:{})})
    if(janela.op==='activate'&&voltar(session,'processo',{id:registro,nome:d.nome})){avisar('Processo ativo.');return}
    await feito(FATO[janela.op]+'.');if(janela.op==='start')await ir(comRegistro(x.id))
  }
  return <><Acoes principal={modela&&{nome:'Novo processo',fazer:()=>ir(comRegistro('novo'))}} outras={[modela&&{nome:'Modelos prontos',fazer:()=>ir(rotaDe('Modelos prontos'))}]}/><Quadro lista={lista} registro={painel}/>
    {janela&&<Dialog title={janela.titulo} confirm={janela.nome} danger={janela.perigo} close={()=>abre(null)} run={faz}><p>{janela.texto}</p>{janela.op==='archive'&&<Afetados session={session} tipo="processo" id={registro}/>}
      {janela.op==='start'&&<div className="campo"><label htmlFor="jan-entrega">O que será entregue</label><Caixa id="jan-entrega" name="entrega" required maxLength={200}/></div>}
      {janela.trabalho&&<div className="campo"><label htmlFor="jan-motivo">{janela.op==='change'?'Nova entrega':'Evidência ou motivo'}</label><Caixa id="jan-motivo" name="motivo" required maxLength={300} defaultValue={janela.op==='change'?d.entrega:''}/></div>}</Dialog>}</>
}
